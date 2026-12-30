import anyio
from mcp import Client

from secureagentops.mcp_server import mcp


def call_tool(name, arguments):
    """Call one tool on the server, without starting a separate process."""

    async def run():
        async with Client(mcp) as client:
            return await client.call_tool(name, arguments)

    return anyio.run(run)


def test_lists_exactly_two_tools():
    async def run():
        async with Client(mcp) as client:
            return await client.list_tools()

    result = anyio.run(run)

    assert sorted(tool.name for tool in result.tools) == ["read_page", "web_search"]


def test_web_search_is_not_ready():
    result = call_tool("web_search", {"query": "python"})

    assert result.is_error
    assert "web_search is not ready yet" in result.content[0].text


def test_read_page_is_not_ready():
    result = call_tool("read_page", {"url": "https://example.com"})

    assert result.is_error
    assert "read_page is not ready yet" in result.content[0].text
