import unittest
from update_contribution_status import normalize, build

ITEM = {"key": "spark", "repo": "apache/spark", "pr": 61793}

def payload(**changes):
    data = {"html_url": "https://github.com/apache/spark/pull/61793", "number": 61793,
            "user": {"login": "Hyeopgeon-Lee"}, "state": "open", "merged": False,
            "created_at": "2026-12-24T05:17:11Z", "merged_at": None}
    data.update(changes)
    return data

class ContributionStatusTests(unittest.TestCase):
    def test_open(self):
        self.assertEqual(normalize(ITEM, payload())["state"], "open")
    def test_closed_without_merge(self):
        self.assertEqual(normalize(ITEM, payload(state="closed"))["state"], "closed")
    def test_merged(self):
        self.assertEqual(normalize(ITEM, payload(state="closed", merged=True, merged_at="2026-12-25T00:00:00Z"))["state"], "merged")
    def test_wrong_author(self):
        with self.assertRaises(ValueError):
            normalize(ITEM, payload(user={"login":"other"}))
    def test_wrong_pr(self):
        with self.assertRaises(ValueError):
            normalize(ITEM, payload(number=1))
    def test_invalid_state(self):
        with self.assertRaises(ValueError):
            normalize(ITEM, payload(merged=True))
    def test_counts(self):
        data = build([ITEM], lambda item: normalize(item, payload()))
        self.assertEqual(data["counts"], {"open": 1, "merged": 0, "closed": 0})
        self.assertTrue(data["checked_at"].endswith("+09:00"))
    def test_failure_propagates(self):
        def fail(item): raise RuntimeError("offline")
        with self.assertRaises(RuntimeError):
            build([ITEM], fail)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            build([ITEM, ITEM], lambda item: normalize(item, payload()))

if __name__ == "__main__":
    unittest.main()
