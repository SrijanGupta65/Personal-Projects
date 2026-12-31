# todo.py
"""
SimpleTodo command-line interface.
Supports adding, listing, and completing tasks.
"""

from __future__ import annotations

import argparse
import sys

from storage import TasksFileError, load_tasks, save_tasks


def add_task(title: str) -> None:
    """Add a new task with the given title."""
    tasks = load_tasks()
    # Determine next id
    next_id = 1
    if tasks:
        next_id = max(task["id"] for task in tasks) + 1

    new_task = {"id": next_id, "title": title, "done": False}
    tasks.append(new_task)
    save_tasks(tasks)
    print(f"Added task {next_id}: {title}")


def list_tasks() -> None:
    """Print all tasks, or a message if there are none."""
    tasks = load_tasks()
    if not tasks:
        print("No tasks yet.")
        return

    # Sort tasks by id for deterministic output
    for task in sorted(tasks, key=lambda x: x["id"]):
        status = "[x]" if task["done"] else "[ ]"
        print(f"{task['id']}. {status} {task['title']}")


def complete_task(task_id: int) -> None:
    """Mark the task with the given id as done."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            if not task["done"]:
                task["done"] = True
                save_tasks(tasks)
            print(f"Completed task {task_id}: {task['title']}")
            return
    # If we reach here, task was not found
    print(f"Task {task_id} not found.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python todo.py",
        description="SimpleTodo: a simple command-line to-do list",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add command
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Title of the task", type=str)

    # list command
    subparsers.add_parser("list", help="List all tasks")

    # done command
    done_parser = subparsers.add_parser("done", help="Mark a task as done")
    done_parser.add_argument("id", help="ID of the task to complete", type=int)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            add_task(args.title)
        elif args.command == "list":
            list_tasks()
        elif args.command == "done":
            complete_task(args.id)
        else:
            parser.error("Unknown command")
    except TasksFileError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
