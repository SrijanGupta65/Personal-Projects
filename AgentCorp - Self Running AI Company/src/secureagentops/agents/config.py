# TODO: Set this to False when we are ready for real ideas.
TESTING_MODE = True  # True: simple ideas only, and the Researcher accepts them

# Change the model an agent uses here.
# TODO: Once all agents and the workflow work, switch to stronger models (e.g. openai.gpt-oss-120b-1:0).
IDEA_GENERATOR_MODEL = "openai.gpt-oss-20b-1:0"

# TODO: Upgrade to a model with built-in web search so this agent can research online.
RESEARCHER_MODEL = "openai.gpt-oss-20b-1:0"

SYSTEM_DESIGNER_MODEL = "openai.gpt-oss-20b-1:0"

DEVELOPER_MODEL = "openai.gpt-oss-20b-1:0"

TESTER_MODEL = "openai.gpt-oss-20b-1:0"
