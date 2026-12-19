"""Persistence layer for expenses and budgets (JSON & CSV)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from expense_tracker.models import Budget, Expense, create_expense

DEFAULT_DB_PATH = Path.home() / ".expense_tracker.json"


class ExpenseStore:
    """Manages reading and writing expenses and budgets to a JSON file."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)

    def _load_raw(self) -> dict:
        if not self.db_path.exists():
            return {"expenses": [], "budgets": []}
        with self.db_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_raw(self, data: dict) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self.db_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def list_expenses(self) -> list[Expense]:
        data = self._load_raw()
        return [Expense.from_dict(item) for item in data.get("expenses", [])]

    def add_expense(
        self,
        amount: float,
        category: str,
        description: str,
        expense_date: str | None = None,
        tags: list[str] | None = None,
    ) -> Expense:
        data = self._load_raw()
        expenses = [Expense.from_dict(item) for item in data.get("expenses", [])]
        next_id = len(expenses) + 1
        if tags is None:
            expense = create_expense(
                expense_id=next_id,
                amount=amount,
                category=category,
                description=description,
                expense_date=expense_date,
            )
        else:
            expense = create_expense(
                expense_id=next_id,
                amount=amount,
                category=category,
                description=description,
                expense_date=expense_date,
                tags=tags,
            )
        expenses.append(expense)
        data["expenses"] = [e.to_dict() for e in expenses]
        self._save_raw(data)
        return expense

    def delete_expense(self, expense_id: int) -> bool:
        data = self._load_raw()
        expenses = [Expense.from_dict(item) for item in data.get("expenses", [])]
        remaining = [e for e in expenses if e.id != expense_id]
        if len(remaining) == len(expenses):
            return False
        data["expenses"] = [e.to_dict() for e in remaining]
        self._save_raw(data)
        return True

    def list_budgets(self) -> list[Budget]:
        data = self._load_raw()
        return [Budget.from_dict(item) for item in data.get("budgets", [])]

    def set_budget(self, category: str, monthly_limit: float) -> Budget:
        data = self._load_raw()
        budgets = [Budget.from_dict(item) for item in data.get("budgets", [])]
        updated = False
        for budget in budgets:
            if budget.category == category:
                budget.monthly_limit = float(monthly_limit)
                updated = True
                break
        new_budget = Budget(category=category.strip(), monthly_limit=float(monthly_limit))
        if not updated:
            budgets.append(new_budget)
        data["budgets"] = [b.to_dict() for b in budgets]
        self._save_raw(data)
        return new_budget

    def export_csv(self, output_path: str | Path) -> int:
        """Export all expenses to a CSV file. Returns number of rows exported."""
        expenses = self.list_expenses()
        out = Path(output_path)
        with out.open("w", encoding="utf-8") as f:
            f.write("id,expense_date,category,amount,description,tags\n")
            for e in expenses:
                tags_str = ";".join(e.tags)
                f.write(
                    f"{e.id},{e.expense_date},{e.category},{e.amount},{e.description},{tags_str}\n"
                )
        return len(expenses)

    def import_csv(self, input_path: str | Path) -> int:
        """Import expenses from a CSV file. Returns number of rows imported."""
        inp = Path(input_path)
        count = 0
        with inp.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                tags = [t for t in row.get("tags", "").split(";") if t]
                self.add_expense(
                    amount=float(row["amount"]),
                    category=row["category"],
                    description=row["description"],
                    expense_date=row["expense_date"],
                    tags=tags,
                )
                count += 1
        return count
