from pathlib import Path

import boto3
from botocore.config import Config

from secureagentops.agents.config import DEVELOPER_MODEL

SYSTEM_PROMPT = """You are the Developer Agent in a software factory.
Build the application exactly as the system design describes.
Do not add features, files or tools that are not in the design.
Keep the code simple and readable.
Write complete code with no placeholders. Never include real passwords or API keys."""

PLAN_PROMPT = """List every file needed to build this application.
Use the files and paths in the design's folder structure.
List files that others depend on first.
Reply with one file per line and nothing else, in this format:
path/to/file | what the file does"""


def ask_model(prompt: str) -> str:
    """Send one prompt to the model and return its text."""
    # Long files can take a while, so wait up to 5 minutes for a reply.
    client = boto3.client("bedrock-runtime", config=Config(read_timeout=300))
    response = client.converse(
        modelId=DEVELOPER_MODEL,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 16000},
    )
    if response["stopReason"] == "max_tokens":
        raise RuntimeError("The model's reply was cut off because it was too long.")

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block).strip()


def plan_files(design: str) -> dict[str, str]:
    """Ask the model which files to create. Returns {path: purpose}."""
    reply = ask_model(f"System design:\n{design}\n\n{PLAN_PROMPT}")
    files = {}
    for line in reply.splitlines():
        path, separator, purpose = line.partition("|")
        path = path.strip(" -*`")
        if separator and path and not path.endswith("/"):
            files[path] = purpose.strip()
    if not files:
        raise RuntimeError("The model did not list any files.")
    return files


def remove_code_fence(text: str) -> str:
    """Remove the ``` lines the model sometimes puts around a file."""
    lines = text.splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
        lines = lines[1:-1]
    return "\n".join(lines) + "\n"


def build_app(design: str, app_folder: Path) -> str:
    """Build the app from a system design into app_folder/src and return that path."""
    source_folder = app_folder / "src"
    files = plan_files(design)

    # Security: the model chooses the paths, so never let one leave src/.
    for path in files:
        if not (source_folder / path).resolve().is_relative_to(source_folder.resolve()):
            raise ValueError(f"Unsafe file path from the model: {path}")

    file_list = "\n".join(f"{path} | {purpose}" for path, purpose in files.items())
    written = ""  # Files so far, so that each new file fits with the others

    # TODO: When we switch to a model with a higher output limit, decide between one call
    # per file (as now) and one call for the whole app. One call is faster and cheaper,
    # but might not be enough for bigger apps.
    for path, purpose in files.items():
        print(f"Writing {path}")
        code = remove_code_fence(ask_model(
            f"System design:\n{design}\n\n"
            f"All files in the app:\n{file_list}\n\n"
            f"Files already written:\n{written or 'None yet'}\n\n"
            f"Now write {path} ({purpose}). Reply with only the contents of that file."
        ))
        file = source_folder / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(code, encoding="utf-8")
        written += f"\n--- {path} ---\n{code}"

    return str(source_folder)
