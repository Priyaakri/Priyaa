import json
import os
from datetime import datetime

TASKS_FILE = "tasks.json"

def load_tasks():
    """Loads saved tasks from the JSON file."""
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []

def save_tasks(tasks):
    """Saves all tasks permanently to the JSON file."""
    with open(TASKS_FILE, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4)

def get_valid_priority():
    """Prompts the user until a valid priority (High, Medium, Low) is chosen."""
    valid_priorities = {"1": "High", "2": "Medium", "3": "Low", "high": "High", "medium": "Medium", "low": "Low"}
    while True:
        choice = input("Set Priority (1: High, 2: Medium, 3: Low): ").strip().lower()
        if choice in valid_priorities:
            return valid_priorities[choice]
        print("Invalid priority. Please enter 1, 2, 3, or High/Medium/Low.")

def get_valid_due_date():
    """Prompts the user until a valid date in YYYY-MM-DD format is entered."""
    while True:
        date_str = input("Enter Due Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-11-25).")

def add_task(tasks):
    """Adds a new task with priority, due date, and Pending status."""
    title = input("Enter Task Description: ").strip()
    if not title:
        print("Task description cannot be empty.")
        return

    priority = get_valid_priority()
    due_date = get_valid_due_date()

    # Assign a unique incremental ID
    task_id = max((task["id"] for task in tasks), default=0) + 1

    new_task = {
        "id": task_id,
        "title": title,
        "priority": priority,
        "due_date": due_date,
        "status": "Pending"
    }
    tasks.append(new_task)
    save_tasks(tasks)
    print(f"\nTask '{title}' (ID: {task_id}) added successfully!")

def mark_task_completed(tasks):
    """Marks a pending task as Completed."""
    view_tasks(tasks, filter_status="Pending")
    pending = [t for t in tasks if t["status"] == "Pending"]
    if not pending:
        return

    try:
        task_id = int(input("\nEnter Task ID to mark as completed: ").strip())
    except ValueError:
        print("Invalid ID. Please enter a number.")
        return

    for task in tasks:
        if task["id"] == task_id:
            if task["status"] == "Completed":
                print("This task is already marked as completed.")
            else:
                task["status"] = "Completed"
                save_tasks(tasks)
                print(f"\nTask ID {task_id} ('{task['title']}') marked as Completed!")
            return

    print(f"No task found with ID: {task_id}")

def delete_task(tasks):
    """Deletes a task by its ID."""
    view_tasks(tasks, filter_status="All")
    if not tasks:
        return

    try:
        task_id = int(input("\nEnter Task ID to delete: ").strip())
    except ValueError:
        print("Invalid ID. Please enter a number.")
        return

    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            removed = tasks.pop(i)
            save_tasks(tasks)
            print(f"\nDeleted task '{removed['title']}' (ID: {task_id}).")
            return

    print(f"No task found with ID: {task_id}")

def view_tasks(tasks, filter_status="All"):
    """Displays tasks filtered by All, Pending, or Completed, sorted by priority & due date."""
    if filter_status == "All":
        filtered = tasks
        heading = "ALL TASKS"
    else:
        filtered = [t for t in tasks if t["status"] == filter_status]
        heading = f"{filter_status.upper()} TASKS"

    print(f"\n==================== {heading} ====================")
    if not filtered:
        print(f"No {filter_status.lower()} tasks found.")
        return

    # Sort by Priority (High -> Medium -> Low) then by Due Date
    priority_order = {"High": 1, "Medium": 2, "Low": 3}
    sorted_tasks = sorted(filtered, key=lambda x: (priority_order.get(x["priority"], 4), x["due_date"]))

    today_str = datetime.now().strftime("%Y-%m-%d")

    print(f"{'ID':<4} | {'Priority':<8} | {'Due Date':<12} | {'Status':<10} | {'Task Description'}")
    print("-" * 72)
    for t in sorted_tasks:
        reminder_tag = ""
        if t["status"] == "Pending":
            if t["due_date"] < today_str:
                reminder_tag = " [OVERDUE!]"
            elif t["due_date"] == today_str:
                reminder_tag = " [DUE TODAY!]"

        print(f"{t['id']:<4} | {t['priority']:<8} | {t['due_date']:<12} | {t['status']:<10} | {t['title']}{reminder_tag}")

def main():
    tasks = load_tasks()
    while True:
        print("\n====== DAILY TASK & REMINDER MANAGER ======")
        print("1. Add Task")
        print("2. View Pending Tasks")
        print("3. View Completed Tasks")
        print("4. View All Tasks")
        print("5. Mark Task as Completed")
        print("6. Delete Task")
        print("7. Exit")

        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            view_tasks(tasks, filter_status="Pending")
        elif choice == "3":
            view_tasks(tasks, filter_status="Completed")
        elif choice == "4":
            view_tasks(tasks, filter_status="All")
        elif choice == "5":
            mark_task_completed(tasks)
        elif choice == "6":
            delete_task(tasks)
        elif choice == "7":
            print("Exiting Daily Task & Reminder Manager. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 7.")

if __name__ == "__main__":
    main()
