"""Analytics, filtering, and reporting for expenses and budgets."""

from __future__ import annotations

from collections import defaultdict

from expense_tracker.models import Budget, Expense, parse_date


def total_spending(expenses: list[Expense]) -> float:
    """Return total spending across all given expenses."""
    return round(sum(e.amount for e in expenses), 2)


def calculate_average(expenses: list[Expense]) -> float:
    """Return the average expense amount, or zero for an empty list."""
    if not expenses:
        return 0.0
    return round(sum(e.amount for e in expenses) / len(expenses), 2)


def category_totals(expenses: list[Expense]) -> dict[str, float]:
    """Return total spending grouped by category."""
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.category] += expense.amount
    return {cat: round(val, 2) for cat, val in sorted(totals.items())}


def filter_by_date_range(
    expenses: list[Expense],
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[Expense]:
    """Filter expenses between start_date and end_date (inclusive)."""
    start = parse_date(start_date) if start_date else None
    end = parse_date(end_date) if end_date else None

    result: list[Expense] = []
    for expense in expenses:
        exp_date = parse_date(expense.expense_date)
        if start is not None and exp_date < start:
            continue
        if end is not None and exp_date >= end:
            continue
        result.append(expense)
    return result


def filter_by_category(expenses: list[Expense], category: str) -> list[Expense]:
    """Filter expenses matching a category."""
    return [e for e in expenses if e.category == category]


def search_expenses(expenses: list[Expense], query: str) -> list[Expense]:
    """Search expenses by description or tags."""
    q = query.lower()
    return [
        e
        for e in expenses
        if q in e.description.lower() or any(q in t.lower() for t in e.tags)
    ]


def budget_status(
    expenses: list[Expense], budgets: list[Budget], month: str | None = None
) -> list[dict]:
    """Compute spending vs budget limits.

    Args:
        expenses: List of Expense objects.
        budgets: List of Budget objects.
        month: Optional YYYY-MM prefix to scope expenses to a specific month.
    """
    scoped = expenses
    if month:
        scoped = [e for e in expenses if e.expense_date.startswith(month)]

    totals = category_totals(scoped)
    report: list[dict] = []
    for budget in budgets:
        spent = totals.get(budget.category, 0.0)
        remaining = round(budget.monthly_limit - spent, 2)
        percent_used = round((spent / budget.monthly_limit) * 100, 1)
        report.append(
            {
                "category": budget.category,
                "limit": budget.monthly_limit,
                "spent": spent,
                "remaining": remaining,
                "percent_used": percent_used,
                "over_budget": spent > budget.monthly_limit,
            }
        )
    return report
