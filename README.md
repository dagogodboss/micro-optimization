# Micro-Optimisation

A profiling-first, benchmark-gated performance-engineering skill for Claude Code. It coordinates specialist agents to investigate CPU, memory, allocation, latency, throughput, database, I/O, distributed systems, frontend, startup and build bottlenecks while preserving observable behaviour and business invariants.

## What makes it different

- **Performance-engineering swarm:** an Orchestrator delegates independent profiling, algorithm, runtime, data-system, business-logic, test-integrity and statistical investigations.
- **One writer, independent approvers:** implementation is scoped; the tester, business-logic police, statistician and adversarial reviewer do not approve their own edits.
- **Evidence-first:** flame graphs, profiles, traces, query plans and representative workloads inform the ranked backlog.
- **Experiment loop:** one hypothesis at a time, baseline versus candidate, append-only log, keep/discard decisions.
- **Business-logic protection:** state transitions, authorization, tenant isolation, money/precision, idempotency, ordering, persistence, errors and compatibility are explicit invariants.
- **Benchmark integrity:** raw samples, warm-up, distributions, p50/p95/p99 where sample size supports them, confidence/noise assessment and secondary-metric budgets.
- **Broad technique library:** algorithms, data structures, allocations, GC, JIT, compiler/PGO, parsing, serialization, SQL, caching, concurrency, I/O, network, frontend, build, storage and GPU/data workloads.
- **Practical safeguards:** isolated worktrees, a protected-file tripwire, safe rollback rules, and no automatic merges.

The skill uses Tobi Lütke's "10x may be hiding here" framing as an ambition prompt—not a guarantee. It must report honestly when a 10x win does not exist.

## Results

On a real PyTorch project, the wait before training fell from 69 minutes to 85 seconds and scoring became 13x faster. The output checks also caught a fake 1.5x speedup that was computing wrong numbers. Training itself did not get faster.

[Read the case study](docs/case-study/README.md), including the rejected ideas and the limits.

## Install

Clone this repository, then install it globally:

    git clone https://github.com/dagogodboss/micro-optimization.git
    cd micro-optimization
    ./install.sh --global

Or install it into a project:

    ./install.sh --project /absolute/path/to/your/project

The installer refuses to overwrite an existing skill/agent unless --force is supplied. It installs the skill under .claude/skills/micro-optimisation/ and the specialist profiles under .claude/agents/.

After installation, invoke it in Claude Code with:

    /micro-optimisation

You can also ask Claude Code to optimize a profile, hot path, endpoint, query, build, or workload. The skill description is designed for automatic matching.

## Profile to todo list

Record a CPU profile, then rank it:

    node --cpu-prof --cpu-prof-dir=prof app.js
    python3 ~/.claude/skills/micro-optimisation/scripts/rank_profile.py "$(ls -t prof/*.cpuprofile | head -1)" --target 10

The output is a Markdown checklist, worst self time first. Each item shows the most the program could speed up if that function cost nothing, and the header shows how many functions hold enough time for a 10x. It also reads folded stacks and Python cProfile files.

## Swarm roles

The parent session is the Orchestrator. Specialist profiles are provided for:

1. Performance Scout
2. Algorithm and Data-Structure Architect
3. Business-Logic Police
4. Test-Integrity Police
5. Benchmark Statistician
6. Implementer
7. Tester
8. Adversarial Reviewer
9. Data Systems Specialist
10. Release Integrator

Claude Code Agent Teams are used only when supported and already enabled; they are experimental and may be disabled. Subagents are the fallback. The skill must not claim parallel agents ran when the environment only supports serial execution.

## Safety model

The Python guardrail script detects modifications/deletions to existing test/fixture paths and any user-declared protected paths. Additive tests are allowed.

Example from the target repository:

    python3 ~/.claude/skills/micro-optimisation/scripts/check_protected_files.py --base-ref origin/main

To additionally protect a benchmark harness:

    python3 ~/.claude/skills/micro-optimisation/scripts/check_protected_files.py --base-ref origin/main --protected-path performance/bench_quick.rb

Or create .micro-optimisation/protected-paths.txt in the target project, one exact path or directory prefix per line.

The checker is a tripwire, not tamper-proof enforcement. Protect it through branch rules, CODEOWNERS and mandatory CI when required. Configure real CI gates and test-harness ownership in the target repository.

## Repository layout

- .claude/skills/micro-optimisation/SKILL.md — main workflow.
- .claude/skills/micro-optimisation/references/ — optimization catalogue, profiler/benchmark protocol, behaviour protection, swarm model and runtime playbooks.
- .claude/skills/micro-optimisation/templates/ — experiment plan and append-only log templates.
- .claude/agents/ — isolated specialist agent profiles.
- scripts/check_protected_files.py — protected-baseline tripwire.
- scripts/rank_profile.py — turns a CPU profile into a ranked todo list.
- tests/ — self-tests for the scripts and installer.
- SOURCES.md — research references and interpretation notes.

## Important limitations

No single catalogue can contain literally every optimization technique. This is a broad, extensible playbook; every technique remains workload-, runtime- and hardware-dependent. Do not apply techniques just because they appear here. Profile, test, benchmark and independently review each change.

A verified optimization means that the declared tests passed and the declared performance gain exceeded measured noise on the stated workload and environment. It does not prove that every production scenario or platform is regression-free.
