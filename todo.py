#!/usr/bin/env python3
"""
CLI Task / To-Do Manager
------------------------
A simple command-line to-do manager.

Features:
    1. Add a task (title + priority: Low / Medium / High)
    2. View all tasks with index number and status (Pending / Done)
    3. Mark a task as completed
    4. Delete a task
    5. Auto-save and auto-load tasks from a local tasks.json file
"""

import json
import os
from datetime import datetime


TASKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

PRIORITIES = {"1": "Low", "2": "Medium", "3": "High"}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
STATUS_PENDING = "Pending"
STATUS_DONE = "Done"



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


def get_priority():
    """Ask for a priority until a valid choice is entered."""
    while True:
        choice = input("Priority — 1) Low  2) Medium  3) High: ").strip().lower()
        # Accept the number or the word itself (e.g. "high")
        for key, name in PRIORITIES.items():
            if choice in (key, name.lower()):
                return name
        print(" Invalid priority. Enter 1, 2 or 3.")


# Features
def add_task(tasks):
    """Add a new task with a title and priority."""
    title = input("Task title: ").strip()
    if not title:
        print(" Title cannot be empty.")
        return
    priority = get_priority()
    tasks.append({
        "title": title,
        "priority": priority,
        "status": STATUS_PENDING,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    save_tasks(tasks)
    print(f"Done Added: '{title}' [{priority}]")


def view_tasks(tasks):
    """Print all tasks in a table with index, title, priority and status."""
    if not tasks:
        print(" No tasks yet. Add one!")
        return
    width = max(len("Title"), max(len(t["title"]) for t in tasks))
    width = min(width, 50)
    header = f"{'#':<4}{'Title':<{width + 2}}{'Priority':<10}{'Status':<10}"
    print("\n" + header)
    print("-" * len(header))
    for i, task in enumerate(tasks, start=1):
        title = task["title"] if len(task["title"]) <= width else task["title"][: width - 3] + "..."
        icon = "✔" if task["status"] == STATUS_DONE else "•"
        print(f"{i:<4}{title:<{width + 2}}{task['priority']:<10}{icon} {task['status']}")
    done = sum(1 for t in tasks if t["status"] == STATUS_DONE)
    print(f"\n{len(tasks)} task(s): {done} done, {len(tasks) - done} pending")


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
    """ also it sort tasks — pending first, then by priority (High → Low)."""
    tasks.sort(key=lambda t: (t["status"] == STATUS_DONE, PRIORITY_ORDER.get(t["priority"], 3)))
    save_tasks(tasks)
    print(" Sorted: pending first, then High → Low priority.")
    view_tasks(tasks)


# Main loop APP
MENU = """
==========  TO-DO MANAGER ==========
 1. Add task
 2. View tasks
 3. Mark task as completed
 4. Delete task
 5. Sort tasks (by status & priority)
 6. Exit
======================================"""


def main():
    tasks = load_tasks()
    print(f"Loaded {len(tasks)} task(s) from {os.path.basename(TASKS_FILE)}.")
    actions = {
        "1": add_task,
        "2": view_tasks,
        "3": complete_task,
        "4": delete_task,
        "5": sort_tasks,
    }
    while True:
        print(MENU)
        try:
            choice = input("Choose an option (1-6): ").strip()
        except (KeyboardInterrupt, EOFError):
            choice = "6"
            print()
        if choice == "6":
            save_tasks(tasks)
            print(" Tasks saved. Remember to complete all the tasks ")
            break
        action = actions.get(choice)
        if action is None:
            print(" Invalid choice. Please enter a number from 1 to 6.")
            continue
        try:
            action(tasks)
        except (KeyboardInterrupt, EOFError):
            print("\n ↩ Cancelled. Back to menu.")


if __name__ == "__main__":
    main()
    