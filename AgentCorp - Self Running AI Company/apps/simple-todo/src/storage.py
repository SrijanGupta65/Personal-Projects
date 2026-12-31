# storage.py
"""
Simple storage module for the SimpleTodo command-line application.
It provides two functions:

* load_tasks()  -> list[dict]
    Load a list of tasks from `tasks.json` in the current working directory.
    If the file does not exist or is empty, an empty list is returned.
    If the file is damaged, TasksFileError is raised so it is not overwritten.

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


class TasksFileError(Exception):
    """Raised when `tasks.json` exists but cannot be read as a list of tasks."""


def load_tasks() -> List[Dict]:
    """Load and return the list of tasks from `tasks.json`.

    Returns:
        A list of task dictionaries. If the file does not exist or is empty,
        an empty list is returned.

    Raises:
        TasksFileError: If the file is damaged or cannot be read.
    """
    if not os.path.exists(TASKS_FILE):
        return []

    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            text = f.read()
        if not text.strip():
            return []

        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("expected a list of tasks")

        tasks = []
        for item in data:
            tasks.append(
                {
                    "id": int(item["id"]),
                    "title": str(item["title"]),
                    "done": bool(item["done"]),
                }
            )
        return tasks
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Stop here: returning an empty list would make the next save
        # replace the user's tasks.
        raise TasksFileError(
            f"Could not read {TASKS_FILE} ({type(error).__name__}: {error}). "
            "Fix or move the file, then try again."
        ) from error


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
