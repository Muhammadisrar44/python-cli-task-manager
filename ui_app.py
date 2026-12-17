"""
TaskFlow Studio Web Workspace
File Name: ui_app.py
Serves the web UI and optionally syncs tasks with tasks_data.json.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "tasks_data.json"

CATEGORIES: tuple[str, ...] = ("Study", "Work", "Personal", "Health")
STATUSES: tuple[str, ...] = ("Pending", "Completed")


def clean_text(value: object) -> str:
    """Normalize text and remove stray backslashes."""
    text = str(value or "").replace("\\", "").strip()
    return " ".join(text.split())


def load_tasks() -> tuple[list[dict], int]:
    """Load saved tasks from tasks_data.json if present."""
    if not DATA_FILE.exists():
        return [], 1
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return [], 1
    except (json.JSONDecodeError, OSError):
        return [], 1

    valid: list[dict] = []
    max_id = 0
    for item in raw:
        if not isinstance(item, dict):
            continue
        try:
            tid = int(item.get("id", 0))
        except (TypeError, ValueError):
            continue
        title = clean_text(item.get("title"))
        desc = clean_text(item.get("description"))
        cat = clean_text(item.get("category")).title()
        status = clean_text(item.get("status")).title()
        if tid > 0 and title and desc and cat in CATEGORIES and status in STATUSES:
            valid.append(
                {
                    "id": tid,
                    "title": title,
                    "description": desc,
                    "category": cat,
                    "status": status,
                    "created_at": clean_text(item.get("created_at")) or datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
            )
            if tid > max_id:
                max_id = tid
    return valid, max_id + 1


def save_tasks(items: list[dict]) -> None:
    """Persist tasks to tasks_data.json."""
    DATA_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


tasks, next_id = load_tasks()


@app.route("/")
def index():
    """Render the TaskFlow Studio workspace."""
    return render_template("index.html")


@app.route("/api/tasks", methods=["GET", "POST"])
def handle_tasks():
    """Get all tasks or create a new task."""
    global next_id
    if request.method == "GET":
        return jsonify({"tasks": tasks, "next_id": next_id})

    payload = request.get_json(silent=True) or {}
    title = clean_text(payload.get("title"))
    description = clean_text(payload.get("description"))
    category = clean_text(payload.get("category")).title()

    if not title:
        return jsonify({"error": "Task title cannot be empty."}), 400
    if not description:
        return jsonify({"error": "Task description cannot be empty."}), 400
    if category not in CATEGORIES:
        return jsonify({"error": "Invalid category."}), 400

    new_task = {
        "id": next_id,
        "title": title,
        "description": description,
        "category": category,
        "status": "Pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    next_id += 1
    tasks.append(new_task)
    save_tasks(tasks)
    return jsonify({"task": new_task, "tasks": tasks}), 201


@app.route("/api/tasks/<int:task_id>", methods=["PATCH", "DELETE"])
def modify_task(task_id: int):
    """Update task status or delete task."""
    target = next((t for t in tasks if t["id"] == task_id), None)
    if not target:
        return jsonify({"error": "Task not found."}), 404

    if request.method == "DELETE":
        tasks.remove(target)
        save_tasks(tasks)
        return jsonify({"deleted_id": task_id, "tasks": tasks})

    payload = request.get_json(silent=True) or {}
    new_status = clean_text(payload.get("status")).title()
    if new_status not in STATUSES:
        return jsonify({"error": "Status must be Pending or Completed."}), 400

    target["status"] = new_status
    save_tasks(tasks)
    return jsonify({"task": target, "tasks": tasks})


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)