import cProfile
import json
import marshal
import tempfile
import unittest
from pathlib import Path

from scripts.rank_profile import (
    ProfileError,
    ceiling,
    functions_needed,
    load_profile,
    rank,
    render,
)


def write(directory, name, text):
    path = Path(directory) / name
    path.write_text(text, encoding="utf-8")
    return path


def frame(name, url="", line=0, column=0):
    return {
        "functionName": name, "url": url,
        "lineNumber": line, "columnNumber": column,
    }


class RankProfileTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = temp.name

    def test_folded_separates_self_from_inclusive(self):
        path = write(self.dir, "a.folded", "main;parse 90\nmain 10\n")
        profile = load_profile(path)
        self.assertEqual(profile.self_cost, {"parse": 90, "main": 10})
        self.assertEqual(profile.inclusive["main"], 100)
        self.assertEqual([row.name for row in rank(profile)], ["parse", "main"])

    def test_recursion_is_counted_once_in_inclusive(self):
        path = write(self.dir, "r.folded", "main;walk;walk;walk 5\n")
        self.assertEqual(load_profile(path).inclusive["walk"], 5)

    def test_app_filter_charges_library_time_to_nearest_app_frame(self):
        path = write(self.dir, "l.folded", "src/main;src/load;lib/json 8\nlib/boot 2\n")
        profile = load_profile(path, app="^src/")
        self.assertEqual(profile.self_cost, {"src/load": 8, "(outside app code)": 2})

    def test_cpuprofile_times_samples_and_sets_idle_aside(self):
        data = {
            "nodes": [
                {"id": 1, "callFrame": frame("(root)"), "children": [2, 3]},
                {"id": 2, "callFrame": frame("hot", "file:///x/app.js", 4)},
                {"id": 3, "callFrame": frame("(idle)")},
            ],
            "samples": [2, 3, 2],
            "timeDeltas": [0, 100, 300],
            "startTime": 0,
            "endTime": 500,
        }
        profile = load_profile(write(self.dir, "p.cpuprofile", json.dumps(data)))
        self.assertEqual(profile.self_cost, {"hot (/x/app.js:5:1)": 200})
        self.assertEqual(profile.idle, 300)

    def test_same_line_anonymous_functions_stay_separate(self):
        data = {
            "nodes": [
                {"id": 1, "callFrame": frame("(root)"), "children": [2, 3]},
                {"id": 2, "callFrame": frame("", "file:///x/min.js", 0, 5)},
                {"id": 3, "callFrame": frame("", "file:///x/min.js", 0, 90)},
            ],
            "samples": [2, 3], "timeDeltas": [0, 50], "startTime": 0, "endTime": 100,
        }
        profile = load_profile(write(self.dir, "m.cpuprofile", json.dumps(data)))
        self.assertEqual(sorted(profile.self_cost.values()), [50, 50])

    def test_app_filter_never_picks_a_dependency(self):
        text = "/p/src/app.js;/p/node_modules/dep/src/index.js 9\n"
        profile = load_profile(write(self.dir, "d.folded", text), app="/src/")
        self.assertEqual(profile.self_cost, {"/p/src/app.js": 9})

    def test_outside_bucket_is_reported_but_not_ranked(self):
        path = write(self.dir, "o.folded", "lib/a 95\nsrc/b 5\n")
        profile = load_profile(path, app="^src/")
        self.assertEqual([row.name for row in rank(profile)], ["src/b"])
        self.assertIsNone(functions_needed(rank(profile), 10))
        self.assertIn("Outside app code: 95.0%", render(profile, top=10, target=10))

    def test_cprofile_is_labelled_wall_clock(self):
        path = Path(self.dir) / "w.prof"
        profiler = cProfile.Profile()
        profiler.runcall(sum, range(100000))
        profiler.dump_stats(path)
        text = render(load_profile(path), top=5, target=10)
        self.assertIn("Wall-clock total", text)
        self.assertNotIn("On-CPU", text)

    def test_impossible_inclusive_share_warns(self):
        path = Path(self.dir) / "t.prof"
        key = ("a.py", 1, "join")
        path.write_bytes(marshal.dumps({key: (1, 1, 1.0, 2.0, {})}))
        self.assertIn("threads", render(load_profile(path), top=5, target=10))

    def test_malformed_pstats_raises_a_clear_error(self):
        path = Path(self.dir) / "x.prof"
        path.write_bytes(marshal.dumps([1, 2]))
        with self.assertRaises(ProfileError):
            load_profile(path)

    def test_ceiling_is_amdahl_limit(self):
        self.assertAlmostEqual(ceiling(0.9), 10)
        self.assertAlmostEqual(ceiling(0.5), 2)
        self.assertEqual(ceiling(1.0), float("inf"))

    def test_functions_needed_for_target(self):
        path = write(self.dir, "n.folded", "a 60\nb 30\nc 10\n")
        self.assertEqual(functions_needed(rank(load_profile(path)), 10), 2)

    def test_render_is_a_checklist_in_rank_order(self):
        path = write(self.dir, "c.folded", "small 1\nbig 9\n")
        text = render(load_profile(path), top=10, target=10)
        self.assertLess(text.index("- [ ] 1. `big`"), text.index("- [ ] 2. `small`"))

    def test_bad_input_raises_a_clear_error(self):
        for name, text in [
            ("empty.folded", ""),
            ("bad.folded", "no count here\n"),
            ("bad.cpuprofile", "{"),
            ("shape.cpuprofile", "{}"),
        ]:
            with self.subTest(name), self.assertRaises(ProfileError):
                load_profile(write(self.dir, name, text))


if __name__ == "__main__":
    unittest.main()
