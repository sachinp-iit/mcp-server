
"""MCP Streamable HTTP client adapter for the RAG Agent."""

from contextlib import AsyncExitStack

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


class MCPStreamableHTTPClient:
    """Connect to and execute tools on an MCP Streamable HTTP server."""

    def __init__(
        self,
        server_url: str = "http://127.0.0.1:8000/mcp",
    ) -> None:
        self.server_url = server_url
        self.session: ClientSession | None = None
        self._exit_stack = AsyncExitStack()

    async def __aenter__(self):
        """Open the Streamable HTTP connection and initialize the session."""

        read_stream, write_stream, _ = (
            await self._exit_stack.enter_async_context(
                streamablehttp_client(self.server_url)
            )
        )

        self.session = await self._exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )

        await self.session.initialize()

        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        """Close the MCP session and HTTP connection."""

        self.session = None
        await self._exit_stack.aclose()

    async def list_tools(self):
        """Discover tools exposed by the connected MCP server."""

        if self.session is None:
            raise RuntimeError(
                "MCP Streamable HTTP client is not connected."
            )

        result = await self.session.list_tools()
        return result.tools

    async def call_tool(self, name: str, arguments: dict):
        """Execute a tool on the connected MCP server."""

        if self.session is None:
            raise RuntimeError(
                "MCP Streamable HTTP client is not connected."
            )

        return await self.session.call_tool(name, arguments)
