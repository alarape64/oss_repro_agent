"""Data models for expenses and budgets."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass
class Expense:
    """Represents a single expense entry."""

    id: int
    amount: float
    category: str
    description: str
    expense_date: str  # ISO format YYYY-MM-DD
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "expense_date": self.expense_date,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Expense:
        return cls(
            id=int(data["id"]),
            amount=float(data["amount"]),
            category=str(data["category"]),
            description=str(data["description"]),
            expense_date=str(data["expense_date"]),
            tags=list(data.get("tags", [])),
        )


@dataclass
class Budget:
    """Represents a monthly spending limit for a category."""

    category: str
    monthly_limit: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "monthly_limit": self.monthly_limit,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Budget:
        return cls(
            category=str(data["category"]),
            monthly_limit=float(data["monthly_limit"]),
        )


def parse_date(date_str: str) -> date:
    """Parse an ISO YYYY-MM-DD date string."""
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def create_expense(
    expense_id: int,
    amount: float,
    category: str,
    description: str,
    expense_date: str | None = None,
    tags: list[str] = [],
) -> Expense:
    """Create a new Expense instance.

    If no date is provided, defaults to today's ISO date.
    """
    if expense_date is None:
        expense_date = date.today().isoformat()
    else:
        # Validate date format
        parse_date(expense_date)

    # Default tag when none provided
    if not tags:
        tags.append("untagged")

    return Expense(
        id=expense_id,
        amount=float(amount),
        category=category.strip(),
        description=description.strip(),
        expense_date=expense_date,
        tags=tags,
    )
