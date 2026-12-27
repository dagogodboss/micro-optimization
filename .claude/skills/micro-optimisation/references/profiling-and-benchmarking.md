# Profiling and Benchmarking Protocol

## 1. Classify the bottleneck first

Classify the target as one or more of:

- CPU execution: parsing, algorithms, encoding, crypto, compression, computation.
- Allocation/GC: churn, object creation, copying, boxing, allocator contention, pauses.
- Retained memory: leaks, unbounded caches, oversized object graphs, fragmentation.
- Wait time: locks, queues, thread pools, event loop, scheduler, downstream services.
- I/O: database, filesystem, network, RPC, DNS, TLS, serialization.
- Data movement: memory bandwidth, cache misses, NUMA, copies, host/device transfer.
- Frontend: resource loading, rendering, layout, hydration, long tasks, interactions.
- Startup/build/test: imports, compilation, test setup, CI graph.
- Cost/energy: CPU-seconds, memory-hours, network/egress, storage, accelerator time.

Do not use a CPU flame graph to explain blocked time. Use wall-clock tracing, scheduler/lock/block profiles, distributed traces, query plans, or queue metrics as appropriate.

## 2. Flame graph reading: avoid a common analytical error

In a conventional CPU flame graph:

- Each rectangle is a stack frame.
- Vertical position is stack depth/ancestry, not elapsed time.
- Horizontal position is the sample population; left-to-right ordering does not represent time.
- Width generally represents inclusive samples/time: the frame plus descendants in the sampled stacks.
- The top frame is the sampled on-CPU leaf; frames below it are callers/ancestry.

A wide frame may be expensive because it is called often, because its descendants are expensive, or both. Width alone is not self cost. A normal flame graph does not automatically provide separate self-time percentages. Obtain self cost from raw folded stacks, the profiler's flat/self table, caller/callee output, or an explicit self/inclusive metric.

Use the right profile:
- CPU: where execution samples are spent.
- Wall-clock: time elapsed including waiting.
- Heap live/in-use: retained memory at capture.
- Allocation space/count: cumulative allocation churn.
- Lock/block: contention and waiting.
- Scheduler/thread/goroutine: runnable, blocked, context switching, oversubscription.
- I/O: syscalls, disk, network, page faults, query plans.
- Tracing: critical path and distributed dependency timing.

Profiles are samples and may have bias or overhead. Record sample duration, frequency, environment, profiler settings, and known blind spots. Do not compare profiles gathered with materially different configurations without qualification.

## 3. Evidence hierarchy

Prefer, in order:

1. Raw profile data: folded stacks, pprof, perf script, Speedscope, Chrome trace/CPU profile, JFR, heap profiles, allocation profiles, query plans, distributed traces.
2. Text/tabular profile reports with exact symbols, sample counts, self and inclusive metrics.
3. Reproducible benchmark outputs plus source-level call paths.
4. Flame graph image or screenshot as a visual overview.
5. Unprofiled code intuition as a hypothesis only.

Always inspect relevant source and callers. Symbol names may be inlined, merged, sampled inaccurately, or missing due to stripped symbols.

## 4. Benchmark design

### Define the contract

Choose one primary metric and declare direction/unit. Examples:

- Latency: p50/p95/p99 milliseconds per operation/request.
- Throughput: operations or requests per second at a declared concurrency.
- CPU: CPU-seconds per operation or CPU utilization at target throughput.
- Memory: allocations/op, allocated bytes/op, peak RSS, retained heap.
- Database: query count, rows scanned/returned, buffer reads, lock wait, query duration.
- Frontend: LCP, INP, CLS, TTFB, JS transfer size, long-task duration.
- Build/test: cold and incremental duration, cache hit ratio, resource use.
- Cost: cost per request/job/customer or resource consumption per unit of work.

List secondary metrics and explicit regression budgets. Prefer a multi-objective/Pareto view when latency, memory, throughput, cost, or reliability trade off. Do not hide a regression by changing the primary metric after seeing results.

### Keep runs comparable

- Use the same commit base, workload, input distribution, fixture version, environment, flags, dependency versions, concurrency, and measurement boundaries.
- Warm the JIT/runtime/caches as appropriate, but separately measure cold start if it matters.
- Run correctness checks before performance measurement.
- Run uninstrumented benchmarks for timing; use profilers in separate diagnostic runs unless the tool specifically supports low-overhead sampling.
- Avoid CPU contention, thermal/power changes, frequency scaling, noisy neighbours, and background jobs where controllable. Record unavoidable variation.
- Interleave or randomize baseline and candidate runs to reduce drift; retain raw samples.
- Do not drop outliers silently. Classify them using a predeclared policy and show both raw and summarized results.
- Measure enough samples for the statistic being reported. p99 from a handful of samples is meaningless.
- Do not report only the best-of-N run. Prefer medians, distributions, confidence intervals, and an effect size.
- Repeat an experiment when the observed gain is near the noise floor.
- Use production-like volume and skew; toy datasets often change query plans and cache behaviour.

### Statistical decision

Use a benchmark framework with statistical analysis when available. Criterion.rs, for example, has warm-up, sampling, analysis, comparison, and bootstrap-based confidence estimation.

For custom benchmarks:
- Report sample count, median, p95/p99 where sample volume supports them, IQR/dispersion, and confidence intervals for the effect where practical.
- Prefer paired comparisons on matched workloads and randomized order. Preserve the pairing in the experiment artifact.
- Treat an improvement as credible only when its magnitude exceeds measurement noise and a predeclared practical threshold.
- Mark an effect INCONCLUSIVE if the interval spans no change or the environment is not comparable.
- If a metric improves but another exceeds its regression budget, reject or explicitly re-scope with human approval.

Do not mandate a universal percentage threshold. A 1% gain can matter at huge scale; a 10% microbenchmark gain can be irrelevant in production. Consider end-to-end contribution, complexity, operational risk, and noise.

## 5. Microbenchmarks versus system benchmarks

Microbenchmarks answer a narrow question: cost of a function, allocation, parser, data structure, or primitive. They are easy to distort through constant folding, dead-code elimination, JIT warm-up, CPU caches, branch prediction, unrealistic input sizes, and harness overhead.

System/load benchmarks answer whether users or operators benefit under realistic traffic, concurrency, failure, data, and resource constraints.

Use both:
- Microbenchmark the local mechanism.
- Run representative integration/end-to-end benchmark to confirm system-level benefit.
- Check throughput/latency curves at multiple concurrency levels.
- Test saturation, queue buildup, and tail latency—not only the uncongested happy path.

## 6. Common tool families

Select current tools for the detected runtime and target:

- Linux/system: perf stat/record/report, eBPF/bpftrace, flamegraphs, perf sched/lock, iostat, pidstat, vmstat, strace, heaptrack, Valgrind/Callgrind.
- Go: runtime/pprof, net/http/pprof, go test benchmarks, trace, benchmem, escape analysis, PGO.
- Node/V8: built-in --prof, inspector/DevTools CPU profiles, heap snapshots, allocation sampling, perf_hooks, clinic/0x where available.
- Python: cProfile/pstats, sampling profilers such as py-spy or scalene, tracemalloc, timeit, pytest-benchmark/pyperf.
- Rust: Criterion, cargo bench, flamegraph/perf, dhat/heaptrack, cargo bloat, compiler/LLVM output.
- Ruby: StackProf, rbspy, memory_profiler, benchmark-ips, YJIT stats and disassembly where appropriate.
- JVM: JFR/JMC, async-profiler, JMH, GC logs, JIT compilation/inlining logs.
- C/C++: perf, Google Benchmark, Callgrind, heap profilers, sanitizers, compiler optimization remarks, assembly.
- Database: EXPLAIN/EXPLAIN ANALYZE, BUFFERS, query stats, lock views, slow-query logs, tracing, representative statistics.
- Browser: Chrome DevTools Performance/Memory, Lighthouse, Web Vitals/RUM, WebPageTest.

Profiler and benchmark tools change; confirm the current command syntax and version before running.

## 7. Database benchmark caution

EXPLAIN ANALYZE executes the statement. For data-modifying statements this means the modifications and triggers can run. Use a safe transaction/rollback or isolated database and understand what the plan does. EXPLAIN ANALYZE does not necessarily include client network transfer and may have measurement overhead. Do not extrapolate a tiny table's plan to a large production dataset.

## 8. Required experiment artifact

For every run retain:
- Source/base/candidate commit SHA.
- Benchmark and test command, exact output and exit status.
- Raw samples or profile artifact reference.
- Machine/runtime/compiler/database versions and flags.
- Input data/version/seed, concurrency and cache condition.
- Primary and secondary metrics.
- Confidence/noise assessment and decision.
- Notes on profiler overhead and limitations.

If the experiment cannot be reproduced, do not label the improvement verified.
