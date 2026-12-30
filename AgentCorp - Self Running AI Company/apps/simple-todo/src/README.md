# SimpleTodo

SimpleTodo is a minimal command‑line to‑do list that lets you add, list, and complete tasks.
All data is stored locally in a `tasks.json` file so your list persists across runs.

## Getting started

1. **Clone or download the repository**  
   ```bash
   git clone <url> simple-todo
   cd simple-todo
   ```

2. **Run the program**

   ```bash
   python todo.py <command> [arguments]
   ```

The application requires **Python 3.12** or newer and no external dependencies.

---

## Available Commands

| Command | Usage | Example | Output |
|---------|-------|---------|--------|
| **add** | `python todo.py add "<title>"` | `python todo.py add "Buy milk"` | `Added task 1: Buy milk` |
| **list** | `python todo.py list` | `python todo.py list` | `1. [ ] Buy milk` (or `1. [x] Buy milk` if completed) |
| **done** | `python todo.py done <id>` | `python todo.py done 1` | `Completed task 1: Buy milk` |

### Special cases

* Listing when there are no tasks: `No tasks yet.`
* Completing an unknown ID: `Task 9 not found.`

---

## Folder structure

```
simple-todo/
├── storage.py   # I/O for tasks.json
├── todo.py      # Command‑line interface using argparse
└── README.md    # This document
```

* `storage.py` contains `load_tasks()` and `save_tasks()` which read/write a JSON file in the current working directory.
* `todo.py` parses the command, calls the appropriate function, and prints the result.

---

## Data model

```python
# Stored in tasks.json as a list of dictionaries
{
    "id": int,      # Sequential, starting at 1
    "title": str,   # Task description
    "done": bool    # Completion status
}
```

The JSON file is human‑readable and can be edited manually if desired.

---

## License

This project is released under the MIT License.

---
