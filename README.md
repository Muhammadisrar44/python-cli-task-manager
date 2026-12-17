# Python CLI Task Manager

## 1. Project Title and Overview
**Python CLI Task Manager** is a Python project built to organize daily tasks and analyze task progress from the command line, supported by a clean workspace interface for visual task management and report exports.
- **Program 1 (`task_manager.py`)**: An interactive menu-driven CLI application that lets users add tasks, display all tasks, search by ID or title, update task status (`Pending` or `Completed`), delete tasks, filter by category (`Study`, `Work`, `Personal`, `Health`), count tasks, and handle invalid inputs cleanly.
- **Program 2 (`task_summary_analyzer.py`)**: A standalone CLI progress analyzer that collects task entries independently and generates a full summary report containing total, completed, and pending counts, category counts, completion percentage, and lists of completed and pending tasks.

## 2. Description of Both Programs
### `task_manager.py` (Program 1)
- Adds tasks with non-empty title and description, category selection (`Study`, `Work`, `Personal`, `Health`), a unique numeric task ID, and initial status `Pending`.
- Displays all tasks or a clear message when no tasks exist.
- Searches tasks by numeric ID or case-insensitive title match.
- Updates task status between `Pending` and `Completed` with task ID and status validation.
- Deletes tasks by ID with confirmation and handles invalid or missing task IDs.
- Displays tasks belonging to a selected category.
- Counts total tasks, pending tasks, and completed tasks.
- Keeps displaying the menu until `Exit` is chosen and handles invalid menu choices without crashing.

### `task_summary_analyzer.py` (Program 2)
- Operates independently without relying on `task_manager.py`.
- Prompts for how many tasks to analyze (supporting `0` tasks and rejecting non-integer values).
- Collects and validates task title (non-empty), category (`Study`, `Work`, `Personal`, `Health`), and status (`Pending`, `Completed`).
- Generates a report showing total tasks, completed tasks, pending tasks, per-category counts, completion percentage (`0.0%` when total is `0`), and lists of pending and completed tasks.

## 3. Python Concepts Used
- **Variables and Data Types**: Strings, integers, floats, booleans, lists, tuples, and dictionaries.
- **Input and Output**: `input()` and formatted `print()` output using f-strings.
- **Conditional Statements and Loops**: `if`/`elif`/`else`, `while` loops for menu and input validation, and `for` loops for iteration and filtering.
- **Functions and Scope**: Modular functions with parameters, return values, and clean local/module scope.
- **String and List Operations**: `.strip()`, `.title()`, `.lower()`, `.isdigit()`, `.append()`, `.remove()`, and `len()`.
- **Tuples and Input Validation**: Fixed tuples for categories and statuses with clean error handling.

## 4. How to Run Both Programs
Open Command Prompt or terminal in the `python-cli-task-manager` folder and run each Python file separately:

```bash
python task_manager.py