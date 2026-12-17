"""
Program 2: Task Summary and Progress Analyzer
File Name: task_summary_analyzer.py
Independently collects task entries and generates a progress summary report.
"""

CATEGORIES = ("Study", "Work", "Personal", "Health")
STATUSES = ("Pending", "Completed")


def get_task_count() -> int:
    """Prompt the user for a non-negative integer number of tasks to analyze."""
    while True:
        raw_count = input("How many tasks do you want to analyze? ").strip()
        if raw_count.isdigit():
            return int(raw_count)
        print("Invalid input! Please enter a non-negative whole number (0 or greater).")


def get_non_empty_title(task_number: int) -> str:
    """Prompt for a non-empty task title."""
    while True:
        title = input(f"Enter title for task {task_number}: ").strip()
        if title:
            return title
        print("Error: Task title cannot be empty. Please try again.")


def get_valid_category() -> str:
    """Prompt for a valid category from CATEGORIES."""
    while True:
        print("Categories:", ", ".join(CATEGORIES))
        raw_category = input("Enter task category: ").strip().title()
        if raw_category in CATEGORIES:
            return raw_category
        print("Invalid category! Allowed values: Study, Work, Personal, Health.")


def get_valid_status() -> str:
    """Prompt for a valid status from STATUSES."""
    while True:
        print("Statuses:", ", ".join(STATUSES))
        raw_status = input("Enter task status: ").strip().title()
        if raw_status in STATUSES:
            return raw_status
        print("Invalid status! Allowed values: Pending or Completed.")


def collect_tasks(count: int) -> list[dict]:
    """Collect task details for the specified number of tasks."""
    tasks: list[dict] = []
    for index in range(1, count + 1):
        print(f"\n--- Task {index} of {count} ---")
        title = get_non_empty_title(index)
        category = get_valid_category()
        status = get_valid_status()
        tasks.append(
            {
                "title": title,
                "category": category,
                "status": status,
            }
        )
    return tasks


def calculate_summary(tasks: list[dict]) -> dict:
    """Compute counts, completion percentage, and status-wise task lists."""
    total_tasks = len(tasks)
    completed_tasks = [task["title"] for task in tasks if task["status"] == "Completed"]
    pending_tasks = [task["title"] for task in tasks if task["status"] == "Pending"]

    completed_count = len(completed_tasks)
    pending_count = len(pending_tasks)

    category_counts = {
        category: sum(1 for task in tasks if task["category"] == category)
        for category in CATEGORIES
    }

    if total_tasks == 0:
        completion_percentage = 0.0
    else:
        completion_percentage = (completed_count / total_tasks) * 100

    return {
        "total_tasks": total_tasks,
        "completed_count": completed_count,
        "pending_count": pending_count,
        "category_counts": category_counts,
        "completion_percentage": completion_percentage,
        "pending_tasks": pending_tasks,
        "completed_tasks": completed_tasks,
    }


def print_summary_report(summary: dict) -> None:
    """Display the formatted task summary and progress report."""
    print("\n==========================================")
    print("      TASK SUMMARY & PROGRESS REPORT      ")
    print("==========================================")
    print(f"Total Tasks          : {summary['total_tasks']}")
    print(f"Completed Tasks      : {summary['completed_count']}")
    print(f"Pending Tasks        : {summary['pending_count']}")
    print(f"Completion Percentage: {summary['completion_percentage']:.1f}%")

    print("\n--- Tasks by Category ---")
    for category, count in summary["category_counts"].items():
        print(f"  {category:<10}: {count}")

    print("\n--- Completed Tasks ---")
    if summary["completed_tasks"]:
        for idx, title in enumerate(summary["completed_tasks"], start=1):
            print(f"  {idx}. {title}")
    else:
        print("  None")

    print("\n--- Pending Tasks ---")
    if summary["pending_tasks"]:
        for idx, title in enumerate(summary["pending_tasks"], start=1):
            print(f"  {idx}. {title}")
    else:
        print("  None")
    print("==========================================")


def main() -> None:
    """Run the Task Summary and Progress Analyzer."""
    task_count = get_task_count()
    tasks = collect_tasks(task_count)
    summary = calculate_summary(tasks)
    print_summary_report(summary)


if __name__ == "__main__":
    main()