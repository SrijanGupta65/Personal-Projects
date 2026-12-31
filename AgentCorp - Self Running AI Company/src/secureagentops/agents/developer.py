import re
from pathlib import Path

from secureagentops.agents.config import DEVELOPER_MODEL
from secureagentops.security import (
    ALLOWED_EXTENSIONS,
    MAX_FILES,
    SecurityError,
    audit,
    call_model,
    check_file,
    check_file_path,
    wrap_untrusted,
)

SYSTEM_PROMPT = """You are the Developer Agent in a software factory.
Build the application exactly as the system design describes.
Do not add features, files or tools that are not in the design.
Keep the code simple and readable.
Write complete code with no placeholders. Never include real passwords or API keys.

Every file is checked by a program, and one bad file stops the whole build. So:
- Import only the Python standard library and the app's own files. Write tests with
  unittest, not pytest.
- Do not use the network, subprocess, asyncio, multiprocessing, importlib, ctypes, pickle,
  os.system, eval, exec or compile. re.compile is fine.
In the files you are given, triple double quotes are shown as triple single quotes."""

PLAN_PROMPT = f"""List every file needed to build this application.
Use the files and paths in the design's folder structure.
List files that others depend on first.
List at most {MAX_FILES} files. Allowed file types: {", ".join(sorted(ALLOWED_EXTENSIONS))}.
Leave out hidden files such as .gitignore, and files without a type such as LICENSE.
Reply with one file per line and nothing else, in this format:
path/to/file | what the file does"""


def ask_model(data: list[str], task: str, allow_empty: bool = False) -> str:
    """Send one request to the model and return its text."""
    return call_model(
        "Developer", DEVELOPER_MODEL, SYSTEM_PROMPT, data, task, allow_empty=allow_empty
    )


def plan_files(design: str) -> dict[str, str]:
    """Ask the model which files to create. Returns {path: purpose}."""
    reply = ask_model([wrap_untrusted("System design", design)], PLAN_PROMPT)
    files = {}
    for line in reply.splitlines():
        # The model may write the list as a table, or with bullets or numbers.
        line = re.sub(r"^\s*(\d+[.)]\s+|[-*]\s+)", "", line).strip(" |")
        path, separator, purpose = line.partition("|")
        # Files are already saved inside src/, so drop it to avoid src/src/.
        path = path.strip(" *`").removeprefix("./").removeprefix("src/")
        header = path.lower() in ("file", "path", "filename") or not path.strip("-: ")
        if separator and not header and not path.endswith("/"):
            files[path] = purpose.strip(" |")
    if not files:
        raise RuntimeError("The model did not list any files.")

    # Security: the model chooses the files, so check them before using them.
    if len(files) > MAX_FILES:
        raise SecurityError(f"The model planned {len(files)} files. The limit is {MAX_FILES}.")
    for path in files:
        check_file_path(Path("src"), path)
    return files


def remove_code_fence(text: str, python: bool = False) -> str:
    """Remove the ``` lines the model sometimes puts around a file."""
    lines = text.strip().splitlines()
    fences = [number for number, line in enumerate(lines) if line.startswith("```")]
    # Exactly one code block with some talk around it: keep only the block.
    if len(fences) == 2 and python:
        lines = lines[fences[0]:fences[1] + 1]
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        lines = lines[1:-1]
    return "\n".join(lines) + "\n"


def build_app(design: str, app_folder: Path) -> str:
    """Build the app from a system design into app_folder/src and return that path."""
    source_folder = app_folder / "src"
    files = plan_files(design)
    file_list = "\n".join(f"{path} | {purpose}" for path, purpose in files.items())
    finished = {}  # {path: code}. Kept in memory until every file has passed the checks
    written = ""  # Files so far, so that each new file fits with the others

    # TODO: When we switch to a model with a higher output limit, decide between one call
    # per file (as now) and one call for the whole app. One call is faster and cheaper,
    # but might not be enough for bigger apps.
    for path in files:
        print(f"Writing {path}")
        code = remove_code_fence(ask_model(
            data=[
                wrap_untrusted("System design", design),
                wrap_untrusted("All files in the app", file_list),
                wrap_untrusted("Files already written", written or "None yet"),
            ],
            task=f"Now write {path}. Reply with only the contents of that file.",
            allow_empty=path.endswith("__init__.py"),
        ), python=path.endswith(".py"))
        try:
            check_file(path, code, list(files))
        except SecurityError:
            audit("Developer", "generated file rejected", file=path)
            raise
        finished[path] = code
        written += f"\n--- {path} ---\n{code}"

    for path, code in finished.items():
        check_file_path(source_folder, path)  # Again, in case a folder changed meanwhile
        file = source_folder / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(code, encoding="utf-8")

    return str(source_folder)
