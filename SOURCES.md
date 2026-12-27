# Research and primary references

Research snapshot: 2026-12-27. Tool syntax and platform capabilities can change; verify current documentation before use.

## Tobi Lütke / Shopify optimization experiment
- Shopify Liquid PR #2056 — benchmark summary, experiment methodology, optimization changes, failed ideas, and workload: https://github.com/Shopify/liquid/pull/2056
- Tobi Lütke's public post reporting 53% faster parse/render and 61% fewer allocations: https://threadreaderapp.com/thread/2032212531846971413.html
- David Senra / Tobi Lütke / DHH conversation transcript containing the "really cracked engineering friend" framing: https://ceointerviews.ai/interview/3550456/
- pi-autoresearch — open-source autonomous experiment loop; useful design reference, not Shopify source code: https://github.com/davebcn87/pi-autoresearch

## Profiling and measurement
- Brendan Gregg, CPU Flame Graphs: https://www.brendangregg.com/FlameGraphs/cpuflamegraphs.html
- Go diagnostics and profiles: https://go.dev/doc/diagnostics
- Go profile-guided optimization: https://go.dev/doc/pgo
- Node.js profiling: https://nodejs.org/learn/getting-started/profiling
- Node.js heap snapshots and their operational risks: https://nodejs.org/learn/diagnostics/memory/using-heap-snapshot
- Python profiling documentation: https://docs.python.org/3/library/profiling.html
- Criterion.rs benchmarking and statistical analysis: https://criterion-rs.github.io/book/
- Java Microbenchmark Harness (JMH): https://github.com/openjdk/jmh

## Databases and distributed systems
- PostgreSQL EXPLAIN: https://www.postgresql.org/docs/current/using-explain.html
- PostgreSQL ANALYZE and planner statistics: https://www.postgresql.org/docs/current/sql-analyze.html
- Google Research, The Tail at Scale: https://research.google/pubs/the-tail-at-scale/

## Claude Code agent and skill architecture
- Skills: https://code.claude.com/docs/en/skills
- Custom subagents: https://code.claude.com/docs/en/sub-agents
- Agent teams: https://code.claude.com/docs/en/agent-teams
- Hooks: https://code.claude.com/docs/en/hooks

## Interpretation notes
- Shopify's PR reports 53% faster combined parse+render, 61% fewer allocations, approximately 120 experiments, and a Ruby 3.4/YJIT benchmark. Its published benchmark ran 20 warm-up iterations and reported the best of 3 runs, with 10 iterations per run and GC disabled. This skill uses the PR as a case study, but strengthens the default measurement protocol with repeated samples, distributions, noise/confidence assessment, explicit secondary-metric budgets, and independent reviewers.
- The Lütke framing is an ambition-setting prompt, not proof that a 10x win exists. The skill must report honestly when the measured opportunity is smaller or no safe optimization is found.
- A conventional flame graph's frame width is inclusive sample cost. Self cost must come from an appropriate profiler report or raw stack analysis; do not infer it visually.
- Agent Teams are documented as experimental and may not be enabled. The skill has subagent definitions and a serial fallback.
