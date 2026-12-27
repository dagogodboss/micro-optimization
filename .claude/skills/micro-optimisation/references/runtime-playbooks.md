# Language and Runtime Playbooks

These are starting points, not universal rules. Confirm the project's exact runtime version and use its current tool documentation.

## Go
- Start with go test -bench, -benchmem, CPU and memory profiles, pprof, runtime trace, goroutine/block/mutex profiles.
- Inspect allocations and escapes with compiler diagnostics; remove copies/conversions and avoid interface/reflect overhead only on measured paths.
- Benchmark slice/map capacity, string/byte conversions, pooling, sync.Pool, contention, goroutine counts, channel/task granularity, and buffer reuse.
- Consider PGO using representative production profiles. Do not feed narrow microbenchmarks into PGO and expect whole-program benefit.
- Do not assume pooling, manual loops, unsafe pointers, or fewer allocations always improve throughput.

## Node.js / TypeScript / V8
- Use Node's built-in CPU profiler, inspector/DevTools, perf_hooks, event-loop delay/utilization, heap snapshots, allocation sampling, and GC diagnostics.
- Separate startup, JIT warm-up, steady state, event-loop blocking, async wait, and native-addon work.
- Investigate repeated JSON serialization, object churn, deopts, megamorphic call sites, regex compilation, promise/task fan-out, buffer copies, and synchronous I/O.
- Consider streams, backpressure, worker_threads, worker pools, native APIs, and bounded concurrency only when the workload warrants them.
- Check heap snapshots in a safe process; snapshot creation can pause execution and consume substantial additional memory. Protect diagnostic endpoints.

## Python
- Use cProfile/pstats for call-level detail; sampling profilers for low-overhead production-like diagnosis; tracemalloc or memory profilers for allocation/retention; timeit/pyperf or project benchmark suites for timing.
- Distinguish Python interpreter time from C-extension/native code and I/O wait.
- Reduce repeated object creation, Python-level dispatch, attribute/global lookup in tight loops, unnecessary conversions, and repeated parsing when profiled.
- Consider built-ins/vectorized libraries, NumPy, Cython/Rust extensions, multiprocessing, asyncio or threads according to the GIL/runtime version and workload.
- Do not assume multiprocessing helps when serialization/process startup dominates. Avoid comparing profiler-instrumented Python to native code as if overhead were equal.

## Rust
- Use Criterion for statistical microbenchmarks, cargo bench, perf/flamegraph, allocation/heap profilers, cargo bloat, and compiler/LLVM output.
- Examine ownership-driven copies, allocations, cloning, iterator/collection materialization, bounds checks, inlining, code size, cache locality, async task allocation and contention.
- Prefer borrowing and appropriate data layouts where lifetimes remain clear. Consider arenas, smallvec/arrayvec, bytes, pooling, or unsafe code only with evidence and safety review.
- Benchmark release builds with production-relevant flags; avoid compiler dead-code elimination and constant folding in benchmark harnesses.

## Ruby
- Use StackProf/rbspy for CPU, memory_profiler for allocations, benchmark-ips/benchmark-driver for timing, GC stats and YJIT stats/disassembly when available.
- Investigate object allocation/GC, regex MatchData, repeated String/Array/Hash creation, dynamic dispatch, method lookup, blocks/closures, and parser/tokenizer paths.
- Test C-extension/library methods against Ruby-level rewrites; the native implementation can be much faster.
- Account for YJIT monomorphism, inline caches, deoptimization and warm-up. A lower allocation count can still be slower.

## JVM / Kotlin / Java / Scala
- Use JFR/JMC and async-profiler for production-like CPU, wall-clock, allocation, lock and native profiles; use JMH for microbenchmarks.
- Inspect GC logs, allocation rate, safepoints, heap retention, escape analysis, inlining, deoptimization, class loading and thread contention.
- Benchmark with warm-up/fork isolation and prevent dead-code elimination; avoid ad hoc loops in a main method.
- Consider object layout, primitive-specialized collections, allocation reduction, stream/lambda overhead, batching, virtual threads and pool sizing only under measured conditions.
- Tune GC/heap only after confirming application allocation and pause characteristics.

## C and C++
- Use perf, compiler optimization reports, assembly, Google Benchmark, Cachegrind/Callgrind, heap profilers, sanitizers and hardware counters.
- Investigate cache misses, branch misses, memory bandwidth, vectorization, allocator overhead, false sharing, lock contention, syscalls and data layout.
- Check LTO/PGO, SIMD, inlining and allocator choices with representative builds and workloads.
- Use sanitizers and concurrency review for any low-level rewrite. Never exchange bounds safety or defined behaviour for speed without explicit approval.

## SQL / PostgreSQL
- Use EXPLAIN (ANALYZE, BUFFERS) in an isolated or safe transaction context, pg_stat_statements/query stats, lock views, auto_explain and realistic data statistics.
- Compare estimated/actual rows, loops, buffer reads, index usage, sort/hash spill, WAL, lock wait and execution time.
- Consider composite/covering/partial indexes, join shape, predicate pushdown, projections, batching, keyset pagination and transaction scope.
- Check write amplification, storage, planner statistics, parameter sensitivity and migration locking.
- Remember EXPLAIN ANALYZE executes the statement and does not include every client/network cost.

## Browser and frontend
- Combine Chrome DevTools, Lighthouse, Web Vitals/RUM and WebPageTest.
- Inspect critical request chain, image/font priority, JS execution, hydration, long tasks, layout/reflow, DOM size, third-party code and caching.
- Measure actual devices/network and field distributions. Optimize the real LCP image/resource, not merely bundle totals.
- Check route-level code splitting, unused code, asset formats, lazy loading, streaming/SSR, list virtualization and render churn.

## Cross-language fallback
If the language is not listed, identify its official profiler, memory/allocation tooling, statistical benchmark harness, runtime/compiler version, and sanitizers. Ask a language specialist agent to verify the current commands. Never invent command flags.
