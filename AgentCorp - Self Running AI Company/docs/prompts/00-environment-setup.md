# Prompt 00: Basic Project Setup

> **For Claude Code.** Read `CLAUDE.md` in this folder first.
>
> Keep this minimal: just a working Python project with the basic folders. Don't add security tooling, extra dependencies, Docker, CI, or any agent code. Those come later, when I ask for them.

This project lives in a subfolder of a larger repo: `Personal-Projects/AgentCorp - Self Running AI Company/`. Work inside that folder and don't rename it.

## Steps

1. Check that `python3`, `uv` and `git` are installed. If uv is missing, tell me the install command and wait.
2. Initialize the project with **uv**, pinned to **Python 3.12**, as a package named `secureagentops` with a `src/` layout.
3. Create the basic folders:
   ```
   src/secureagentops/__init__.py
   tests/
   ```
4. Add `pytest` as a dev dependency, plus one simple test in `tests/` that imports `secureagentops`, so we know the setup works.
5. Add a standard Python `.gitignore` (`.venv/`, `__pycache__/`, `.pytest_cache/`, `.DS_Store`).

## Done when

- `uv run pytest` passes.
- You give me a short recap of the files you created.
- Don't commit or push. I'll do that.
