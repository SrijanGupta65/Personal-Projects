import boto3

from secureagentops.agents.config import IDEA_GENERATOR_MODEL

SYSTEM_PROMPT = """You are the Idea Generator Agent in a software factory.
Suggest one novel, realistic software idea based on current technologies.
Include: name, problem, solution, target users, and why it is novel."""


def generate_idea(topic: str) -> str:
    """Generate one software idea for the given topic."""
    client = boto3.client("bedrock-runtime")
    response = client.converse(
        modelId=IDEA_GENERATOR_MODEL,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Topic: {topic}"}]}],
    )

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block)
