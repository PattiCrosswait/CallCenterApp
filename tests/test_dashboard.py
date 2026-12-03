import unittest

from dashboard.analytics import aggregate, coaching_priority, coachable_reasons, metric_is_sufficient
from dashboard.data import AGENTS, CALL_REASONS, RECORDS, TEAMS, WEEKS
from dashboard.reports import REPORTS


class DashboardFixtureTests(unittest.TestCase):
    def test_fixture_has_expected_scope_and_contract_totals(self):
        totals = aggregate(RECORDS)

        self.assertEqual(len(AGENTS), 20)
        self.assertEqual(len(TEAMS), 3)
        self.assertEqual(len(WEEKS), 8)
        self.assertEqual(len(CALL_REASONS), 6)
        self.assertEqual(len(RECORDS), 6572)
        self.assertEqual(totals["calls"], 13792)
        self.assertEqual(totals["resolved"], 11391)
        self.assertEqual(totals["responses"], 2004)
        self.assertEqual(totals["reviews"], 960)

    def test_report_library_keeps_one_report_per_category(self):
        categories = [report["category"] for report in REPORTS]

        self.assertEqual(len(REPORTS), 7)
        self.assertEqual(len(set(categories)), 7)

    def test_sparse_sample_is_not_treated_as_a_valid_rate(self):
        stats = aggregate([])

        self.assertFalse(metric_is_sufficient("resolution", stats))
        self.assertFalse(metric_is_sufficient("satisfaction", stats))
        self.assertFalse(metric_is_sufficient("quality", stats))

    def test_coaching_priority_marks_severe_performance_urgent(self):
        agent = next(agent for agent in AGENTS if agent["name"] == "Reese Okafor")
        rows = [row for row in RECORDS if row["agent"] == agent["name"]]
        stats = {**agent, **aggregate(rows)}
        reasons = coachable_reasons(stats)

        self.assertTrue(reasons)
        self.assertEqual(coaching_priority(reasons), "urgent")


if __name__ == "__main__":
    unittest.main()
