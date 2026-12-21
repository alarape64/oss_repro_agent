"""Basic smoke tests for Expense Tracker."""

import tempfile
import unittest
from pathlib import Path

from expense_tracker.analytics import (
    budget_status,
    calculate_average,
    category_totals,
    search_expenses,
    total_spending,
)
from expense_tracker.storage import ExpenseStore


class TestExpenseTrackerBasic(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_expenses.json"
        self.store = ExpenseStore(self.db_path)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_add_and_list_expenses(self) -> None:
        e1 = self.store.add_expense(15.0, "food", "Coffee and bagel", "2026-03-01", tags=["morning"])
        e2 = self.store.add_expense(30.0, "transport", "Taxi to airport", "2026-03-02", tags=["travel"])

        expenses = self.store.list_expenses()
        self.assertEqual(len(expenses), 2)
        self.assertEqual(expenses[0].id, e1.id)
        self.assertEqual(expenses[1].amount, 30.0)

    def test_empty_average(self) -> None:
        self.assertEqual(calculate_average([]), 0.0)

    def test_summary_calculations(self) -> None:
        self.store.add_expense(10.0, "food", "Snack", "2026-03-01", tags=["food"])
        self.store.add_expense(20.0, "food", "Dinner", "2026-03-02", tags=["food"])
        self.store.add_expense(30.0, "utilities", "Internet", "2026-03-03", tags=["bills"])

        expenses = self.store.list_expenses()
        self.assertEqual(total_spending(expenses), 60.0)
        self.assertEqual(calculate_average(expenses), 20.0)
        self.assertEqual(category_totals(expenses), {"food": 30.0, "utilities": 30.0})

    def test_search_expenses(self) -> None:
        self.store.add_expense(12.0, "food", "Burrito bowl", "2026-03-01", tags=["lunch"])
        self.store.add_expense(8.0, "food", "Espresso", "2026-03-01", tags=["coffee"])

        matches = search_expenses(self.store.list_expenses(), "burrito")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].description, "Burrito bowl")

    def test_budget_status(self) -> None:
        self.store.add_expense(100.0, "food", "Groceries", "2026-03-05", tags=["home"])
        self.store.set_budget("food", 200.0)

        report = budget_status(self.store.list_expenses(), self.store.list_budgets(), month="2026-03")
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["percent_used"], 50.0)
        self.assertFalse(report[0]["over_budget"])


if __name__ == "__main__":
    unittest.main()
