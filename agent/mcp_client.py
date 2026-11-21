"""Native MCP STDIO client for the RAG Agent"""

import sys
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Resolve the project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]


class MCPClient:
    """Manage the connection to the local RAG MCP Server."""

    def __init__(self) -> None:
        self.session: ClientSession | None = None
        self._exit_stack = AsyncExitStack()

        # Launch the server using the Python environment as the Agent.
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(PROJECT_ROOT / "server_stdio.py")],
            cwd=str(PROJECT_ROOT),
        )

    async def __aenter__(self):
        """Start the MCP server and initialize the client session."""

        # Start the STDIO transport and retain its read/write streams.
        read_stream, write_stream = await self._exit_stack.enter_async_context(
            stdio_client(self.server_params)
        )

        # Establish the MCP client session.
        self.session = await self._exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )

        # Complete the MCP initialization.
        await self.session.initialize()

        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        """Close the session and stop the child server process."""

        self.session = None
        await self._exit_stack.aclose()

    async def list_tools(self):
        """Discover tools exposed by the connected RAG MCP Server."""

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        result = await self.session.list_tools()

        return result.tools

    async def call_tool(self, name: str, arguments: dict):
        """Execute a discovered MCP tool by name."""

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        return await self.session.call_tool(name, arguments)
