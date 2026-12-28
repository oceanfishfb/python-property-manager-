import unittest

import property_manager as pm


class ReportTest(unittest.TestCase):
    def test_budget_and_overdue(self):
        con = pm.connect(":memory:")
        pid = pm.add_project(con, "Flip", "1 Main St", 1000)
        task = pm.add_task(con, pid, "Roof", "2026-01-01", 1200)
        self.assertEqual(pm.report(con, "2026-02-01")[0][3:], (1200, -200, 0, 1, 1))
        pm.complete_task(con, task)
        self.assertEqual(pm.report(con, "2026-02-01")[0][5:], (1, 1, 0))
        con.close()


if __name__ == "__main__":
    unittest.main()
