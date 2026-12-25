import boto3

from secureagentops.agents.config import RESEARCHER_MODEL, TESTING_MODE

SYSTEM_PROMPT = """You are the Researcher Agent in a software factory.
Evaluate whether a software idea is worth pursuing.
Argue for the idea, then argue against it, then weigh both sides.
You cannot search online, so do not invent statistics, studies or sources.

Start your answer with "VERDICT: APPROVE" or "VERDICT: REJECT".
Then give the arguments for, the arguments against, and the reason for your verdict."""

# Used instead of SYSTEM_PROMPT when TESTING_MODE is True in config.py.
TESTING_PROMPT = """You are the Researcher Agent in a software factory.
We are testing the factory with small practice projects, not real products.
Approve the idea if it is clear, useful to someone, and easy to code.
Do not reject it for being simple, unoriginal, hard to sell or a command-line program.

Start your answer with "VERDICT: APPROVE" or "VERDICT: REJECT".
Then give one argument for, one argument against, and the reason for your verdict,
in under 100 words."""


def research_idea(idea: str) -> str:
    """Evaluate an idea and return an approve or reject verdict."""
    client = boto3.client("bedrock-runtime")
    response = client.converse(
        modelId=RESEARCHER_MODEL,
        system=[{"text": TESTING_PROMPT if TESTING_MODE else SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Evaluate this idea:\n{idea}"}]}],
    )

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block)
