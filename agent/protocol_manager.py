"""Manage protocol selection and client connections for the Agent."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from agent.mcp_client import MCPClient
from agent.mcp_sse_client import MCPSSEClient
from agent.rest_client import RESTClient

Protocol = Literal["stdio", "sse", "rest"]


class ProtocolManager:
    """Select and provide the appropriate protocol client."""

    def __init__(
        self,
        protocol: Protocol,
        sse_url: str = "http://127.0.0.1:8000/sse",
        rest_url: str = "http://127.0.0.1:9001",
        api_key: str | None = None,
    ) -> None:
        # Validate the requested communication protocol.
        if protocol not in ("stdio", "sse", "rest"):
            raise ValueError(
                f"Unsupported protocol: {protocol}. Choose stdio, sse, or rest."
            )

        self.protocol = protocol
        self.sse_url = sse_url
        self.rest_url = rest_url
        self.api_key = api_key

    @asynccontextmanager
    async def connect(self) -> AsyncIterator[object]:
        """Open the selected client and provide it to the caller."""

        # STDIO client manages its own asynchronous connection lifecycle.
        if self.protocol == "stdio":
            async with MCPClient() as client:
                yield client

        # SSE client manages its own asynchronous connection lifecycle.
        elif self.protocol == "sse":
            async with MCPSSEClient(server_url=self.sse_url) as client:
                yield client

        # REST uses HTTP requests and does not require a persistent connection.
        elif self.protocol == "rest":
            client = RESTClient(
                base_url=self.rest_url,
                api_key=self.api_key,
            )
            yield client
