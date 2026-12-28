# CharF: System Design  

## Overview  
CharF is a lightweight CLI tool written in pure Python that quickly reports the frequency of each character in a given text file. It uses only the standard library, making it convenient for writers, students, programmers, and hobbyists who want an instant, dependency‑free text analysis without the overhead of larger utilities.

---

## System Architecture  

```mermaid
flowchart LR
  subgraph CLI
    cli["Command Line"]
  end
  cli-->|"parses ARGS"| parser["Argument Parser"]
  parser-->|"returns config"| core["Main Application"]
  core-->|"fetch file"| fileReader["File Reader"]
  fileReader-->|"text"| freqCounter["Frequency Counter"]
  freqCounter-->|"freq_map"| sorter["Sorter"]
  sorter-->|"sorted list"| printer["Printer"]
  printer-->|"output"| cli

  classDef service fill:#dbeafe,stroke:#2563eb,color:#111827
  class cli,parser,core,fileReader,freqCounter,sorter,printer service
```

---

## Workflow  

| Stage | Component | Responsibility |
|-------|-----------|----------------|
| **Parse CLI** | Argument Parser | Parse command‑line arguments (file path, flags). |
| **Initialize** | Main Application | Validate inputs, orchestrate downstream steps. |
| **Read File** | File Reader | Load the entire file into memory (safe‑size check). |
| **Count** | Frequency Counter | Build a dictionary mapping each character to its count. |
| **Sort** | Sorter | Order the dictionary by count (descending) and then by character. |
| **Display** | Printer | Pretty‑print the sorted list to stdout. |

---

## Main User Flow  

```mermaid
sequenceDiagram
  participant U as User
  participant CLI as CLI
  participant P as Parser
  participant M as MainApp
  participant FR as FileReader
  participant FC as FrequencyCounter
  participant S as Sorter
  participant PR as Printer

  U->>CLI: charf file.txt
  CLI->>P: parse(sys.argv)
  P->>M: config
  M->>FR: read(file_path)
  FR->>M: text
  M->>FC: count(text)
  FC->>M: freq_map
  M->>S: sort(freq_map)
  S->>M: sorted_list
  M->>PR: print(sorted_list)
  PR->>CLI: output
```

---

## Component Specs  

| Component | Purpose | Inputs | Outputs | Done When |
|-----------|---------|--------|---------|-----------|
| **Argument Parser** | Extract CLI flags and the file path. | `sys.argv` | `args` object (file path, options) | All required arguments present and validated. |
| **Main Application** | Validate config, execute pipeline, handle errors. | `args` | None (or prints) | All downstream components complete or error handling finished. |
| **File Reader** | Load file content into memory. | `file_path` | `str` content | Content loaded; file exists; size <= 10 MiB. |
| **Frequency Counter** | Count occurrences of each Unicode code point. | `text` | `dict[str, int]` | All characters processed; dict populated. |
| **Sorter** | Create a list of `(char, count)` sorted by count desc, then char asc. | `freq_map` | `list[tuple[str, int]]` | List fully sorted. |
| **Printer** | Output a human‑readable table. | `sorted_list` | `stdout` | All rows printed to console. |

---

## Data Model  

```mermaid
erDiagram
  CHARACTER {
    string char PK "Unique character"
  }
  FREQUENCY {
    int count PK "Occurrence count"
  }
  CHARACTER ||..|| FREQUENCY : has
```

*Explanation:*  
- `CHARACTER` represents a single Unicode code point.  
- `FREQUENCY` holds the number of times that character appears.  
- The relationship is one‑to‑one; every character has exactly one frequency record.

---

## API Endpoints  

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `read_file(file_path: str) -> str` | Open and read the file. | Path to the text file. | File contents as a string. |
| `compute_frequency(text: str) -> Dict[str, int]` | Count each character. | Text buffer. | Mapping of character → count. |
| `sort_frequencies(freq_map: Dict[str, int]) -> List[Tuple[str, int]]` | Sort by count desc, then char asc. | Frequency map. | Sorted list of tuples. |
| `print_results(sorted_list: List[Tuple[str, int]]) -> None` | Pretty‑print to stdout. | Sorted character–count list. | None. |

*Note:* These functions are pure and testable; the CLI simply stitches them together.

---

## Security  

- **File Size Limit:** Reject files larger than 10 MiB to prevent OOM.  
- **Path Validation:** Ensure the path points to a regular file (no symlink loops).  
- **Error Handling:** Gracefully handle I/O errors, permission issues, and decoding problems (default to UTF‑8 with replacement).  
- **No External Input:** Since the tool only reads and prints, it poses no remote‑execution risk.  

---

## Technologies Used  

- **Python 3.12** (standard library only)  
  - `argparse` – CLI argument parsing  
  - `pathlib` – Path handling  
  - `collections.Counter` – Efficient counting  
  - `typing` – Type hints  
- **Mermaid** – Documentation diagrams  

Filesystem IO, Unicode decoding, and simple sorting are all covered by the std‑lib.

---

## Folder Structure  

```
charf/
├─ README.md
├─ __init__.py
├─ main.py           # Entry point (argparse + orchestration)
├─ parser.py         # ArgumentParser wrapper
├─ file_reader.py    # read_file()
├─ frequency_counter.py
├─ sorter.py
├─ printer.py
└─ utils.py          # Shared utilities (e.g., size check)
tests/
├─ conftest.py
├─ test_parser.py
├─ test_file_reader.py
├─ test_frequency_counter.py
├─ test_sorter.py
└─ test_printer.py
```

---

## Build Order  

1. Create repository and `README.md`.  
2. Add `__init__.py`.  
3. Implement `parser.py` – parse `--file` and optional flags.  
4. Implement `file_reader.py` – read file with size guard.  
5. Implement `frequency_counter.py`.  
6. Implement `sorter.py`.  
7. Implement `printer.py`.  
8. Wire them together in `main.py`.  
9. Write unit tests for each module in `tests/`.  
10. Add CI configuration (optional).  
11. Publish a runnable script (`python -m charf ...` or console script entry).  

Follow this order to keep development incremental and testable.