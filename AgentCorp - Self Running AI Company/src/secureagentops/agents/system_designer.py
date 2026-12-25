import re
from pathlib import Path

import boto3

from secureagentops.agents.config import SYSTEM_DESIGNER_MODEL

SYSTEM_PROMPT = """You are the Systems Design Agent in a software factory.
Turn an approved software idea into a detailed system design that a developer can build from.
Do not write any application code.

Reply with one Markdown document only, using these sections:
# <Project name>: System Design
## Overview
## System Architecture (Mermaid flowchart of all the components)
## Workflow (table with columns: Stage, Component, Responsibility)
## Main User Flow (Mermaid sequenceDiagram)
## Component Specs (for each one: purpose, inputs, outputs, how to know it is done)
## Data Model (Mermaid erDiagram, then a short explanation)
## API Endpoints (table)
## Security
## Technologies Used
## Folder Structure (text tree)
## Build Order (numbered steps)

Diagram rules:
- Put each diagram in its own ```mermaid code block.
- In the flowchart, group related components with subgraph, label the arrows,
  and use classDef colors to show the different types of components.
- Use simple IDs and put flowchart labels in double quotes, like api["Backend API"].
- Write colors like this: classDef service fill:#dbeafe,stroke:#2563eb,color:#111827
- In the sequenceDiagram, spell each participant ID exactly the same way every time.
- In the erDiagram, write each attribute as "type name" only.
- Never put comments (// or %%) inside a diagram.

Keep the design small enough for one developer to build a first version.
Use as few services as possible and choose only one tool for each job.
Do not include code or shell commands."""


def design_path(design: str) -> Path:
    """Name the file after the project, like designs/migraine-predictor.md."""
    title = re.search(r"^# (.+)", design, re.MULTILINE)
    name = title.group(1).split(":")[0] if title else "system-design"
    name = re.sub(r"([a-z])([A-Z])", r"\1-\2", name)  # MyApp -> My-App
    name = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return Path("designs") / f"{name or 'system-design'}.md"


# TODO: Add the human go / no-go checkpoint before this agent runs.
def design_system(idea: str) -> str:
    """Write a system design for an idea, save it, and return the file path."""
    client = boto3.client("bedrock-runtime")
    response = client.converse(
        modelId=SYSTEM_DESIGNER_MODEL,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Design this idea:\n{idea}"}]}],
        inferenceConfig={"maxTokens": 16000},  # Leave room for a long document
    )
    if response["stopReason"] == "max_tokens":
        raise RuntimeError("The design was cut off because it was too long.")

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    design = "".join(block["text"] for block in blocks if "text" in block)

    path = design_path(design)
    path.parent.mkdir(exist_ok=True)
    path.write_text(design, encoding="utf-8")
    return str(path)
