
"""Manage protocol selection and client connections for the Agent."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from agent.mcp_client import MCPClient
from agent.mcp_sse_client import MCPSSEClient
from agent.mcp_streamable_http_client import MCPStreamableHTTPClient
from agent.rest_client import RESTClient

Protocol = Literal["stdio", "sse", "streamable_http", "rest"]


class ProtocolManager:
    """Select and provide the appropriate protocol client."""

    def __init__(
        self,
        protocol: Protocol,
        sse_url: str = "http://127.0.0.1:8000/sse",
        streamable_http_url: str = "http://127.0.0.1:8001/mcp",
        rest_url: str = "http://127.0.0.1:9001",
        api_key: str | None = None,
    ) -> None:
        supported_protocols = (
            "stdio",
            "sse",
            "streamable_http",
            "rest",
        )

        if protocol not in supported_protocols:
            raise ValueError(
                f"Unsupported protocol: {protocol}. "
                f"Choose from {', '.join(supported_protocols)}."
            )

        self.protocol = protocol
        self.sse_url = sse_url
        self.streamable_http_url = streamable_http_url
        self.rest_url = rest_url
        self.api_key = api_key

    @asynccontextmanager
    async def connect(self) -> AsyncIterator[object]:
        """Open the selected client and provide it to the caller."""

        if self.protocol == "stdio":
            async with MCPClient() as client:
                yield client

        elif self.protocol == "sse":
            async with MCPSSEClient(
                server_url=self.sse_url
            ) as client:
                yield client

        elif self.protocol == "streamable_http":
            async with MCPStreamableHTTPClient(
                server_url=self.streamable_http_url
            ) as client:
                yield client

        elif self.protocol == "rest":
            client = RESTClient(
                base_url=self.rest_url,
                api_key=self.api_key,
            )
            yield client
