#!/usr/bin/env python3
"""Tripwire for edits to existing tests/fixtures and explicitly protected files.

This is a review aid, not a security boundary. Protect this script and its policy
with branch rules/CODEOWNERS/CI in repositories where enforcement is required.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Iterable

TEST_ASSET_DIRS = {
    "test", "tests", "spec", "specs", "__tests__", "fixtures", "golden", "snapshots"
}


def is_baseline_test_asset(path: str) -> bool:
    normalized = path.replace("\\", "/").strip("/")
    parts = [part.lower() for part in normalized.split("/") if part]
    if any(part in TEST_ASSET_DIRS for part in parts[:-1]):
        return True

    filename = parts[-1] if parts else ""
    for token in ("test", "spec"):
        if filename.startswith(token + "_") or filename.startswith(token + "."):
            return True
        if ("." + token + ".") in filename or ("_" + token + ".") in filename:
            return True
        if filename.endswith("_" + token + ".py"):
            return True
    return False


def matches_protected_path(path: str, protected_paths: Iterable[str]) -> bool:
    normalized = path.replace("\\", "/").lstrip("./")
    for item in protected_paths:
        entry = item.replace("\\", "/").strip()
        if not entry or entry.startswith("#"):
            continue
        is_directory = entry.endswith("/")
        entry = entry.lstrip("./")
        if normalized == entry or (is_directory and normalized.startswith(entry)):
            return True
        if not is_directory and normalized.startswith(entry.rstrip("/") + "/"):
            return True
    return False


def find_violations(
    changes: Iterable[tuple[str, str]], protected_paths: Iterable[str] = ()
) -> list[str]:
    violations: list[str] = []
    protected = list(protected_paths)
    for status, path in changes:
        if status != "A" and is_baseline_test_asset(path):
            violations.append(
                f"{status} {path}: existing test/fixture assets are protected; "
                "add a new test instead of rewriting the baseline"
            )
        if matches_protected_path(path, protected):
            violations.append(
                f"{status} {path}: path is explicitly protected by policy"
            )
    return violations


def git_changes(base_ref: str, cwd: Path) -> list[tuple[str, str]]:
    command = ["git", "diff", "--no-renames", "--name-status", base_ref, "--"]
    completed = subprocess.run(
        command, cwd=cwd, check=True, capture_output=True, text=True
    )
    changes: list[tuple[str, str]] = []
    for line in completed.stdout.splitlines():
        if not line.strip():
            continue
        fields = line.split("\t", 1)
        if len(fields) != 2:
            raise ValueError(f"Unexpected git diff --name-status line: {line!r}")
        changes.append((fields[0], fields[1]))
    return changes


def read_policy_file(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-ref", required=True, help="Base commit/branch.")
    parser.add_argument(
        "--protected-paths-file",
        default=".micro-optimisation/protected-paths.txt",
        help="Optional file containing exact paths or directory prefixes to protect."
    )
    parser.add_argument(
        "--protected-path", action="append", default=[],
        help="Additional exact path or directory prefix to protect (repeatable)."
    )
    parser.add_argument("--repo", default=".", help="Repository directory.")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    try:
        subprocess.run(
            ["git", "rev-parse", "--verify", f"{args.base_ref}^{{commit}}"],
            cwd=repo, check=True, capture_output=True, text=True
        )
        changes = git_changes(args.base_ref, repo)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        detail = getattr(exc, "stderr", None) or str(exc)
        print(
            f"ERROR: could not inspect Git diff against {args.base_ref}: {detail}",
            file=sys.stderr
        )
        return 2

    policy_file = Path(args.protected_paths_file)
    if not policy_file.is_absolute():
        policy_file = repo / policy_file
    protected = read_policy_file(policy_file) + args.protected_path
    violations = find_violations(changes, protected)

    if violations:
        print("PROTECTED-FILE CHECK: FAIL")
        for violation in violations:
            print(f"- {violation}")
        return 1

    print(
        f"PROTECTED-FILE CHECK: PASS ({len(changes)} tracked path change(s) inspected; "
        f"{len(protected)} explicit protected path rule(s))"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
