# Build the MCP server (placeholder version)

Instructions for Claude Code. Read the whole document before you change anything, then follow the steps in order.

## Goal

Create one MCP server for AgentCorp. It lists two tools, `web_search` and `read_page`. Both are placeholders: agents can see them, but calling one gives a "not ready yet" error. The real tools come later.

## Rules

- Do only what the steps say. Do not add features, files or tools of your own.
- Do not connect to Tavily or any other search service. Do not add an API key or a search library.
- Do not change any agent, its prompt or `config.py`. Keep the "Temporary rule" if it is in the Researcher's prompt.
- Do not add access control or other security features yet.
- Keep the code simple and readable.
- If something is missing, unclear or does not match the code, stop and ask me.
- Do not commit or push. I will do that.

## Steps

Work in the AgentCorp project folder, the one that contains `pyproject.toml`.

1. Run `uv add "mcp[cli]"`. Check that it installed version 2 or later. If it did not, stop and tell me.
2. Create `src/secureagentops/mcp_server.py`.
3. Import `MCPServer` from `mcp.server`, and `ToolError` from `mcp.server.mcpserver.exceptions`. Do not use `FastMCP`. That was its name in version 1.
4. Create an `MCPServer` named `AgentCorp` in a variable called `mcp`.
5. Add the two tools from the table below. Put `@mcp.tool()` above each function, and include the type hints and docstring.
6. Add this comment above the tools:
   `# TODO: Connect these tools to Tavily. The key goes in .env as TAVILY_API_KEY.`
7. At the bottom, call `mcp.run()` inside `if __name__ == "__main__":`. Keep the default connection, which is stdio.
8. Do not use `print` in this file. Standard output carries the MCP messages.
9. Create `tests/test_mcp_server.py` with the tests listed below.
10. Run `uv run pytest`. Then tell me what you changed and show me the result.

## The two tools

| | `web_search` | `read_page` |
|---|---|---|
| Input | `query: str` | `url: str` |
| Return type | `list[dict[str, str]]` | `str` |
| Docstring | Search the web and return up to 5 sources, each with a title, url and short extract. | Open one web page and return its main text, to check what a source really says. |
| What it does now | Raises `ToolError("web_search is not ready yet")` | Raises `ToolError("read_page is not ready yet")` |

The tools must raise an error. They must not return an empty list, empty text or made-up results, because an agent would treat those as real.

## Tests

Import `Client` from `mcp` and pass it the `mcp` server object. This tests the server without starting a separate process. `Client` is async, so run it with `anyio.run`. `anyio` is installed with `mcp`.

- The server lists exactly two tools: `web_search` and `read_page`.
- Calling `web_search` gives a result where `is_error` is true and the text contains "web_search is not ready yet".
- Calling `read_page` gives a result where `is_error` is true and the text contains "read_page is not ready yet".

## Done when

- [ ] `uv run pytest` passes, including the tests that were there before.
- [ ] Only these files changed: `pyproject.toml`, `uv.lock`, `src/secureagentops/mcp_server.py` and `tests/test_mcp_server.py`.
- [ ] No agent file changed, and nothing contacts the internet when a tool is called.

I will also check it myself with `uv run mcp dev src/secureagentops/mcp_server.py`. That opens the MCP Inspector in a browser and needs Node.js. Do not run it for me, because it keeps running until it is stopped.
