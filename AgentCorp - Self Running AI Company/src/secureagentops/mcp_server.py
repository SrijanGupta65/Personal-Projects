"""The AgentCorp MCP server. Its tools are placeholders for now."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from secureagentops.security import SecurityError, check_url

mcp = MCPServer("AgentCorp")


# TODO: Connect these tools to Tavily. The key goes in .env as TAVILY_API_KEY.
@mcp.tool()
def web_search(query: str) -> list[dict[str, str]]:
    """Search the web and return up to 5 sources, each with a title, url and short extract."""
    raise ToolError("web_search is not ready yet")


@mcp.tool()
def read_page(url: str) -> str:
    """Open one web page and return its main text, to check what a source really says."""
    try:
        check_url(url)
    except SecurityError as error:
        raise ToolError(str(error)) from None
    raise ToolError("read_page is not ready yet")


if __name__ == "__main__":
    mcp.run()
