"""MCP SSE client adapter for the RAG Agent."""

from contextlib import AsyncExitStack

from mcp import ClientSession
from mcp.client.sse import sse_client


class MCPSSEClient:
    """Connect to and execute tools on the RAG MCP SSE server."""

    def __init__(self, server_url: str = "http://127.0.0.1:9002/sse"):
        self.server_url = server_url
        self.session: ClientSession | None = None
        self._exit_stack = AsyncExitStack()

    async def __aenter__(self):
        """Open SSE connection and initialize the MCP session."""

        # Start the SSE transport and retain its read/write streams.
        read_stream, write_stream = await self._exit_stack.enter_async_context(
            sse_client(self.server_url)
        )

        # Establish the MCP client session.
        self.session = await self._exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )

        # Complete the MCP initialization.
        await self.session.initialize()

        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        """Close the MCP session and SSE connection."""

        self.session = None
        await self._exit_stack.aclose()

    async def list_tools(self):
        """Discover tools exposed by the connected RAG MCP SSE Server."""

        if self.session is None:
            raise RuntimeError("MCP SSE client is not connected.")

        result = await self.session.list_tools()

        return result.tools

    async def call_tool(self, name: str, arguments: dict):
        """Execute a tool on the SSE Server."""

        if self.session is None:
            raise RuntimeError("MCP SSE client is not connected.")

        return await self.session.call_tool(name, arguments)
