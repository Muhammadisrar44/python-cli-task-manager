"""
TaskFlow Studio Web Workspace
File Name: ui_app.py
Provides a clean web UI, persistent task storage (tasks_data.json), and multi-format report exports.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "tasks_data.json"

CATEGORIES: tuple[str, ...] = ("Study", "Work", "Personal", "Health")
STATUSES: tuple[str, ...] = ("Pending", "Completed")


def clean_text(value: object) -> str:
    """Clean whitespace and remove stray backslashes."""
    text = str(value or "").replace("\\", "").strip()
    return " ".join(text.split())


def load_tasks_from_disk() -> tuple[list[dict], int]:
    """Load persisted tasks from JSON storage."""
    if not DATA_FILE.exists():
        return [], 1

    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return [], 1
    except (json.JSONDecodeError, OSError):
        return [], 1

    loaded: list[dict] = []
    highest_id = 0

    for item in raw:
        if not isinstance(item, dict):
            continue
        try:
            task_id = int(item.get("id", 0))
        except (TypeError, ValueError):
            continue

        title = clean_text(item.get("title"))
        description = clean_text(item.get("description"))
        category = clean_text(item.get("category")).title()
        status = clean_text(item.get("status")).title()
        created_at = clean_text(item.get("created_at")) or datetime.now().strftime("%Y-%m-%d %H:%M")

        if task_id > 0 and title and description and category in CATEGORIES and status in STATUSES:
            loaded.append(
                {
                    "id": task_id,
                    "title": title,
                    "description": description,
                    "category": category,
                    "status": status,
                    "created_at": created_at,
                }
            )
            if task_id > highest_id:
                highest_id = task_id

    return loaded, highest_id + 1


def save_tasks_to_disk(items: list[dict]) -> None:
    """Save tasks to JSON file."""
    DATA_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


tasks, next_task_id = load_tasks_from_disk()


def find_task(task_id: int) -> dict | None:
    """Find a task by ID."""
    for item in tasks:
        if item["id"] == task_id:
            return item
    return None


def build_summary() -> dict:
    """Compute counts, completion percentage, and lists."""
    total = len(tasks)
    completed_list = [t for t in tasks if t["status"] == "Completed"]
    pending_list = [t for t in tasks if t["status"] == "Pending"]

    completed_count = len(completed_list)
    pending_count = len(pending_list)

    category_counts = {
        category: sum(1 for t in tasks if t["category"] == category)
        for category in CATEGORIES
    }

    completion_percentage = round((completed_count / total) * 100, 1) if total > 0 else 0.0

    return {
        "total_tasks": total,
        "completed_count": completed_count,
        "pending_count": pending_count,
        "completion_percentage": completion_percentage,
        "category_counts": category_counts,
        "completed_tasks": completed_list,
        "pending_tasks": pending_list,
    }


def build_text_report(summary: dict) -> str:
    """Generate a clean plain-text summary report."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "============================================================",
        "TASKFLOW STUDIO — TASK SUMMARY & PROGRESS REPORT",
        f"Author       : muhammadisrar",
        f"Generated At : {stamp}",
        "============================================================",
        f"Total Tasks          : {summary['total_tasks']}",
        f"Completed Tasks      : {summary['completed_count']}",
        f"Pending Tasks        : {summary['pending_count']}",
        f"Completion Rate      : {summary['completion_percentage']:.1f}%",
        "",
        "CATEGORY SUMMARY",
        "------------------------------------------------------------",
    ]
    for cat, count in summary["category_counts"].items():
        lines.append(f"  {cat:<12}: {count}")

    lines.extend(["", "COMPLETED TASKS", "------------------------------------------------------------"])
    if summary["completed_tasks"]:
        for idx, t in enumerate(summary["completed_tasks"], start=1):
            lines.append(f"  {idx}. [#{t['id']}] {t['title']} ({t['category']}) — {t['description']}")
    else:
        lines.append("  No completed tasks yet.")

    lines.extend(["", "PENDING TASKS", "------------------------------------------------------------"])
    if summary["pending_tasks"]:
        for idx, t in enumerate(summary["pending_tasks"], start=1):
            lines.append(f"  {idx}. [#{t['id']}] {t['title']} ({t['category']}) — {t['description']}")
    else:
        lines.append("  No pending tasks.")

    lines.append("============================================================")
    return "\n".join(lines)


def build_markdown_report(summary: dict) -> str:
    """Generate a clean Markdown summary report."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Task Progress Report",
        "",
        f"- **Author:** muhammadisrar",
        f"- **Generated:** {stamp}",
        f"- **Total Tasks:** {summary['total_tasks']}",
        f"- **Completed Tasks:** {summary['completed_count']}",
        f"- **Pending Tasks:** {summary['pending_count']}",
        f"- **Completion Rate:** {summary['completion_percentage']:.1f}%",
        "",
        "## Category Breakdown",
        "",
    ]
    for cat, count in summary["category_counts"].items():
        lines.append(f"- **{cat}:** {count}")

    lines.extend(["", "## Completed Tasks", ""])
    if summary["completed_tasks"]:
        for t in summary["completed_tasks"]:
            lines.append(f"- **#{t['id']} {t['title']}** ({t['category']}): {t['description']}")
    else:
        lines.append("- None")

    lines.extend(["", "## Pending Tasks", ""])
    if summary["pending_tasks"]:
        for t in summary["pending_tasks"]:
            lines.append(f"- **#{t['id']} {t['title']}** ({t['category']}): {t['description']}")
    else:
        lines.append("- None")

    return "\n".join(lines)


@app.route("/")
def index():
    """Serve the main single-page workspace."""
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    """Return filtered tasks and summary report."""
    query = clean_text(request.args.get("q")).lower()
    category = clean_text(request.args.get("category")) or "All"
    status = clean_text(request.args.get("status")) or "All"

    filtered = list(tasks)

    if category != "All":
        cat_title = category.title()
        if cat_title not in CATEGORIES:
            return jsonify({"error": "Invalid category selected."}), 400
        filtered = [t for t in filtered if t["category"] == cat_title]

    if status != "All":
        status_title = status.title()
        if status_title not in STATUSES:
            return jsonify({"error": "Invalid status selected."}), 400
        filtered = [t for t in filtered if t["status"] == status_title]

    if query:
        filtered = [
            t
            for t in filtered
            if query in t["title"].lower()
            or query in t["description"].lower()
            or query in t["category"].lower()
            or query == str(t["id"])
        ]

    return jsonify({"tasks": filtered, "summary": build_summary()})


@app.route("/api/tasks", methods=["POST"])
def create_task():
    """Add a new task with validation."""
    global next_task_id
    payload = request.get_json(silent=True) or {}

    title = clean_text(payload.get("title"))
    description = clean_text(payload.get("description"))
    category = clean_text(payload.get("category")).title()

    if not title:
        return jsonify({"error": "Please enter a task title."}), 400
    if not description:
        return jsonify({"error": "Please enter a task description."}), 400
    if category not in CATEGORIES:
        return jsonify({"error": "Choose Study, Work, Personal, or Health."}), 400

    task = {
        "id": next_task_id,
        "title": title,
        "description": description,
        "category": category,
        "status": "Pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    next_task_id += 1
    tasks.append(task)
    save_tasks_to_disk(tasks)

    return jsonify({"task": task, "summary": build_summary()}), 201


@app.route("/api/tasks/<int:task_id>/status", methods=["PATCH"])
def update_status(task_id: int):
    """Toggle or set task status between Pending and Completed."""
    task = find_task(task_id)
    if not task:
        return jsonify({"error": f"Task #{task_id} not found."}), 404

    payload = request.get_json(silent=True) or {}
    new_status = clean_text(payload.get("status")).title()
    if new_status not in STATUSES:
        return jsonify({"error": "Status must be Pending or Completed."}), 400

    task["status"] = new_status
    save_tasks_to_disk(tasks)
    return jsonify({"task": task, "summary": build_summary()})


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id: int):
    """Delete a task by ID."""
    task = find_task(task_id)
    if not task:
        return jsonify({"error": f"Task #{task_id} not found."}), 404

    tasks.remove(task)
    save_tasks_to_disk(tasks)
    return jsonify({"deleted_id": task_id, "summary": build_summary()})


@app.route("/api/report/download", methods=["GET"])
def download_report():
    """Download progress report in txt, md, or json format."""
    fmt = clean_text(request.args.get("format")).lower() or "txt"
    summary = build_summary()

    if fmt == "md":
        return Response(
            build_markdown_report(summary),
            mimetype="text/markdown; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=task_progress_report.md"},
        )

    if fmt == "json":
        payload = {
            "author": "muhammadisrar",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "summary": summary,
            "tasks": tasks,
        }
        return Response(
            json.dumps(payload, indent=2, ensure_ascii=False),
            mimetype="application/json; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=task_progress_report.json"},
        )

    return Response(
        build_text_report(summary),
        mimetype="text/plain; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=task_progress_report.txt"},
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)