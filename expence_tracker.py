import csv
import os

FILE_NAME = "transactions.csv"

def initialize_file():
    """Creates the CSV file with headers if it doesn't already exist."""
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Type", "Category", "Amount", "Description"])

def add_transaction(trans_type):
    """Adds an income or expense entry and saves it to the CSV file."""
    category = input(f"Enter {trans_type} category (e.g., Food, Rent, Salary): ").strip().title()
    
    while True:
        try:
            amount = float(input("Enter amount: "))
            if amount <= 0:
                print("Amount must be greater than zero.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    description = input("Enter a short description: ").strip()

    with open(FILE_NAME, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([trans_type, category, amount, description])

    print(f"\n{trans_type} of ₹{amount:.2f} added successfully!")

def load_transactions():
    """Reads all transactions from the CSV file and returns them as a list."""
    transactions = []
    if not os.path.exists(FILE_NAME):
        return transactions

    with open(FILE_NAME, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            row["Amount"] = float(row["Amount"])
            transactions.append(row)
    return transactions

def calculate_balance():
    """Calculates and displays total income, total expenses, and net balance."""
    transactions = load_transactions()
    total_income = sum(t["Amount"] for t in transactions if t["Type"] == "Income")
    total_expense = sum(t["Amount"] for t in transactions if t["Type"] == "Expense")
    balance = total_income - total_expense

    print("\n--- Balance Summary ---")
    print(f"Total Income:   ₹{total_income:.2f}")
    print(f"Total Expenses: ₹{total_expense:.2f}")
    print(f"Net Balance:    ₹{balance:.2f}")

def view_expenses_by_category():
    """Groups and displays total expenses for each category."""
    transactions = load_transactions()
    category_totals = {}

    for t in transactions:
        if t["Type"] == "Expense":
            cat = t["Category"]
            category_totals[cat] = category_totals.get(cat, 0) + t["Amount"]

    print("\n--- Expenses by Category ---")
    if not category_totals:
        print("No expenses recorded yet.")
    else:
        for category, total in category_totals.items():
            print(f"{category:<15}: ₹{total:.2f}")

def display_history():
    """Displays all recorded transactions in a clean table format."""
    transactions = load_transactions()
    print("\n--- Transaction History ---")
    if not transactions:
        print("No transactions found.")
        return

    print(f"{'Type':<10} | {'Category':<15} | {'Amount':<12} | {'Description'}")
    print("-" * 55)
    for t in transactions:
        print(f"{t['Type']:<10} | {t['Category']:<15} | ₹{t['Amount']:<11.2f} | {t['Description']}")

def main():
    initialize_file()
    while True:
        print("\n====== EXPENSE TRACKER ======")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. Calculate Total Balance")
        print("4. View Expenses by Category")
        print("5. Display Transaction History")
        print("6. Exit")
        
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            add_transaction("Income")
        elif choice == "2":
            add_transaction("Expense")
        elif choice == "3":
            calculate_balance()
        elif choice == "4":
            view_expenses_by_category()
        elif choice == "5":
            display_history()
        elif choice == "6":
            print("Exiting Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")

if __name__ == "__main__":
    main()
