# Behaviour Preservation and Business-Logic Safety

Performance work is a refactor under a stricter constraint: reduce resource cost while preserving every required observable contract.

## 1. Build an invariant inventory before editing

Read source, tests, API definitions, domain docs, migrations, event schemas, production runbooks, feature flags, and callers. Ask the Business-Logic Police agent to challenge the inventory independently.

Record invariants in a table with: identifier, domain rule, observable behaviour, boundary cases, test or evidence, affected code, severity if violated, and reviewer.

## 2. What must remain equivalent

Inspect all applicable dimensions:

- **Values:** return types, values, ordering, duplicates, null/empty values, precision, rounding, overflow, Unicode, locale and time handling.
- **Failures:** error type/code/message when contractually observable, exception timing, retryability, validation precedence, timeout/cancellation behaviour.
- **State:** database writes, event emission, cache mutation, file output, state transitions, transaction isolation/atomicity, idempotency, rollback.
- **Ordering:** list ordering, stable sorting, event order, FIFO/LIFO semantics, concurrency ordering, deterministic serialization.
- **Security:** authentication/authorization, tenant separation, validation, sandboxing, rate limits, resource limits, secrets and data exposure.
- **Compatibility:** API and CLI contracts, schema evolution, wire/file formats, database migration compatibility, supported runtimes and platforms.
- **Operations:** metrics, audit trails, logs, tracing, alerts, timeouts, retries, health checks, circuit breakers, graceful shutdown.
- **Performance under load:** bounded memory/queues, fairness, starvation, backpressure, tail latency, resource exhaustion, concurrency safety.

Do not assume a behaviour is unimportant because it is undocumented. Confirm with owners/tests/callers or record uncertainty.

## 3. Equivalence strategy by code type

### Pure deterministic functions
- Preserve the original implementation as a test oracle if doing so is safe.
- Use the same seeded input corpus for old/new.
- Cover empty, singleton, typical, boundary, maximum-size, malformed, duplicate, Unicode, null, and adversarial inputs.
- Add property-based/metamorphic/fuzz tests.
- Compare return type/value, ordering, exceptions, and permitted precision.
- Ensure the comparison itself does not benchmark one path differently or mutate shared inputs.

### Stateful functions and services
- Use isolated test databases, in-memory fakes, deterministic fixtures, or disposable environments.
- Compare state snapshots, emitted events, audit records, outbound request intents, and observable traces.
- Test transaction commit/rollback, duplicate delivery, retries, timeout, cancellation, concurrent requests and crash recovery.
- Do not run both versions against production or external live side effects. Never double-charge, double-send, double-book, or double-write.

### Concurrent code
- Add stress/property tests and race detectors/sanitizers where available.
- Check ordering, linearizability/atomicity requirements, lock scope, deadlocks, starvation, cancellation, shutdown and resource bounds.
- Re-run tests under multiple worker counts and contention patterns.
- Do not trade a deterministic contract for a faster non-deterministic result without explicit product approval.

### Floating-point/numerical paths
- Determine whether exact bitwise output is contractually required.
- If not, use documented absolute/relative error bounds, ULP checks, monotonicity and domain invariants approved by the domain owner.
- Check overflow, underflow, NaN, infinities, cancellation, numerical stability and accumulation order.
- Never loosen tolerances merely to make the new implementation pass.

## 4. Business-logic risk checklist

Check explicitly for:

- Money/currency: integer minor units or approved decimal type, rounding mode, FX direction/spread, fee order, precision, limits, refunds and reconciliation.
- Identity/access: tenant/user scoping, role/permission checks, object ownership and privilege boundaries.
- Workflow: allowed state transitions, terminal states, retry and duplicate semantics, expiry, cancellation and compensating actions.
- Time: UTC/local conversion, daylight-saving changes, date boundaries, inclusive/exclusive intervals, calendar rules.
- Inventory/quotas: atomic reservation, oversell prevention, concurrent decrement, release and expiry.
- Messaging/events: ordering, deduplication, delivery guarantees, signatures, replay protection and idempotency.
- Data: soft-delete filters, tenant filters, privacy retention, auditability, schema compatibility and backfills.
- Limits: pagination, request/body size, recursion depth, rate limits, timeouts and memory ceilings.

This list is a prompt for discovery, not a claim that every project has these domains.

## 5. Protect the test and evaluation baseline

- Existing tests, contract suites, golden files, baseline fixtures and benchmark workloads are evaluation assets. Do not edit/delete/skip/xfail them or relax assertions to make the candidate pass.
- New tests are additive and encouraged. The implementer should add a new test or fixture instead of rewriting an existing expected result.
- A test owner may separately approve a correction to a demonstrably wrong test, but it must be a distinct change with rationale and review—not bundled as an optimization.
- Snapshot the baseline test inventory and relevant hashes before experiments. Inspect the complete diff after each experiment.
- Use scripts/check_protected_files.py as a coarse tripwire for modified/deleted baseline tests and explicitly listed protected harness files.
- Prompt rules are not hard security boundaries. Use repository permissions, protected branches, CODEOWNERS, mandatory CI, and independent human review where the environment supports them.
- The checker can itself be modified; protect it through normal repository ownership and CI review. Do not claim a script makes the policy tamper-proof.

## 6. Rollback without destroying user work

- Prefer one candidate per isolated branch or Git worktree.
- Record the exact candidate commit and touched paths.
- On failure, abandon or delete only the isolated candidate worktree/branch after verifying it contains no user-owned data.
- In shared branches, use a narrowly scoped revert commit after review.
- Never use git reset --hard, git clean -fd, git checkout -- ., forced pushes, broad stash/pop workflows, or blanket restore commands against a workspace that may contain user changes.
- Do not auto-resolve conflicts by choosing one side. Reconcile and re-run all gates.

## 7. Stop conditions

Stop implementation and report BLOCKED when:
- Business requirements are unknown and the proposed change could alter semantics.
- Existing tests are failing and no valid baseline can be established.
- The required workload/data cannot be reproduced safely.
- The candidate needs schema/API/serialization changes not authorized by the task.
- A security or data-isolation invariant cannot be proven.
- Baseline user changes or repository state cannot be isolated safely.
- A performance claim depends on production activity that cannot be accessed lawfully or safely.
