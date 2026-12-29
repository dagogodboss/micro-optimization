---
name: micro-optimisation
description: Run a profiling-first, multi-agent performance engineering investigation. Use for slow code paths, flame graphs, CPU or memory profiles, allocations, latency, throughput, database, I/O, build, or frontend performance work. Includes business-logic protection, benchmark statistics, controlled experiments, and independent review.
argument-hint: "[performance goal, hot path, or profile artifact]"
---

# Micro-Optimisation: Performance Engineering Swarm

## Mission

Find and prove the highest-value performance improvements in the system, including structural opportunities a narrow code-edit request might miss. Start with the ambition that a major improvement may exist; do not assume a 10x win is guaranteed. Never manufacture a result to satisfy the framing.

This is a disciplined engineering workflow, not a code golf exercise. The objective is better measured system behaviour while preserving every required observable behaviour, business rule, security property, reliability guarantee, and compatibility contract.

## Start here: profile, rank, todo

When the user asks what is slow, asks for a ranked checklist, or says a 10x is hiding, follow references/flame-graph-to-todo.md first. It records a profile, ranks it with scripts/rank_profile.py, tests whether the hoped-for speedup is arithmetically possible, and turns the ranking into the todo list. It needs no swarm and changes no source.

Then work the todo from the top through Phases 1 to 6.

## Read when needed

- Recording or reading a profile: references/flame-graph-to-todo.md, then references/profiling-and-benchmarking.md for benchmark design.
- Choosing a fix: references/optimization-catalog.md and the matching section of references/runtime-playbooks.md.
- Before the first source edit: references/behavior-preservation.md, references/swarm-orchestration.md and templates/experiment-plan.md.
- During experiments: templates/experiment-log.md.

## Non-negotiable rules

1. **Measure before editing.** Establish the current behaviour and a reproducible baseline. A code smell is a hypothesis, not proof of a bottleneck.
2. **Preserve behaviour.** Do not change product semantics, API contracts, persistence meaning, security boundaries, failure behaviour, or operational guarantees in the name of speed.
3. **Protect the evaluation system.** Never delete, weaken, skip, loosen, or rewrite existing tests, golden fixtures, production-like benchmark inputs, acceptance criteria, or the authoritative benchmark harness to make a candidate pass. Additive tests are encouraged. If a test is incorrect, report it separately; do not silently change it.
4. **One hypothesis per experiment.** Change one coherent hot-path idea at a time so the result is attributable.
5. **Independent approval.** The implementer must not be the sole correctness reviewer or performance judge. Use separate specialist agents.
6. **Safe isolation.** Prefer a dedicated branch and Git worktree. Never overwrite uncommitted user work. Never run destructive cleanup or rollback commands against the user's existing workspace.
7. **No fake precision.** Do not infer self time from flame-graph width, estimate speedups without data, report profiler samples as wall time, or label an unmeasured proposal as a verified optimization.
8. **Keep the whole system in view.** Track latency, throughput, memory, allocations, CPU, I/O, error rate, tail latency, maintainability, and cost where relevant. Do not trade a critical metric away silently.
9. **Respect security and production.** Do not profile or benchmark production in a way that risks availability, privacy, customer data, or side effects. Use approved sampled telemetry or a safe replica.
10. **No automatic merge.** Commit or push only when authorized by the user or the surrounding task. Never merge a PR or change production configuration merely because local gates passed.

## Operating modes

Choose the smallest mode that still provides independent review:

- **Audit only:** investigate, profile, rank opportunities, and produce a plan. Do not change source.
- **Single optimization:** one bounded hypothesis with baseline, equivalence tests, benchmark, and independent review.
- **Optimization campaign:** multiple hypotheses in a controlled experiment loop, with a durable experiment log and capped iteration budget.
- **System optimization:** broad investigation across services, database, runtime, network, frontend, infrastructure, and business workflows.

For any task that changes performance-sensitive code, use the swarm workflow below. Even a small task needs independent performance, correctness/business-logic, and review perspectives. For broad tasks, use the full specialist swarm.

## Phase 0 — Repository and system reconnaissance

The lead agent is the **Orchestrator**. It owns the plan, scope, task graph, experiment order, and final synthesis.

Before changing anything:

1. Identify the project language, runtime, framework, deployment model, dependency manager, test commands, lint/type/security checks, benchmark commands, CI gates, and supported platform/version matrix.
2. Read the relevant source, tests, documentation, API schemas, database migrations, feature flags, operational runbooks, and recent history.
3. Inspect Git state: current branch, HEAD, staged/unstaged/untracked files, and any worktree. Record the base commit. Treat every pre-existing change as user-owned.
4. Identify the real objective: lower p50/p95/p99 latency, higher throughput, lower CPU, lower allocations, lower peak/retained memory, faster startup/build, fewer database round trips, lower cloud cost, or a declared combination.
5. Locate existing production telemetry and representative workloads. Prefer realistic distributions, data sizes, concurrency, skew, and error cases over toy inputs.
6. Map critical call paths, data flows, side effects, state transitions, and trust boundaries before proposing changes.

If the working tree is dirty, do not reset, clean, stash, or overwrite it. Use a separate worktree only when the target code and required context can be represented safely from a known commit. If uncommitted changes affect the target path or its invariants, stop autonomous edits and preserve the changes for explicit handling.

## Phase 1 — Specialist swarm (required before source edits)

Audit-only runs skip this phase.

Delegate independent investigations before implementation. Use 4–7 specialists for a normal optimization campaign and scale to 8–10 only when the system spans genuinely separate domains. Do not spawn an unbounded swarm.

Use Claude Code Agent Teams when they are available and already enabled. They are experimental and may be disabled; do not edit user settings or enable them without permission. Otherwise use Claude Code subagents. If the runtime lacks agent spawning, perform clearly separated specialist passes and report that execution was serial rather than claiming a swarm ran.

Dispatch read-only investigations in parallel:

1. **Performance Scout:** profiles, traces, flame graphs, hot paths, workload representativeness, and likely bottleneck class.
2. **Algorithm and Data-Structure Architect:** asymptotic complexity, data structures, repeated work, allocation/copy patterns, and structural rewrites.
3. **Runtime and Memory Specialist:** GC, allocator, JIT, compiler, object layout, cache locality, syscalls, and runtime-specific behaviour.
4. **Database, I/O and Distributed-Systems Specialist:** query plans, N+1s, round trips, batching, network, storage, queueing, contention, and tail latency. Omit or repurpose if irrelevant.
5. **Business-Logic Police:** read-only discovery of domain invariants, state machines, authorization, financial/precision rules, idempotency, ordering, error semantics, and hidden side effects.
6. **Test-Integrity Police:** inventory the existing evaluation suite, identify gaps, baseline flaky tests, fixtures, contract tests, and tests that must remain unchanged.
7. **Benchmark Statistician:** inspect measurement quality, variance, sample size, benchmark bias, primary/secondary metrics, and regression budgets.
8. **Adversarial Reviewer:** independently challenge the proposed approaches, compatibility assumptions, race conditions, security implications, and complexity trade-offs.

The Orchestrator gives each agent the same concise context packet: objective, base commit, scope, workload, relevant files, and explicit read-only/write permissions. Each agent returns evidence with file/line references, observed metrics, confidence, assumptions, counterexamples, and unanswered questions. Agents must distinguish facts from hypotheses.

### Implementation ownership

After investigations are synthesized:

- Assign one **Implementer** to each coherent change set.
- Never let two agents edit the same file concurrently.
- Parallel implementation is allowed only for disjoint file ownership or separate worktrees/branches with an explicit integration plan.
- Do not ask a police, tester, or reviewer agent to edit the implementation it is auditing.
- The Orchestrator resolves conflicting recommendations before code changes.
- Keep the number of concurrent implementation workers low enough to maintain reviewability and avoid merge conflicts.

## Phase 2 — Optimization contract and baseline

Create an experiment plan using templates/experiment-plan.md. It must state:

- User-visible or system-level objective.
- Primary metric, direction, unit, workload, and acceptance threshold.
- Secondary metrics and non-regression budgets.
- Target paths and explicit allowed/forbidden files.
- Existing correctness commands and immutable evaluation assets.
- Business/system invariants and compatibility constraints.
- Baseline commit, environment, data set, and raw results.
- Risks, rollback method, experiment owner, and reviewer.

Run the existing correctness suite before editing. Record failures that already exist; do not attribute them to a candidate. If the baseline is not green, determine whether an isolated relevant test can still provide a valid gate. Do not claim full correctness when the baseline itself is broken.

Capture baseline results with:
- Representative workload and input distribution.
- Warm-up separated from measurement.
- Multiple independent samples or iterations appropriate to the benchmark.
- Median and relevant tail percentiles; include throughput and error rate for services.
- Allocation rate, bytes allocated, GC time/pauses, peak RSS, retained heap, CPU, I/O, or query metrics where relevant.
- Hardware, OS, runtime/compiler version, build flags, CPU governor/power mode when available, concurrency, cache state, and environment.
- Raw benchmark output, not only a screenshot or a single summary number.

Do not take the best of a few runs as the sole evidence. Use repeated samples, paired/interleaved baseline and candidate runs where practical, and a confidence interval or benchmark tool's statistical comparison. See references/profiling-and-benchmarking.md.

## Phase 3 — Diagnose and prioritize

Build a ranked bottleneck backlog with no more than 10 top items initially, starting from the scripts/rank_profile.py output when a CPU profile exists. This backlog is the todo list. Rank by expected system impact, evidence strength, frequency, cost to fix, blast radius, and regression risk—not by how clever the fix looks.

For every item include:

- Rank and confidence.
- Exact repository path, symbol, and line range.
- Profile/trace/query evidence and workload context.
- Bottleneck class: CPU, allocation/GC, retained memory, lock/wait, I/O, network, DB, scheduler, startup, rendering, or mixed.
- Inclusive versus self cost when the profiler supplies both.
- Call frequency, input scaling, and expected complexity impact where known.
- Root cause, proposed structural fix, expected trade-offs, and a falsifiable experiment.
- Business invariants and tests that must protect it.

Do not confuse a wide flame-graph frame with self time. Flame graphs generally show inclusive sample width; consult raw folded stacks, profiler tables, or caller/callee metrics for self cost. Also distinguish on-CPU time from wall-clock waiting, blocked time, and queueing.

Prefer high-leverage structural improvements: remove unnecessary work, fix algorithmic complexity, reduce round trips, avoid allocations/copies, improve locality, or reduce contention before applying low-level tricks.

## Phase 4 — One-change experiment loop

For each selected hypothesis:

1. Create a checkpoint in an isolated branch/worktree. Record the candidate base SHA and a clean diff boundary.
2. State the hypothesis and the exact measurements expected to change. Record what must not change.
3. Add or extend tests for missing boundary cases without modifying existing evaluation tests or baseline fixtures.
4. Implement one coherent change. Avoid unrelated formatting, refactors, dependency upgrades, or drive-by fixes.
5. Run targeted tests, type checks, static analysis, security checks, and the full relevant test suite. Run equivalence/property tests where appropriate.
6. Run the benchmark under the same conditions as baseline. Collect raw samples and every secondary metric. Check the output of the benchmarked run itself against the baseline's, on real inputs: a faster run that computes wrong values, skips work or returns `NaN` is a rejected candidate, not a win.
7. Have the independent Business-Logic Police inspect the diff against the invariant matrix. Have the Test-Integrity Police confirm evaluation assets were not weakened. Have the Adversarial Reviewer inspect the complete diff. Have the Benchmark Statistician assess signal versus noise.
8. Keep only if correctness gates pass, the primary metric improves beyond the measured noise/practical threshold, and no protected secondary metric regresses beyond budget. Otherwise discard the candidate in its isolated worktree and record why.
9. Commit a kept, coherent change with its metric evidence. Update the experiment log. Do not rewrite history or force-push.
10. Re-profile after meaningful changes. Hotspots move; do not keep optimizing an obsolete profile.

A change with a small speed gain may still be worth keeping when it materially reduces memory, cost, or complexity. A change below the noise floor is **unproven**, not a win. There is no universal 5% rule: set a practical threshold from the workload, noise, operational budget, and added complexity.

## Phase 5 — Correctness and business-logic gates

Use references/behavior-preservation.md. At minimum, protect:

- Return values, ordering, null/empty/malformed input behaviour, exceptions and error codes.
- State transitions, persistence semantics, transaction boundaries, retries, idempotency, and event ordering.
- Authentication, authorization, tenant/data isolation, validation, rate limits, and security invariants.
- Money, currency conversion, decimal scale, rounding, overflow, time zones, dates, and locale semantics.
- Concurrency, race freedom, cancellation, deadlines, timeouts, backpressure, and resource limits.
- API, CLI, file-format, database-schema, serialization, and backward compatibility.
- Logging/audit events, metrics, tracing, and externally observable side effects.

For pure deterministic functions, compare old and new implementations on deterministic edge-case corpora, generated/property-based inputs, and fuzzed inputs. Preserve the old implementation as an oracle only in test code or an isolated harness. For stateful or side-effecting paths, compare observable event traces/state snapshots in an isolated test environment; never run both versions against live production side effects.

Exact byte equality is appropriate only when the contract requires it. Where the contract permits floating-point variation or nondeterministic output, define explicit, domain-approved tolerances and invariants rather than inventing permissive comparisons.

## Phase 6 — Acceptance and final report

A candidate is **VERIFIED** only when all of the following are true:

- The baseline and candidate workloads are comparable.
- Correctness tests pass, including relevant edge/property/concurrency/contract tests.
- Existing tests and baseline evaluation assets were not weakened or modified.
- Independent business-logic and adversarial reviews have no unresolved critical findings.
- The primary metric improves beyond benchmark noise and practical threshold.
- Secondary metrics remain within declared budgets.
- The change is maintainable, scoped, and documented.
- The experiment log contains raw evidence and the exact commands/revisions.

Use these statuses honestly: VERIFIED, PARTIALLY VERIFIED, REJECTED, REGRESSION, INCONCLUSIVE, or BLOCKED. An optimization proposal is not a verified result.

The final response must contain:

1. Executive result: objective, baseline, best verified improvement, and caveats.
2. Ranked checklist with status, source location, measured impact, and one-line fix.
3. Flame/profile breakdown with inclusive/self cost only where actually measured.
4. Before/after table for primary and secondary metrics.
5. Correctness matrix: tests, equivalence checks, business invariants, compatibility, and reviewer findings.
6. Experiment log including discarded ideas and why they failed.
7. Exact commands, environment, commit SHAs, and reproducibility steps.
8. Remaining opportunities, risks, and what was not tested.

Never claim 10x unless the measured result demonstrates 10x on the declared workload. Never claim zero regressions beyond the coverage and environments actually checked.

## Reference files

- Profile to ranked todo: references/flame-graph-to-todo.md
- Profile ranker: scripts/rank_profile.py
- Protected-file tripwire: scripts/check_protected_files.py
- Optimization techniques: references/optimization-catalog.md
- Profiling, flame graphs, and measurement: references/profiling-and-benchmarking.md
- Behaviour and business-logic protection: references/behavior-preservation.md
- Swarm roles and coordination: references/swarm-orchestration.md
- Language/runtime techniques: references/runtime-playbooks.md
- Experiment contract: templates/experiment-plan.md
- Experiment log: templates/experiment-log.md
- Source bibliography: SOURCES.md
