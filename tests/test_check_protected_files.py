import unittest

from scripts.check_protected_files import (
    find_violations,
    is_baseline_test_asset,
    matches_protected_path,
)


class ProtectedFilesTests(unittest.TestCase):
    def test_detects_test_directories_and_test_suffixes(self):
        self.assertTrue(is_baseline_test_asset("tests/unit/test_parser.py"))
        self.assertTrue(is_baseline_test_asset("src/parser.test.ts"))
        self.assertTrue(is_baseline_test_asset("spec/models/account_spec.rb"))
        self.assertTrue(is_baseline_test_asset("fixtures/golden/output.json"))

    def test_does_not_flag_normal_source(self):
        self.assertFalse(is_baseline_test_asset("src/parser.ts"))
        self.assertFalse(is_baseline_test_asset("src/latest_report.py"))

    def test_existing_test_modification_is_rejected(self):
        violations = find_violations([("M", "tests/unit/test_parser.py")])
        self.assertEqual(len(violations), 1)

    def test_new_additive_test_is_allowed(self):
        violations = find_violations([("A", "tests/unit/test_new_parser.py")])
        self.assertEqual(violations, [])

    def test_deleted_fixture_is_rejected(self):
        violations = find_violations([("D", "fixtures/golden/result.json")])
        self.assertEqual(len(violations), 1)

    def test_explicit_file_and_directory_protection(self):
        rules = ["bench/run.py", "perf-data/"]
        self.assertTrue(matches_protected_path("bench/run.py", rules))
        self.assertTrue(matches_protected_path("perf-data/corpus.json", rules))
        self.assertFalse(matches_protected_path("src/hot_path.py", rules))

    def test_explicit_policy_rejects_new_file_too(self):
        violations = find_violations([("A", "bench/run.py")], ["bench/run.py"])
        self.assertEqual(len(violations), 1)


if __name__ == "__main__":
    unittest.main()
