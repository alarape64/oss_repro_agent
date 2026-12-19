"""Command-line interface for Expense Tracker."""

from __future__ import annotations

import argparse
import sys

from expense_tracker.analytics import (
    budget_status,
    calculate_average,
    category_totals,
    filter_by_category,
    filter_by_date_range,
    search_expenses,
    total_spending,
)
from expense_tracker.storage import DEFAULT_DB_PATH, ExpenseStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="Track personal expenses and monthly budgets from the CLI.",
    )
    parser.add_argument(
        "--db",
        default=str(DEFAULT_DB_PATH),
        help=f"Path to JSON database file (default: {DEFAULT_DB_PATH})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_p = subparsers.add_parser("add", help="Add a new expense")
    add_p.add_argument("amount", type=float, help="Expense amount")
    add_p.add_argument("category", help="Expense category (e.g. food, transport)")
    add_p.add_argument("description", help="Short description")
    add_p.add_argument("--date", dest="expense_date", help="Date in YYYY-MM-DD format")
    add_p.add_argument(
        "--tags",
        nargs="*",
        default=None,
        help="Optional space-separated tags",
    )

    # list
    list_p = subparsers.add_parser("list", help="List expenses")
    list_p.add_argument("--category", help="Filter by category")
    list_p.add_argument("--from", dest="start_date", help="Start date (YYYY-MM-DD)")
    list_p.add_argument("--to", dest="end_date", help="End date (YYYY-MM-DD)")

    # delete
    del_p = subparsers.add_parser("delete", help="Delete an expense by ID")
    del_p.add_argument("id", type=int, help="Expense ID to delete")

    # search
    search_p = subparsers.add_parser("search", help="Search expenses by text or tag")
    search_p.add_argument("query", help="Search term")

    # summary
    sum_p = subparsers.add_parser("summary", help="Show spending summary")
    sum_p.add_argument("--category", help="Filter by category")
    sum_p.add_argument("--from", dest="start_date", help="Start date (YYYY-MM-DD)")
    sum_p.add_argument("--to", dest="end_date", help="End date (YYYY-MM-DD)")

    # budget
    bud_p = subparsers.add_parser("budget", help="Manage and view category budgets")
    bud_sub = bud_p.add_subparsers(dest="budget_command", required=True)

    bud_set = bud_sub.add_parser("set", help="Set a monthly budget for a category")
    bud_set.add_argument("category", help="Category name")
    bud_set.add_argument("limit", type=float, help="Monthly limit")

    bud_status = bud_sub.add_parser("status", help="Show budget status")
    bud_status.add_argument("--month", help="Month prefix YYYY-MM")

    # export
    exp_p = subparsers.add_parser("export", help="Export expenses to CSV")
    exp_p.add_argument("output", help="Output CSV file path")

    # import
    imp_p = subparsers.add_parser("import", help="Import expenses from CSV")
    imp_p.add_argument("input", help="Input CSV file path")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = ExpenseStore(args.db)

    if args.command == "add":
        expense = store.add_expense(
            amount=args.amount,
            category=args.category,
            description=args.description,
            expense_date=args.expense_date,
            tags=args.tags,
        )
        print(
            f"Added expense #{expense.id}: ${expense.amount:.2f} "
            f"[{expense.category}] {expense.description} ({expense.expense_date})"
        )
        return 0

    if args.command == "list":
        expenses = store.list_expenses()
        if args.category:
            expenses = filter_by_category(expenses, args.category)
        if args.start_date or args.end_date:
            expenses = filter_by_date_range(expenses, args.start_date, args.end_date)
        if not expenses:
            print("No expenses found.")
            return 0
        for e in expenses:
            tags = f" ({', '.join(e.tags)})" if e.tags else ""
            print(
                f"#{e.id:<4} {e.expense_date}  ${e.amount:>8.2f}  "
                f"[{e.category}] {e.description}{tags}"
            )
        return 0

    if args.command == "delete":
        deleted = store.delete_expense(args.id)
        if deleted:
            print(f"Deleted expense #{args.id}.")
            return 0
        print(f"Expense #{args.id} not found.", file=sys.stderr)
        return 1

    if args.command == "search":
        matches = search_expenses(store.list_expenses(), args.query)
        if not matches:
            print("No matching expenses.")
            return 0
        for e in matches:
            print(f"#{e.id:<4} {e.expense_date}  ${e.amount:>8.2f}  [{e.category}] {e.description}")
        return 0

    if args.command == "summary":
        expenses = store.list_expenses()
        if args.category:
            expenses = filter_by_category(expenses, args.category)
        if args.start_date or args.end_date:
            expenses = filter_by_date_range(expenses, args.start_date, args.end_date)

        total = total_spending(expenses)
        avg = calculate_average(expenses)
        by_cat = category_totals(expenses)

        print(f"Count:   {len(expenses)}")
        print(f"Total:   ${total:.2f}")
        print(f"Average: ${avg:.2f}")
        print("By Category:")
        for cat, amt in by_cat.items():
            print(f"  {cat:<15} ${amt:>8.2f}")
        return 0

    if args.command == "budget":
        if args.budget_command == "set":
            budget = store.set_budget(args.category, args.limit)
            print(f"Set budget for '{budget.category}' to ${budget.monthly_limit:.2f}/month.")
            return 0
        if args.budget_command == "status":
            report = budget_status(
                store.list_expenses(), store.list_budgets(), month=args.month
            )
            if not report:
                print("No budgets configured.")
                return 0
            for item in report:
                flag = " [OVER BUDGET]" if item["over_budget"] else ""
                print(
                    f"{item['category']:<15} ${item['spent']:>8.2f} / ${item['limit']:<8.2f} "
                    f"({item['percent_used']}%){flag}"
                )
            return 0

    if args.command == "export":
        count = store.export_csv(args.output)
        print(f"Exported {count} expenses to {args.output}.")
        return 0

    if args.command == "import":
        count = store.import_csv(args.input)
        print(f"Imported {count} expenses from {args.input}.")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
