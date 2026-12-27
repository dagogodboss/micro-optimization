# Experiment Log

Keep this log append-only during a campaign. The Orchestrator is the only writer. Never replace failed experiments with only the successful result.

| Run | Candidate SHA | Hypothesis / change | Correctness | Primary metric | Secondary metrics | Confidence / noise | Decision | Why |
|---:|---|---|---|---:|---|---|---|---|
| 0 | | Baseline | | | | | BASELINE | |

## Environment
- Machine / OS:
- Runtime / compiler / flags:
- Workload / data:
- Concurrency:
- Profiler / benchmark versions:

## Decision rules
- Correctness failure: REJECT.
- Business/security invariant failure: REJECT.
- Primary metric worse beyond noise: REJECT.
- Secondary metric beyond approved regression budget: REJECT or escalate.
- Effect inside noise: INCONCLUSIVE; repeat or abandon.
- Improvement above noise and practical threshold with all gates green: VERIFIED.
