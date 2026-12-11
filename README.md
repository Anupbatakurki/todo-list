# 📝 CLI Task / To-Do Manager

A simple command-line to-do manager written in Python. Tasks are saved automatically to a local `tasks.json` file, so nothing is lost when you close the app.

## Features

- **Add** a task with a title and priority (Low / Medium / High)
- **View** all tasks in a table with index number, priority and status (Pending / Done)
- **Mark** a task as completed
- **Delete** a task (with confirmation)
- **Sort** tasks: pending first, then High → Low priority (bonus)
- **Auto-save & load** using `tasks.json`
- Invalid input (letters, out-of-range numbers, empty titles, a corrupted JSON file, Ctrl+C) is handled with `try/except` instead of crashing

## Requirements

- Python 3.7 or newer
- No external libraries (standard library only)

## How to run

```bash
git clone https://github.com/Anupbatakurki/cli-todo-manager.git
cd cli-todo-manager
python todo.py        # use python3 on macOS/Linux if needed
```

Then choose an option from the menu:

```
========== 📝 TO-DO MANAGER ==========
 1. Add task
 2. View tasks
 3. Mark task as completed
 4. Delete task
 5. Sort tasks (by status & priority)
 6. Exit
======================================
```

## Example

```
#   Title                 Priority  Status
--------------------------------------------
1   Finish ML assignment  High      • Pending
2   Buy groceries         Low       ✔ Done

2 task(s): 1 done, 1 pending
```

## How saving works

`tasks.json` is created next to `todo.py` the first time you add a task. It is updated after every change, written via a temporary file so it can't be left half-written. Each task looks like:

```json
{
    "title": "Finish ML assignment",
    "priority": "High",
    "status": "Pending",
    "created_at": "2026-12-10 16:00"
}
```

## Project structure

```
├── todo.py      # the app
├── README.md
└── .gitignore   # keeps your personal tasks.json out of git
```
