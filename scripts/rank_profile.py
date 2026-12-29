#!/usr/bin/env python3
"""Turn a CPU profile into a ranked Markdown todo list.

Reads V8 .cpuprofile files, folded stacks ("a;b;c 42" per line) and Python
cProfile/pstats dumps. Only open profiles you recorded: pstats uses marshal.
"""
from __future__ import annotations

import argparse
import json
import pstats
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, NamedTuple
from urllib.parse import unquote

OUTSIDE_APP = "(outside app code)"
NOT_WORK = {"(root)", "(idle)"}
DEPENDENCY = re.compile(r"node_modules/|site-packages/|dist-packages/|\(node:")
ON_CPU = "On-CPU"
WALL_CLOCK = "Wall-clock"
PSTATS_SUFFIXES = {".prof", ".pstats"}


class ProfileError(ValueError):
    """The profile is missing, malformed or empty."""


@dataclass(frozen=True)
class Profile:
    self_cost: Mapping[str, float]
    inclusive: Mapping[str, float]
    total: float
    idle: float
    unit: str
    clock: str = ON_CPU


class Row(NamedTuple):
    name: str
    share: float
    inclusive_share: float


Stack = tuple[tuple[str, ...], float]


def ceiling(share: float) -> float:
    """Amdahl limit: the speedup if this share of the time cost nothing."""
    return float("inf") if share >= 1 else 1 / (1 - share)


def owner(stack: tuple[str, ...], app: str | None) -> str:
    if app is None:
        return stack[-1]
    return next(
        (f for f in reversed(stack)
         if re.search(app, f) and not DEPENDENCY.search(f)),
        OUTSIDE_APP,
    )


def from_stacks(
    stacks: Iterable[Stack], app: str | None, unit: str, idle: float = 0
) -> Profile:
    self_cost: defaultdict[str, float] = defaultdict(float)
    inclusive: defaultdict[str, float] = defaultdict(float)
    for stack, cost in stacks:
        name = owner(stack, app)
        self_cost[name] += cost
        for frame in {*stack, name}:
            inclusive[frame] += cost
    return Profile(self_cost, inclusive, sum(self_cost.values()), idle, unit)


def load_folded(path: Path, app: str | None) -> Profile:
    stacks: list[Stack] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"(.+)\s+(\d+(?:\.\d+)?)\s*", line)
        if not match:
            raise ProfileError(f"{path}:{number}: expected 'frame;frame count'")
        stacks.append((tuple(match[1].split(";")), float(match[2])))
    return from_stacks(stacks, app, "samples")


def v8_label(call_frame: Mapping[str, Any]) -> str:
    name = call_frame["functionName"] or "(anonymous)"
    url = unquote(call_frame.get("url", "")).removeprefix("file://")
    if not url:
        return name
    # The column keeps functions on one line apart, as in minified bundles.
    line, column = call_frame["lineNumber"] + 1, call_frame["columnNumber"] + 1
    return f"{name} ({url}:{line}:{column})"


def v8_stacks(data: Mapping[str, Any]) -> dict[int, tuple[str, ...]]:
    nodes = {node["id"]: node for node in data["nodes"]}
    child_ids = {c for node in nodes.values() for c in node.get("children", [])}
    stacks: dict[int, tuple[str, ...]] = {}
    pending: list[tuple[int, tuple[str, ...]]] = [(i, ()) for i in nodes if i not in child_ids]
    while pending:
        node_id, parents = pending.pop()
        stacks[node_id] = (*parents, v8_label(nodes[node_id]["callFrame"]))
        pending.extend((c, stacks[node_id]) for c in nodes[node_id].get("children", []))
    return stacks


def load_v8(path: Path, app: str | None) -> Profile:
    data = json.loads(path.read_text(encoding="utf-8"))
    stacks = v8_stacks(data)
    deltas = data["timeDeltas"]
    # A sample lasts until the next one, so its duration is the next delta.
    last = max(0, data["endTime"] - data["startTime"] - sum(deltas))
    timed = [
        (stacks[node], max(0, cost))
        for node, cost in zip(data["samples"], [*deltas[1:], last])
    ]
    work = [(stack, cost) for stack, cost in timed if stack[-1] not in NOT_WORK]
    idle = sum(cost for stack, cost in timed if stack[-1] in NOT_WORK)
    return from_stacks(work, app, "us", idle)


def load_pstats(path: Path, app: str | None) -> Profile:
    if app is not None:
        raise ProfileError("--app needs full stacks, which cProfile does not record")
    stats = pstats.Stats(str(path)).stats  # type: ignore[attr-defined]
    labels = {key: f"{key[2]} ({key[0]}:{key[1]})" for key in stats}
    self_cost = {labels[key]: value[2] for key, value in stats.items()}
    inclusive = {labels[key]: value[3] for key, value in stats.items()}
    return Profile(self_cost, inclusive, sum(self_cost.values()), 0, "s", WALL_CLOCK)


def load_profile(path: Path, app: str | None = None) -> Profile:
    suffix = path.suffix.lower()
    try:
        if suffix == ".cpuprofile":
            profile = load_v8(path, app)
        elif suffix in PSTATS_SUFFIXES:
            profile = load_pstats(path, app)
        else:
            profile = load_folded(path, app)
    except ProfileError:
        raise
    except (OSError, ValueError, KeyError, TypeError, AttributeError, EOFError) as exc:
        raise ProfileError(f"could not read {path}: {exc!r}") from exc
    if profile.total <= 0:
        raise ProfileError(f"{path} holds no CPU samples")
    return profile


def rank(profile: Profile) -> list[Row]:
    rows = [
        Row(name, cost / profile.total, profile.inclusive.get(name, cost) / profile.total)
        for name, cost in profile.self_cost.items()
        if cost > 0 and name != OUTSIDE_APP
    ]
    return sorted(rows, key=lambda row: (-row.share, row.name))


def functions_needed(rows: Iterable[Row], target: float) -> int | None:
    covered = 0.0
    for count, row in enumerate(rows, 1):
        covered += row.share
        if covered + 1e-9 >= 1 - 1 / target:
            return count
    return None


def times(value: float) -> str:
    return "no limit" if value == float("inf") else f"{value:.2f}x"


def warnings(profile: Profile) -> list[str]:
    outside = profile.self_cost.get(OUTSIDE_APP, 0) / profile.total
    slack = 1.001  # tolerate float rounding
    checks = [
        (outside > 0, f"Outside app code: {outside:.1%}, not listed below. "
                      "Rank without --app to see it."),
        (profile.idle > profile.total,
         "Mostly waiting, not computing. Trace I/O before tuning CPU."),
        (profile.clock == WALL_CLOCK,
         "Wall-clock time includes sleep, I/O and locks. "
         "Check whether each item computes or waits."),
        (max(profile.inclusive.values()) > profile.total * slack,
         "Inclusive time exceeds the total, usually because of threads. "
         "Use a sampling profiler instead."),
    ]
    return [text for applies, text in checks if applies]


def coverage(needed: int | None) -> str:
    if needed is None:
        return "The listed functions together do not hold that much self time."
    return f"The fewest functions holding that much self time: {needed}."


def render(profile: Profile, top: int, target: float) -> str:
    rows = rank(profile)
    needed = functions_needed(rows, target)
    lines = [
        "# Bottleneck todo",
        "",
        f"{profile.clock} total: {profile.total:g} {profile.unit}."
        + (f" Idle: {profile.idle:g} {profile.unit}." if profile.idle else ""),
        f"{target:g}x means removing {1 - 1 / target:.1%} of that time. "
        + coverage(needed),
        *warnings(profile),
        "",
    ]
    lines.extend(
        f"- [ ] {i}. `{row.name}`: self {row.share:.1%}, "
        f"inclusive {row.inclusive_share:.1%}, "
        f"ceiling {times(ceiling(row.share))} if self time went to zero"
        for i, row in enumerate(rows[:top], 1)
    )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--target", type=float, default=10, help="Speedup to test.")
    parser.add_argument(
        "--app", metavar="REGEX",
        help="Charge library time to the nearest caller whose frame matches.",
    )
    args = parser.parse_args(argv)
    if args.top < 1 or args.target <= 1:
        parser.error("--top must be at least 1 and --target more than 1")
    try:
        if args.app is not None:
            re.compile(args.app)
        print(render(load_profile(args.profile, args.app), args.top, args.target), end="")
    except re.error as exc:
        parser.error(f"--app is not a valid regex: {exc}")
    except ProfileError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
