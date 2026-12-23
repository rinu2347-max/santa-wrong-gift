import unittest

import main


class EntryTest(unittest.TestCase):
    def test_fallback_is_valid(self):
        self.assertEqual(main.validate(main.FALLBACK), [])

    def test_fallback_within_limit(self):
        self.assertLessEqual(len(main.FALLBACK), 160)

    def test_loaded_entry_is_one_valid_line(self):
        entry, _source = main.load_entry()
        self.assertEqual(main.validate(entry), [])
        self.assertNotIn("\n", entry)

    def test_validator_rejects_multiline_and_long(self):
        self.assertTrue(main.validate("one\ntwo"))
        self.assertTrue(main.validate("x" * 161))
        self.assertTrue(main.validate("  "))

    def test_main_exits_zero(self):
        self.assertEqual(main.main([]), 0)
        self.assertEqual(main.main(["--check"]), 0)
        self.assertEqual(main.main(["--json"]), 0)


if __name__ == "__main__":
    unittest.main()
