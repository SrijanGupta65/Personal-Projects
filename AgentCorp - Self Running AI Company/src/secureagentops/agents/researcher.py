import boto3

from secureagentops.agents.config import RESEARCHER_MODEL

SYSTEM_PROMPT = """You are the Researcher Agent in a software factory.
Evaluate whether a software idea is worth pursuing.
Argue for the idea, then argue against it, then weigh both sides.
You cannot search online, so do not invent statistics, studies or sources.

Start your answer with "VERDICT: APPROVE" or "VERDICT: REJECT".
Then give the arguments for, the arguments against, and the reason for your verdict."""


def research_idea(idea: str) -> str:
    """Evaluate an idea and return an approve or reject verdict."""
    client = boto3.client("bedrock-runtime")
    response = client.converse(
        modelId=RESEARCHER_MODEL,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Evaluate this idea:\n{idea}"}]}],
    )

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block)
