#!/usr/bin/env python3
"""
CLI Task / To-Do Manager python app 
"""
import json
import os
from datetime import datetime, date


TASKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

PRIORITIES = {"1": "Low", "2": "Medium", "3": "High"}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
STATUS_PENDING = "Pending"
STATUS_DONE = "Done"
DATE_FORMAT = "%Y-%m-%d" 



# Storage

def load_tasks():
    """Load tasks from tasks.json. Returns an empty list if the file is missing or broken."""
    if not os.path.exists(TASKS_FILE):
        return []
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("tasks.json must contain a list")
        return data
    except (json.JSONDecodeError, ValueError, OSError) as e:
        print(f" Could not read {os.path.basename(TASKS_FILE)} ({e}). Starting with an empty list.")
        return []


def save_tasks(tasks):
    """Save tasks to tasks.json (written to a temp file first so a crash can't corrupt it)."""
    tmp_file = TASKS_FILE + ".tmp"
    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)
        os.replace(tmp_file, TASKS_FILE)
    except OSError as e:
        print(f"!! Error saving tasks: {e} !!")


# Due Date helpers
def parse_date(text):
    """Turn 'YYYY-MM-DD' text into a date object. Raises ValueError if invalid."""
    return datetime.strptime(text, DATE_FORMAT).date()


def is_overdue(task):
    """True if the task is still pending and its due date is before today."""
    due = task.get("due")  # .get() because tasks saved by older versions have no "due" key
    if not due or task["status"] == STATUS_DONE:
        return False
    try:
        return parse_date(due) < date.today()
    except ValueError:
        return False


def due_label(task):
    """Text for the Due column: the date, plus OVERDUE / TODAY markers."""
    due = task.get("due")
    if not due:
        return "-"
    if is_overdue(task):
        return f"{due} !! OVERDUE !! "
    if task["status"] != STATUS_DONE and due == date.today().strftime(DATE_FORMAT):
        return f"{due} (today)"
    return due


def show_overdue_alert(tasks):
    """Print a warning listing any overdue tasks."""
    overdue = [t for t in tasks if is_overdue(t)]
    if overdue:
        print(f"\n You have {len(overdue)} overdue task(s):")
        for t in overdue:
            print(f"   - {t['title']} (due {t['due']})")

# Input helpers

def get_task_index(tasks, action):
    """it Ask the user for a task number and return its 0-based index, or None if invalid."""
    if not tasks:
        print(" No tasks yet.")
        return None
    view_tasks(tasks)
    try:
        number = int(input(f"\nEnter the task number to {action}: ").strip())
        if not 1 <= number <= len(tasks):
            raise IndexError
        return number - 1
    except ValueError:
        print(" Please enter a valid number.")
    except IndexError:
        print(f" Task number must be between 1 and {len(tasks)}.")
    return None


def get_priority(current=None):
    """Ask for a priority until a valid choice is entered.
    When editing (current is given), pressing Enter keeps the current priority."""
    keep_hint = f" [Enter = keep {current}]" if current else ""
    while True:
        choice = input(f"Priority — 1) Low  2) Medium  3) High{keep_hint}: ").strip().lower()
        if current and choice == "":
            return current
        # Accept the number or the word itself (e.g. "high")
        for key, name in PRIORITIES.items():
            if choice in (key, name.lower()):
                return name
        print(" Invalid priority. Enter 1, 2 or 3.")

def get_due_date(current=None):
    """Ask for an optional due date (YYYY-MM-DD) until the input is valid.
    Adding: Enter = no due date.
    Editing: Enter = keep current date, '-' = remove it."""
    if current:
        prompt = f"Due date (YYYY-MM-DD) [Enter = keep {current}, - = remove]: "
    else:
        prompt = "Due date (YYYY-MM-DD) [Enter = none]: "
    while True:
        text = input(prompt).strip()
        if text == "":
            return current  # None when adding, the old date when editing
        if text == "-":
            return None
        try:
            due = parse_date(text)
            if due < date.today():
                print("  Note: that date is in the past, so the task will show as overdue.")
            return due.strftime(DATE_FORMAT)
        except ValueError:
            print(" Invalid date. Use the format YYYY-MM-DD")


# Features
def add_task(tasks):
    """Add a new task with a title and priority."""
    title = input("Task title: ").strip()
    if not title:
        print(" Title cannot be empty.")
        return
    priority = get_priority()
    due = get_due_date()
    tasks.append({
        "title": title,
        "priority": priority,
        "status": STATUS_PENDING,
        "due" : due,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    save_tasks(tasks)
    due_text = f', due {due}' if due else ""
    print(f"Done Added: '{title}' [{priority}{due_text}]")


def print_table(rows):
    """Print (number, task) pairs as a table."""
    width = max(len("Title"), max(len(t["title"]) for _, t in rows))
    width = min(width, 50)
    header = f"{'#':<4}{'Title':<{width + 2}}{'Priority':<10}{'Status':<11}Due"
    print("\n" + header)
    print("-" * (len(header) + 20))
    for number, task in rows:
        title = task["title"] if len(task["title"]) <= width else task["title"][: width - 3] + "..."
        icon = "✅" if task["status"] == STATUS_DONE else "⭕"
        status = f"{icon} {task['status']}"
        print(f"{number:<4}{title:<{width + 2}}{task['priority']:<10}{status:<10}{due_label(task)}")


def view_tasks(tasks):
    """Print all tasks with a summary line."""
    if not tasks:
        print(" No tasks yet. Add one!")
        return
    print_table(list(enumerate(tasks, start=1)))
    done = sum(1 for t in tasks if t["status"] == STATUS_DONE)
    overdue = sum(1 for t in tasks if is_overdue(t))
    print(f"\n{len(tasks)} task(s): {done} done, {len(tasks) - done} pending, {overdue} overdue")


def complete_task(tasks):
    """it Mark a task as Done."""
    index = get_task_index(tasks, "mark as completed")
    if index is None:
        return
    task = tasks[index]
    if task["status"] == STATUS_DONE:
        print(f"ℹ️  '{task['title']}' is already done.")
        return
    task["status"] = STATUS_DONE
    save_tasks(tasks)
    print(f" Completed: '{task['title']}'")

def edit_task(tasks):
    """Edit a task's title, priority and due date. Press Enter to keep any value."""
    index = get_task_index(tasks, "edit")
    if index is None:
        return
    task = tasks[index]
    print(f"\nEditing '{task['title']}' — press Enter to keep the current value.")

    new_title = input(f"Title [{task['title']}]: ").strip()
    if new_title:
        task["title"] = new_title
    task["priority"] = get_priority(current=task["priority"])
    task["due"] = get_due_date(current=task.get("due"))

    if task["status"] == STATUS_DONE:
        reopen = input("This task is Done. Mark it as Pending again? (y/n): ").strip().lower()
        if reopen == "y":
            task["status"] = STATUS_PENDING

    save_tasks(tasks)
    print(f"  Updated: '{task['title']}' [{task['priority']}, due {task['due'] or '-'}, {task['status']}]")


def delete_task(tasks):
    """Delete a task after confirmation."""
    index = get_task_index(tasks, "delete")
    if index is None:
        return
    title = tasks[index]["title"]
    confirm = input(f"Delete '{title}'? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return
    tasks.pop(index)
    save_tasks(tasks)
    print(f"  Deleted: '{title}'")


def sort_tasks(tasks):
    """Sort tasks: pending first, then High → Low priority, then earliest due date."""
    tasks.sort(key=lambda t: (
        t["status"] == STATUS_DONE,
        PRIORITY_ORDER.get(t["priority"], 3),
        t.get("due") or "9999-12-31",  # tasks with no due date go last
    ))
    save_tasks(tasks)
    print(" Sorted: pending first, then High → Low priority, then earliest due date.")
    view_tasks(tasks)


def search_tasks(tasks):
    """Show tasks whose title contains a keyword (not case-sensitive)."""
    if not tasks:
        print(" No tasks yet.")
        return
    keyword = input("Search for: ").strip().lower()
    if not keyword:
        print(" Please type something to search for.")
        return
    # Keep each task's original number, so it can be used to edit or delete it
    matches = [(i, t) for i, t in enumerate(tasks, start=1) if keyword in t["title"].lower()]
    if not matches:
        print(f" No tasks found containing '{keyword}'.")
        return
    print_table(matches)
    print(f"\n{len(matches)} match(es) found.")


def clear_completed(tasks):
    """Delete all Done tasks after confirmation."""
    done = [t for t in tasks if t["status"] == STATUS_DONE]
    if not done:
        print(" No completed tasks to clear.")
        return
    print(f"\nThese {len(done)} completed task(s) will be deleted:")
    for t in done:
        print(f"   - {t['title']}")
    if input("Delete them all? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return
    # tasks[:] changes the same list that main() is using
    tasks[:] = [t for t in tasks if t["status"] != STATUS_DONE]
    save_tasks(tasks)
    print(f" Cleared {len(done)} completed task(s).")


# Main loop APP
MENU = """
==========  TO-DO MANAGER ==========
 1. Add task
 2. View tasks
 3. Mark task as completed
 4. Edit task
 5. Delete task
 6. Sort tasks (by status & priority)
 7. Search tasks
 8. Clear completed tasks
 9. Exit
======================================"""


def main():
    tasks = load_tasks()
    print(f"Loaded {len(tasks)} task(s) from {os.path.basename(TASKS_FILE)}.")
    show_overdue_alert(tasks)
    actions = {
        "1": add_task,
        "2": view_tasks,
        "3": complete_task,
        "4": edit_task,
        "5": delete_task,
        "6": sort_tasks,
        "7": search_tasks,
        "8": clear_completed,
    }
    while True:
        print(MENU)
        try:
            choice = input("Choose an option (1-9): ").strip()
        except (KeyboardInterrupt, EOFError):
            choice = "9"
            print()
        if choice == "9":
            save_tasks(tasks)
            print(" Tasks saved. Remember to complete all the tasks ")
            break
        action = actions.get(choice)
        if action is None:
            print(" Invalid choice. Please enter a number from 1 to 9.")
            continue
        try:
            action(tasks)
        except (KeyboardInterrupt, EOFError):
            print("\n ↩ Cancelled. Back to menu.")


if __name__ == "__main__":
    main()