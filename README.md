# Expense Tracker

A lightweight Python CLI and library for tracking personal expenses, categorizing spending, setting monthly budgets, and exporting/importing CSV data.

## Requirements

- Python 3.10+
- No external runtime dependencies (uses only the Python standard library)

## Installation

```bash
pip install -e .
```

Or run directly without installing:

```bash
python3 -m expense_tracker --help
```

## Usage

```bash
# Add expenses
python3 -m expense_tracker --db expenses.json add 12.50 food "Lunch sandwich" --date 2026-03-01 --tags work
python3 -m expense_tracker --db expenses.json add 45.00 transport "Monthly metro pass" --date 2026-03-05

# List expenses
python3 -m expense_tracker --db expenses.json list
python3 -m expense_tracker --db expenses.json list --from 2026-03-01 --to 2026-03-31

# View summary
python3 -m expense_tracker --db expenses.json summary

# Manage budgets
python3 -m expense_tracker --db expenses.json budget set food 300
python3 -m expense_tracker --db expenses.json budget status --month 2026-03

# Export & import CSV
python3 -m expense_tracker --db expenses.json export backup.csv
python3 -m expense_tracker --db expenses.json import backup.csv
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```
