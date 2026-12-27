# Micro-Optimisation Technique Catalog

This is a broad, evidence-oriented technique map, not a command to apply every trick. Select only techniques that match measured bottlenecks and the system's actual workload. Techniques can interact or reverse value across runtimes and hardware. Prove each one.

## 1. Algorithmic and workload-level improvements

- Reduce asymptotic complexity: replace nested scans with hash/index lookup, sorting with selection, repeated traversal with one pass, or quadratic deduplication with sets.
- Choose fit-for-purpose structures: arrays/slices for dense iteration, hash maps for expected constant-time lookup, trees for ordered/range queries, heaps for top-k, tries for prefix lookup, bitmaps/bitsets for dense membership, ring buffers for bounded queues.
- Precompute expensive invariants when inputs are stable; memoize pure results with bounded caches and explicit invalidation.
- Eliminate duplicate work, repeated parsing, repeated validation, redundant conversions, repeated sorting, and repeated aggregation.
- Fuse passes when it removes memory traffic; split passes when fusion damages locality, vectorization, or parallelism.
- Use early exits, short-circuit predicates, selective filtering, and predicate pushdown.
- Reduce work at the source: narrower queries, less data requested, pagination, projection, sampling, incremental updates, delta computation.
- Use streaming/incremental algorithms when retaining the complete input is unnecessary.
- Replace recursive work with iterative traversal only when stack overhead/depth is a measured concern; preserve traversal order and termination semantics.
- Use divide-and-conquer, pruning, branch-and-bound, sparse algorithms, approximate algorithms, or sketching only when approximation is explicitly acceptable.
- Use specialized algorithms for small/fixed domains, bounded integer keys, sorted data, repeated prefixes, or known input distributions.
- Apply Amdahl's law: optimizing a tiny fraction of total execution cannot produce a large end-to-end gain.

## 2. Allocation, memory, and object lifetime

- Avoid temporary objects, arrays, maps, tuples, closures, boxing, wrapper objects, and intermediate strings in hot loops.
- Reuse buffers and scratch storage with clear ownership and concurrency rules.
- Reserve known capacity for collections and builders; avoid repeated growth/copying.
- Use views/slices/iterators or borrowed references when lifetime and aliasing rules make them safe.
- Avoid unnecessary copies, conversions, deep clones, and repeated serialization/deserialization.
- Delay allocation and initialization until the value is actually needed (lazy initialization).
- Represent empty immutable values with safe shared constants where the language permits.
- Reduce retained object graphs and accidental captures; shorten object lifetimes and remove unbounded caches.
- Consider arenas, region allocation, object pools, slab allocators, stack allocation, value types, or escape-analysis improvements only after measuring allocator/GC costs.
- Avoid pools that increase retention, contention, stale-state leakage, or memory spikes.
- Use compact representations, packed flags, interned symbols, small integer encodings, or typed arrays only when profiles justify them.
- Reduce pointer chasing and improve data locality; consider struct-of-arrays versus array-of-structs for measured access patterns.
- Check false sharing, cache-line contention, alignment, NUMA placement, and working-set size in low-level/high-throughput systems.
- Reduce GC roots, allocation churn, promotion, fragmentation, and oversized heaps; tune GC only after application-level allocation sources are understood.
- Consider zero-copy I/O and buffer ownership carefully; aliasing and lifetime bugs can outweigh saved copies.

## 3. CPU, interpreter, JIT, and compiler

- Profile hot functions and call sites; optimize frequent paths rather than visually complicated code.
- Remove repeated dynamic dispatch, reflection, virtual calls, boxing/unboxing, expensive polymorphic call sites, and generic indirection when actually hot.
- Use fast paths for common input shapes, with a fully correct fallback for uncommon cases.
- Hoist loop-invariant work, precompile regular expressions, cache parsed schemas, and avoid repeated dynamic compilation.
- Improve branch predictability only when branch-miss counters or profiles justify it. Branchless code is not automatically faster.
- Enable or evaluate compiler optimizations, LTO, PGO/FDO, JIT warm-up, devirtualization, inlining, escape analysis, vectorization, constant folding, and dead-code elimination.
- Improve SIMD/vector processing, batching, unrolling, and contiguous access when supported and measured.
- Avoid forcing inlining, loop unrolling, manual assembly, unsafe code, or compiler flags without generated-code and benchmark evidence.
- Compare optimized builds with debug builds; ensure benchmark flags match production.
- Separate cold-start, JIT warm-up, steady-state, and tiered compilation effects.
- Inspect generated assembly/IR, compiler optimization remarks, deoptimization reasons, and code cache pressure for runtime-specific cases.
- Avoid microbenchmarks that allow dead-code elimination, constant folding, escape removal, or unrealistic branch prediction to invalidate the result.

## 4. Parsing, strings, regex, and serialization

- Avoid repeated parse/format cycles; retain structured representations where lifecycle allows.
- Precompile regexes and schemas; replace complex regex with a simpler parser only when grammar is fully preserved.
- Use byte-oriented scanning, spans, cursors, substring views, or native scanning APIs when they demonstrably beat the existing parser.
- Avoid split/join chains, repeated trim/replace, temporary MatchData, and intermediate token arrays when profiled.
- Use specialized parsers for simple/common grammar forms with a canonical fallback for full syntax.
- Reduce JSON/XML/protobuf encoding work through narrower payloads, schema reuse, streaming, direct encoders, or protocol changes only when compatibility allows.
- Reuse encoders/decoders only if state is reset safely and concurrent use is correct.
- Avoid text formats for internal high-volume paths when a stable binary format is already part of the contract; do not change wire formats casually.
- Preserve whitespace, escaping, Unicode, invalid encoding, numeric, and malformed-input semantics exactly where required.

## 5. Database and persistence

- Inspect actual query plans, row estimates, row counts, loops, buffer hits/reads, temp spill, lock waits, WAL, and query latency.
- Fix N+1 queries with joins, eager loading, batching, or request-scoped data loaders.
- Add or adjust composite, covering, partial, expression, or filtered indexes for real predicates and ordering; account for write amplification, bloat, and storage.
- Push filters/projections/aggregations into the database when it reduces transferred and materialized data.
- Avoid SELECT * and fetch only required columns/rows.
- Use prepared statements and query-plan reuse where safe and supported.
- Batch inserts/updates and use bulk operations; tune batch size against lock duration, memory, and transaction limits.
- Review join order/strategy, sort/hash spills, cardinality estimates, statistics freshness, and parameter-sensitive plans.
- Avoid redundant ORM hydration, object tracking, identity-map work, lazy-load cascades, and per-row application callbacks.
- Use keyset pagination for deep sequential pagination when order and cursor semantics allow; preserve stable ordering and snapshot consistency.
- Consider partitioning, materialized views, denormalized read models, CQRS, caching, or read replicas only when scale and consistency requirements justify them.
- Reduce transaction duration and lock scope; preserve isolation, atomicity, constraints, and rollback semantics.
- Validate query changes on representative data volumes and distributions. EXPLAIN ANALYZE executes statements; data-modifying statements can have side effects.

## 6. Caching

- Cache expensive pure computations, parsed templates, metadata, authorization decisions, or read models only with explicit correctness rules.
- Choose cache scope: request, process, distributed, CDN, browser, database, or build cache.
- Define key completeness, versioning, TTL, invalidation, freshness, negative caching, stampede control, stale-while-revalidate, eviction, and maximum size.
- Prevent cross-tenant or cross-user leakage; include every security-relevant dimension in keys.
- Use request coalescing/singleflight for duplicate concurrent misses when safe.
- Avoid caching highly variable data, unbounded keys, write-heavy values, or data whose staleness violates the product contract.
- Measure hit ratio, miss penalty, memory, invalidation cost, and tail latency—not just lookup time.
- Prefer removing redundant work over adding a cache when possible.

## 7. Concurrency, parallelism, and scheduling

- Find lock contention, queueing, blocking, scheduler overhead, oversubscription, context switching, thread-pool starvation, and head-of-line blocking.
- Reduce critical-section duration; move expensive work outside locks; use immutable snapshots or copy-on-write where appropriate.
- Consider lock striping, sharding, atomics, read/write locks, optimistic concurrency, batching, work stealing, or actor/message-passing models only when measured.
- Bound concurrency and queues; add backpressure, load shedding, deadlines, cancellation, and admission control.
- Tune worker counts to CPU, I/O, downstream limits, and workload shape rather than blindly increasing parallelism.
- Parallelize coarse independent work; avoid fine-grained tasks that cost more to schedule than they save.
- Prevent races, deadlocks, starvation, priority inversion, reorderings, duplicate execution, and non-deterministic state updates.
- Evaluate false sharing, NUMA, CPU affinity, and memory bandwidth in native high-throughput software.
- Use hedged/speculative requests or request duplication only with cancellation, budgets, idempotency, and tail-latency evidence.

## 8. I/O, networking, and distributed systems

- Reduce round trips through batching, pipelining, multiplexing, coalescing, and request aggregation.
- Reuse database, HTTP, RPC, and file handles with safe pool sizing and lifecycle management.
- Stream large payloads; apply backpressure; avoid unbounded buffering.
- Use compression when bandwidth savings exceed CPU and latency costs; consider payload shape and compressibility.
- Avoid redundant headers, metadata, polling, chatty RPCs, and repeated DNS/TLS/connection setup.
- Tune timeouts, retries, exponential backoff, jitter, connection limits, keep-alive, and circuit breakers without violating deadlines or retry safety.
- Reduce fan-out and critical-path dependencies; parallelize independent calls only with bounded concurrency and cancellation.
- Improve locality through placement, caching, data partitioning, or smaller payloads.
- Measure DNS, TLS, connection setup, serialization, network transfer, server work, queueing, and client processing separately.
- Preserve delivery guarantees, idempotency, consistency, ordering, and failure semantics.

## 9. Frontend, rendering, and user-perceived performance

- Measure real-user and lab metrics separately: LCP, INP, CLS, TTFB, long tasks, hydration, interaction latency, and route transitions.
- Reduce JavaScript/CSS/font/image payloads; split code by route/feature; remove unused code; tree-shake and compress.
- Defer non-critical work and third-party scripts; avoid delaying the critical rendering path.
- Optimize image formats, responsive sizing, decoding, priority, lazy loading, and cache policy; do not lazy-load the true LCP image.
- Reduce DOM size, layout thrashing, forced synchronous layouts, excessive re-renders, hydration mismatch, and expensive component trees.
- Batch state updates; memoize only expensive stable computations; virtualize long lists; use workers for CPU-heavy tasks where beneficial.
- Use SSR, streaming SSR, static generation, islands, or partial hydration based on dynamic needs and cacheability.
- Cache at browser/CDN/edge layers with correct invalidation and user-specific variation keys.
- Measure real devices, network conditions, CPU throttling, and production field data; do not optimize solely for desktop Lighthouse scores.

## 10. Startup, build, and developer-feedback performance

- Separate cold start from warm start; profile imports, module initialization, dependency injection, reflection, plugin loading, and configuration parsing.
- Lazy-load non-critical modules and defer optional initialization.
- Reduce dependency graph size, generated code, build graph invalidation, unnecessary compilation, repeated codegen, and serial build steps.
- Use incremental builds, compiler caches, remote caches, content-addressed artifacts, and parallel builds with deterministic inputs.
- Cache test fixtures safely; avoid repeated environment bootstrapping; use test-level parallelism only when tests are isolated and reliable.
- Optimize CI scheduling, artifact transfer, Docker build layers, package installation, and cache keys.
- Never reduce test coverage or skip required integration/browser/contract suites merely to make CI faster.

## 11. Storage, filesystems, and memory-mapped workloads

- Reduce small random I/O, syscalls, fsync frequency, metadata operations, and redundant reads/writes.
- Batch file operations and use sequential access when workload semantics allow.
- Use mmap, direct I/O, async I/O, io_uring, sendfile, splice, or zero-copy APIs only when supported and measured.
- Tune buffer sizes and read-ahead to access patterns.
- Reduce durable-write frequency only when durability guarantees remain unchanged.
- Check filesystem cache, page faults, write amplification, storage queue depth, and fsync latency.

## 12. GPU, numerical, and data workloads

- Measure host-to-device transfers, kernel occupancy, memory bandwidth, launch overhead, synchronization, and data layout.
- Batch small kernels and transfers; fuse kernels only when register pressure and occupancy remain healthy.
- Use vectorized/batched libraries and optimized kernels before custom low-level code.
- Use mixed precision, reduced precision, quantization, pruning, or approximation only when application accuracy/error budgets explicitly allow it.
- Improve locality, coalescing, reuse, and tiling; avoid unnecessary CPU/GPU synchronization.
- Validate deterministic and numerical requirements, overflow, stability, and domain error bounds.

## 13. Common anti-patterns to reject unless proven

- Blindly replacing loops with comprehensions or vice versa.
- Rewriting regexes into manual byte loops without grammar equivalence and a benchmark.
- Replacing a built-in operation with handwritten code because it looks lower-level.
- Pooling every object, adding global caches, or making everything lazy.
- Adding threads, async, locks, atomics, or SIMD without proving the bottleneck class.
- Making code branchless, inlining aggressively, pinning CPU cores, changing GC flags, or using unsafe code without evidence.
- Optimizing a microbenchmark that does not represent end-to-end traffic.
- Using the best run, one timing, or profiler-instrumented timing as proof.
- Trading away correctness, observability, security, portability, maintainability, or failure behaviour for a small local win.
