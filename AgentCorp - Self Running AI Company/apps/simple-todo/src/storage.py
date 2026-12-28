# storage.py
"""
Simple storage module for the SimpleTodo command-line application.
It provides two functions:

* load_tasks()  -> list[dict]
    Load a list of tasks from `tasks.json` in the current working directory.
    If the file does not exist or cannot be parsed, an empty list is returned.

* save_tasks(tasks: list[dict]) -> None
    Write the list of tasks back to `tasks.json` in the current working directory.

Each task is represented as a dictionary with keys:
    'id'   : int
    'title': str
    'done' : bool
"""
from __future__ import annotations

import json
import os
from typing import List, Dict

TASKS_FILE = os.path.join(os.getcwd(), "tasks.json")


def load_tasks() -> List[Dict]:
    """Load and return the list of tasks from `tasks.json`.

    Returns:
        A list of task dictionaries. If the file does not exist or is empty,
        an empty list is returned.
    """
    if not os.path.exists(TASKS_FILE):
        return []

    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                # Ensure each item is a dict with expected keys
                tasks = []
                for item in data:
                    if (
                        isinstance(item, dict)
                        and "id" in item
                        and "title" in item
                        and "done" in item
                    ):
                        tasks.append(
                            {
                                "id": int(item["id"]),
                                "title": str(item["title"]),
                                "done": bool(item["done"]),
                            }
                        )
                return tasks
            return []
    except (json.JSONDecodeError, OSError):
        # In case of any error reading/parsing, fall back to empty list
        return []


def save_tasks(tasks: List[Dict]) -> None:
    """Save the given list of tasks to `tasks.json`.

    Args:
        tasks: A list of task dictionaries to save.
    """
    # Ensure the directory exists (it should, but defensive)
    os.makedirs(os.path.dirname(TASKS_FILE), exist_ok=True)

    # Convert tasks to a JSON serializable format
    serializable = []
    for task in tasks:
        serializable.append(
            {
                "id": int(task["id"]),
                "title": str(task["title"]),
                "done": bool(task["done"]),
            }
        )

    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, ensure_ascii=False)
