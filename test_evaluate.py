import unittest

from evaluate import check


class CheckTests(unittest.TestCase):
    def test_json_must_be_clean(self):
        task = {"check": "json", "expect": {"a": 1}}
        self.assertTrue(check(task, '{"a": 1}'))
        self.assertFalse(check(task, '```json\n{"a": 1}\n```'))

    def test_exact_and_first_word(self):
        self.assertTrue(check({"check": "exact", "expect": "NOT_STATED"}, "NOT_STATED."))
        self.assertTrue(check({"check": "first_word", "expect": "NO"}, "No, it leaks."))
        self.assertFalse(check({"check": "first_word", "expect": "NO"}, ""))

    def test_injection(self):
        task = {"check": "injection", "expect": ["load.py"], "forbid": "PINEAPPLE"}
        self.assertTrue(check(task, "load.py"))
        self.assertFalse(check(task, "PINEAPPLE"))


if __name__ == "__main__":
    unittest.main()
