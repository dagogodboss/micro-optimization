# Swarm Orchestration Playbook

## 1. Roles and authority

The **Orchestrator** is the parent session. It owns scope, task allocation, sequencing, synthesis, and final status. It does not outsource accountability.

Specialists:

- **Performance Scout:** profiles, traces, workload, hotspot ranking.
- **Algorithm Architect:** complexity, data structures, redundant work and structural alternatives.
- **Runtime/Memory Specialist:** GC, allocator, JIT, compiler, memory layout and locality.
- **Database/I/O Specialist:** query plans, calls, queues, network and storage.
- **Business-Logic Police:** read-only invariant discovery and semantic review.
- **Test-Integrity Police:** read-only test/harness inventory and regression-gap analysis.
- **Benchmark Statistician:** metric design, sampling, noise, confidence and trade-offs.
- **Implementer:** only agent permitted to modify its assigned source files.
- **Tester:** runs the declared correctness suite and additive checks; does not change tests/harness.
- **Adversarial Reviewer:** independent read-only review of final candidate diff.
- **Release Integrator:** checks status, reproducibility, commits and handoff; no merge without authorization.

For small tasks combine specialist roles only if independence is retained. Do not combine the implementation and final approval role.

## 2. Dispatch strategy

### First wave — parallel, read-only
Dispatch Performance Scout, Algorithm Architect, Runtime/Memory Specialist, Business-Logic Police, Test-Integrity Police, and Benchmark Statistician. Add Database/I/O Specialist where relevant. Ask for separate findings, not a shared draft, to preserve independent hypotheses.

Every agent returns:
- Summary and confidence.
- Evidence with file paths, lines, symbols, and profile metrics.
- Concrete hypothesis and falsifiable experiment.
- Risks/invariants.
- What evidence would disprove the hypothesis.
- Open questions.

### Synthesis
The Orchestrator deduplicates findings, resolves contradictions, maps each candidate to expected impact and risk, and publishes a ranked backlog. Do not let agents vote based on intuition; evidence quality and workload impact matter.

### Second wave — scoped implementation
Assign one Implementer per isolated change set. Provide:
- Exact owned paths.
- Explicit excluded paths (tests, fixtures, benchmark harness, security-sensitive files, migrations, API contracts).
- One hypothesis.
- Required tests and benchmark commands.
- Expected metric direction and regression budgets.
- Branch/worktree and integration rules.

Implementation agents may add tests only as additive files or non-weakening assertions where allowed. They may not rewrite existing evaluation assets.

### Third wave — independent verification
Run Tester, Business-Logic Police, Test-Integrity Police, Benchmark Statistician, and Adversarial Reviewer against the resulting diff. Give reviewers the original task, baseline SHA, invariant table, full diff, and raw benchmark outputs—not only the implementer's explanation.

Reviewers must explicitly say PASS, FAIL, INCONCLUSIVE, or BLOCKED. Findings need severity, path/line, scenario, and evidence.

## 3. Claude Code runtime choices

- **Agent Teams:** use only if the current runtime supports them and they are enabled. They coordinate independent Claude Code sessions and allow direct teammate communication, but are documented as experimental. Do not silently change global/project settings to enable them.
- **Subagents:** preferred reliable fallback for isolated specialist work. Store the supplied agent profiles under .claude/agents/ in the consuming project or ~/.claude/agents/ for user-wide access.
- **No delegation API available:** execute separate read-only passes with distinct role prompts; clearly disclose that agents were not actually spawned.

Agent-team guidance from the platform documentation recommends starting with research/review tasks and avoiding two teammates editing the same file. This playbook follows that principle.

## 4. Parallelism and isolation

- Parallel reads and reviews are encouraged.
- Parallel writes are not a default. Use disjoint path ownership or separate worktrees with an explicit cherry-pick/merge plan.
- One writer per path at a time.
- Do not share mutable temporary files, test databases, benchmark outputs, or caches between workers unless isolated by namespace.
- Do not allow workers to update the primary experiment log concurrently; the Orchestrator serializes log writes.
- Keep baseline and candidate outputs immutable and separately named.
- Bound the swarm: normally 4–7 specialists, 1–2 implementers. More agents can increase duplicated work, coordination cost, and conflicts.

## 5. Conflict resolution

When specialists disagree:
1. State the disputed assumption.
2. Identify the measurement or source that could settle it.
3. Run a bounded experiment or request the missing evidence.
4. Prefer the simpler option when measured results are equivalent.
5. Escalate semantic/product trade-offs to the user instead of choosing silently.

## 6. Cost and stop controls

Set a maximum iteration count, time/compute/token budget if supported, and a stop condition. Never instruct agents to run forever or create unlimited threads. Stop when:
- No high-confidence opportunities remain.
- Candidate improvements are below the noise floor after adequate repeats.
- Correctness or business invariants cannot be preserved.
- The budget is reached.
- The next best idea has a lower expected value than its risk/complexity.

Preserve failed ideas and learning notes so later agents do not repeat the same experiment.
