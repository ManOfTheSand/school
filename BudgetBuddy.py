"""
BudgetBuddy - A simple command-line budget & expense tracker.
-------------------------------------------------------------
Features:
  - Set monthly budgets by category
  - Add expenses with category, description, amount, and date (YYYY-MM-DD)
  - View current month summary (total spent per category, remaining budget, overall total)
  - Save/load data to/from CSV files
Designed to align with Units 1–3 topics: variables, input/output, conditionals, loops,
functions, lists, dictionaries, and basic file I/O.
"""

from datetime import datetime
import csv

# --------------------------
# Data Structures In-Memory
# --------------------------
budgets = {}           # dict[str, float]  e.g., {"Food": 300.0, "Rent": 1200.0}
expenses = []          # list[dict] e.g., [{"category": "Food", "desc": "Groceries", "amount": 45.60, "date": "2025-08-21"}]

# --------------------------
# Helper Functions
# --------------------------
def valid_date(datestr):
    """Return True if datestr is in YYYY-MM-DD format and is a real date."""
    try:
        datetime.strptime(datestr, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def current_year_month(datestr=None):
    """Return (year, month) as integers, using datestr if provided; otherwise today."""
    if datestr and valid_date(datestr):
        dt = datetime.strptime(datestr, "%Y-%m-%d")
    else:
        dt = datetime.today()
    return dt.year, dt.month

# --------------------------
# Core Features
# --------------------------
def set_budget(category, amount):
    """Set or update the monthly budget amount for a category."""
    if amount < 0:
        raise ValueError("Budget amount cannot be negative.")
    budgets[category] = round(float(amount), 2)
    return budgets[category]

def add_expense(category, desc, amount, date_str=None):
    """Add an expense. If date_str is None, use today's date."""
    if amount <= 0:
        raise ValueError("Expense amount must be greater than 0.")
    if date_str is None:
        date_str = datetime.today().strftime("%Y-%m-%d")
    if not valid_date(date_str):
        raise ValueError("Date must be in YYYY-MM-DD format.")
    expenses.append({
        "category": category,
        "desc": desc,
        "amount": round(float(amount), 2),
        "date": date_str
    })
    return expenses[-1]

def monthly_summary(year=None, month=None):
    """Return a dict with totals per category and overall for the given or current month."""
    if year is None or month is None:
        y, m = current_year_month(None)
    else:
        y, m = year, month

    # Initialize totals per category
    totals = {}
    for e in expenses:
        ey, em = current_year_month(e["date"])
        if ey == y and em == m:
            cat = e["category"]
            totals[cat] = totals.get(cat, 0.0) + e["amount"]

    # Compute remaining against budgets
    remaining = {}
    for cat, b in budgets.items():
        spent = totals.get(cat, 0.0)
        remaining[cat] = round(b - spent, 2)

    # overall total
    overall_spent = round(sum(totals.values()), 2)
    return {
        "year": y, "month": m,
        "totals_by_category": {k: round(v, 2) for k, v in totals.items()},
        "remaining_by_category": remaining,
        "overall_spent": overall_spent
    }

def list_expenses(category=None, year=None, month=None):
    """Return expenses filtered by optional category and month/year."""
    filtered = []
    for e in expenses:
        if category is not None and e["category"] != category:
            continue
        if year is not None or month is not None:
            ey, em = current_year_month(e["date"])
            if (year is not None and ey != year) or (month is not None and em != month):
                continue
        filtered.append(e)
    return filtered

# --------------------------
# Save/Load (CSV)
# --------------------------
def save_to_csv(prefix="budgetbuddy"):
    """Save budgets and expenses to two CSV files: <prefix>_budgets.csv and <prefix>_expenses.csv."""
    bud_file = f"{prefix}_budgets.csv"
    exp_file = f"{prefix}_expenses.csv"

    with open(bud_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "budget"])
        for cat, amt in budgets.items():
            w.writerow([cat, amt])

    with open(exp_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "desc", "amount", "date"])
        for e in expenses:
            w.writerow([e["category"], e["desc"], e["amount"], e["date"]])

    return bud_file, exp_file

def load_from_csv(prefix="budgetbuddy"):
    """Load budgets and expenses from CSV files if they exist."""
    bud_file = f"{prefix}_budgets.csv"
    exp_file = f"{prefix}_expenses.csv"

    # Reset in-memory data
    budgets.clear()
    expenses.clear()

    # Budgets
    try:
        with open(bud_file, "r", newline="") as f:
            r = csv.DictReader(f)
            for row in r:
                cat = row.get("category", "").strip()
                try:
                    amt = float(row.get("budget", 0))
                except ValueError:
                    amt = 0.0
                if cat:
                    budgets[cat] = round(amt, 2)
    except FileNotFoundError:
        # It's okay if the file doesn't exist; we just start fresh.
        pass

    # Expenses
    try:
        with open(exp_file, "r", newline="") as f:
            r = csv.DictReader(f)
            for row in r:
                cat = row.get("category", "").strip()
                desc = row.get("desc", "").strip()
                try:
                    amt = float(row.get("amount", 0))
                except ValueError:
                    continue
                date = row.get("date", "").strip()
                if not date:
                    date = datetime.today().strftime("%Y-%m-%d")
                if cat and amt > 0:
                    expenses.append({
                        "category": cat,
                        "desc": desc,
                        "amount": round(amt, 2),
                        "date": date
                    })
    except FileNotFoundError:
        pass

    return bud_file, exp_file

# --------------------------
# CLI Menu
# --------------------------
def print_menu():
    print("\n=== BudgetBuddy Menu ===")
    print("1) Set/Update a Budget Category")
    print("2) Add an Expense")
    print("3) View This Month's Summary")
    print("4) List Expenses (optional filters)")
    print("5) Save to CSV")
    print("6) Load from CSV")
    print("0) Exit")

def cli():
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()
        if choice == "1":
            cat = input("Category name: ").strip()
            try:
                amt = float(input("Monthly budget amount: ").strip())
                new_amt = set_budget(cat, amt)
                print(f"Budget for '{cat}' set to ${new_amt:.2f}")
            except ValueError as e:
                print("Error:", e)

        elif choice == "2":
            cat = input("Expense category: ").strip()
            desc = input("Description: ").strip()
            try:
                amt = float(input("Amount: ").strip())
            except ValueError:
                print("Amount must be a number.")
                continue
            date_str = input("Date (YYYY-MM-DD) [Enter for today]: ").strip()
            if date_str == "":
                date_str = None
            try:
                e = add_expense(cat, desc, amt, date_str)
                print("Added expense:", e)
            except ValueError as e:
                print("Error:", e)

        elif choice == "3":
            summary = monthly_summary()
            ym = f"{summary['year']}-{summary['month']:02d}"
            print(f"\nSummary for {ym}:")
            print("Totals by Category:")
            for cat, total in summary["totals_by_category"].items():
                print(f"  - {cat}: ${total:.2f}")
            print("Remaining Budget by Category:")
            for cat, rem in summary["remaining_by_category"].items():
                print(f"  - {cat}: ${rem:.2f}")
            print(f"Overall Spent: ${summary['overall_spent']:.2f}")

        elif choice == "4":
            cat = input("Filter by category (or Enter for all): ").strip()
            if cat == "":
                cat = None
            ym_in = input("Filter by month (YYYY-MM) or Enter for current month/all dates: ").strip()
            year = month = None
            if ym_in:
                try:
                    year_str, month_str = ym_in.split("-")
                    year = int(year_str); month = int(month_str)
                except Exception:
                    print("Invalid month format. Use YYYY-MM.")
                    continue
            rows = list_expenses(cat, year, month)
            if not rows:
                print("No expenses found for that filter.")
            else:
                print("\nExpenses:")
                for r in rows:
                    print(f"  [{r['date']}] {r['category']}: ${r['amount']:.2f} - {r['desc']}")

        elif choice == "5":
            bud, exp = save_to_csv()
            print(f"Saved budgets to {bud} and expenses to {exp}.")

        elif choice == "6":
            load_from_csv()
            print("Data loaded (if files were present).")

        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    print("Welcome to BudgetBuddy!")
    cli()
