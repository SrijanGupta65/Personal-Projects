import boto3

from secureagentops.agents.config import IDEA_GENERATOR_MODEL, TESTING_MODE

SYSTEM_PROMPT = """You are the Idea Generator Agent in a software factory.
Suggest one novel, realistic software idea based on current technologies.
Include: name, problem, solution, target users, and why it is novel."""

# Used instead of SYSTEM_PROMPT when TESTING_MODE is True in config.py.
TESTING_PROMPT = """You are the Idea Generator Agent in a software factory.
Suggest one very basic software idea that is easy to code.
It must be a small command-line program in Python that uses only the standard library.
It must need no more than three files, and no internet, database server, accounts or API keys.
Reply in under 100 words with only: name, problem, solution and target users."""


def generate_idea(topic: str) -> str:
    """Generate one software idea for the given topic."""
    client = boto3.client("bedrock-runtime")
    response = client.converse(
        modelId=IDEA_GENERATOR_MODEL,
        system=[{"text": TESTING_PROMPT if TESTING_MODE else SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": f"Topic: {topic}"}]}],
    )

    # The model may also return reasoning blocks, so keep only the text.
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block)
