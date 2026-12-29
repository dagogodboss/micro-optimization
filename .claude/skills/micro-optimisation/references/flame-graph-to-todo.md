# Flame graph to todo

Record a profile, rank it, and make the ranking the todo list. `SKILL_DIR` is the folder that holds SKILL.md.

## 1. Record

Run a representative workload long enough to collect thousands of samples. Time it separately without the profiler: that number is the baseline.

On a short run, startup hides the real hot spot. If module loading or `(outside app code)` ranks near the top and startup is not the target, repeat the workload in a loop until startup is a few percent of the profile, then rank again.

| Runtime | Record | Ranker input |
|---|---|---|
| Node | `node --cpu-prof --cpu-prof-dir=prof app.js` | One file in `prof/`. Node writes one per thread. |
| Python, no install | `python3 -m cProfile -o run.prof app.py` | `run.prof` |
| Python, sampled | `py-spy record -f raw -o run.folded -- python3 app.py` (macOS needs sudo) | `run.folded` |
| Go | `go test -bench . -cpuprofile cpu.out`, then `go tool pprof -top cpu.out` | Read `flat` as self and `cum` as inclusive |
| Browser | DevTools, Performance panel, save the profile | A `.cpuprofile` only. Trace JSON is a different format. |
| Linux native | `perf record -g`, then `perf script` through FlameGraph's `stackcollapse-perf.pl` | The folded output |

cProfile measures wall-clock time and is unreliable for threaded programs. Sleeps and I/O rank beside real work. It also adds cost to every Python call, so it overstates small functions called often. Confirm a close ranking with a sampling profiler.

To see the flame graph, open the `.cpuprofile` or folded file in speedscope or DevTools. The file never needs uploading.

## 2. Rank

    python3 "$SKILL_DIR/scripts/rank_profile.py" "$(ls -t prof/*.cpuprofile | head -1)" --target 10

That ranks the newest file. With worker threads, rank each file separately.

Add `--app REGEX` to charge library and runtime time to the nearest caller in the project, for example `--app '/src/'`. Frames in `node_modules` and `site-packages` never count as yours. Run it both ways. The plain ranking says what is hot, and the `--app` ranking says which of your lines caused it.

## 3. Test the 10x claim

Removing a share `s` of the time gives at most `1 / (1 - s)`. A 10x win needs 90% of the time gone.

- **A few functions hold 90%.** 10x is possible. Start with those.
- **The time is spread out.** No single fix gives 10x. Look for a caller with a high inclusive share, and ask whether its whole subtree can run less often, run once, or not run.
- **The process is mostly idle.** The time is in I/O, locks or round trips. Trace those. A CPU profile cannot rank them.

The ceiling is a limit, not a forecast. Report it as a limit.

## 4. Make the todo

Save the output as `.micro-optimisation/todo.md` in the target project, and mirror it in the session's task list. Read the source of each item, then add under it:

- **Cause:** why it costs this much, with `path:line`.
- **Fix:** one change.
- **Check:** the benchmark that would prove the fix wrong.
- **Guard:** the test or business rule that must still hold.

Order by self share, then move an item up only for a stated reason, such as a one-line fix. Tick an item when its benchmark and tests pass, and write the measured result beside it. Profile again after each kept change, because the order moves.

Done when every item has all four lines, or a note saying why it was dropped.
