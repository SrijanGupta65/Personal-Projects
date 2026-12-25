# SimpleTodo: System Design

## Overview
SimpleTodo is a small command-line to-do list. The user can add tasks, list them, and mark them as done. Tasks are saved in a JSON file so they are still there next time.

## System Architecture
```mermaid
flowchart LR
    user["User"] -->|types a command| cli
    subgraph App["SimpleTodo"]
        cli["todo.py"] -->|loads and saves tasks| storage["storage.py"]
    end
    storage -->|reads and writes| file["tasks.json"]

    classDef person fill:#fef3c7,stroke:#b45309,color:#111827
    classDef code fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef data fill:#dcfce7,stroke:#16a34a,color:#111827
    class user person
    class cli,storage code
    class file data
```

## Workflow

| Stage | Component | Responsibility |
|---|---|---|
| 1 | `todo.py` | Reads the command the user typed |
| 2 | `storage.py` | Loads the saved tasks |
| 3 | `todo.py` | Adds, lists or completes a task |
| 4 | `storage.py` | Saves the tasks if they changed |

## Main User Flow
```mermaid
sequenceDiagram
    participant U as User
    participant T as todo.py
    participant S as storage.py
    U->>T: add "Buy milk"
    T->>S: load_tasks()
    S-->>T: list of tasks
    T->>S: save_tasks(tasks)
    T-->>U: Added task 1: Buy milk
```

## Component Specs

### storage.py
- **Purpose:** load and save tasks in `tasks.json`, in the folder where the command is run.
- **Functions:** `load_tasks()` returns a list of tasks, or an empty list if the file does not exist. `save_tasks(tasks)` writes the list to the file.
- **Done when:** tasks that were saved are the same when loaded again.

### todo.py
- **Purpose:** the command-line program. It uses `argparse` and the functions in `storage.py`.
- **Commands:**

| Command | What it does | Output |
|---|---|---|
| `python todo.py add "Buy milk"` | Adds a task that is not done | `Added task 1: Buy milk` |
| `python todo.py list` | Shows every task | `1. [ ] Buy milk`, or `1. [x] Buy milk` if it is done |
| `python todo.py done 1` | Marks task 1 as done | `Completed task 1: Buy milk` |

- **Special cases:** `list` with no tasks prints `No tasks yet.` and `done` with an unknown ID prints `Task 9 not found.`
- **Done when:** all three commands and both special cases print the output above.

## Data Model
```mermaid
erDiagram
    TASK {
        int id
        string title
        boolean done
    }
```
`tasks.json` holds a list of tasks. The first ID is 1, and each new task gets the highest ID plus 1.

## API Endpoints
None. This is a command-line program.

## Security
The program only reads and writes `tasks.json`. It does not use the internet, passwords or API keys.

## Technologies Used
Python 3.12 and its standard library only. There is nothing to install.

## Folder Structure
```
simple-todo/
├── storage.py
├── todo.py
└── README.md
```
File paths are relative to the `simple-todo/` folder. `README.md` explains the three commands.

## Build Order
1. `storage.py`
2. `todo.py`
3. `README.md`
