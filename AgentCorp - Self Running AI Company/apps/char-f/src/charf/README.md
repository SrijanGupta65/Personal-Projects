# CharF – Character Frequency CLI Tool  
*Python 3.12 – No external dependencies*

---

## Overview

`charf` is a lightweight command‑line utility that reports how many times each character appears in a text file.  
It is:

- **Fast** – reads the file into memory once and uses `collections.Counter`.  
- **Small** – pure Python, < 10 KiB of code.  
- **Safe** – only processes files up to 10 MiB; verifies the file is a regular file.  
- **Robust** – UTF‑8 decoding with the “replace” error handler so corrupt bytes don’t crash the tool.  

Ideal for writers, students, programmers, or anyone who wants a quick glance at the character makeup of a document.

---

## Installation

No installation is required; run the module directly with Python 3.12+:

```bash
# using the repository
python -m charf.example.txt
```

If you want a ready‑to‑use script:

```bash
# create a local virtualenv (optional but recommended)
python -m venv .venv
source .venv/bin/activate

# install the package
pip install -e .          # if you clone the repo locally

# or simply run:
python -m charf path/to/file.txt
```

---

## Usage

```
$ python -m charf -h
usage: charf [-h] [-v] file

positional arguments:
  file        Path to the text file to analyze

optional arguments:
  -h, --help  show this help message and exit
  -v, --verbose
              Enable verbose mode (print diagnostic messages)
```

`charf` expects a single argument – the path to the file.  
Only a regular file is accepted; symlinks or directories raise an error.

If the file size exceeds **10 MiB** the program aborts with a clear message.

---

## How it works

1. **Argument parsing** – `argparse` pulls the file path.  
2. **File reading** – reads entire file in UTF‑8, replacing invalid bytes.  
3. **Counting** – `collections.Counter` builds a mapping of characters → count.  
4. **Sorting** – tuples are sorted by descending count, then ascending character.  
5. **Printing** – a table is printed to stdout:

```
Character   Count
────────────────────
t           1234
e           1178
...
```

---

## Development

The source layout:

```
charf/
├─ __init__.py
├─ main.py
├─ parser.py
├─ file_reader.py
├─ frequency_counter.py
├─ sorter.py
├─ printer.py
├─ utils.py
tests/
  ├─ conftest.py
  ├─ test_*.py
...
```

*Run tests* with `pytest` in the repository root.

---

## License

MIT License – see `LICENSE` in the repository.  

---
