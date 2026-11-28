"""Test RAG connectivity across all four supported protocols."""

import env_loader  # noqa: F401

import argparse
import asyncio

from agent.mcp_client import MCPClient
from agent.mcp_sse_client import MCPSSEClient
from agent.mcp_streamable_http_client import MCPStreamableHTTPClient
from agent.rest_client import RESTClient


async def discover_tools(client, protocol: str) -> None:
    """Discover RAG tools using the selected transport protocol."""

    if protocol == "rest":
        # REST client does not require a persistent connection.
        tools = await client.list_tools()
        print(f"\n{protocol.upper()} discovered tools:")

        for tool in tools:
            print(f"- {tool['name']}: {tool['description']}")

        return

    # Connect to the MCP server using the selected transport protocol.
    async with client as connection:
        tools = await connection.list_tools()

        print(f"\n{protocol.upper()} discovered tools:")

        for tool in tools:
            print(f"- {tool.name}: {tool.description}")


async def main(protocol: str) -> None:
    """Select the client and discover its available tools."""

    if protocol == "stdio":
        client = MCPClient()
    elif protocol == "sse":
        client = MCPSSEClient()
    elif protocol == "streamable_http":
        client = MCPStreamableHTTPClient()
    else:
        client = RESTClient()

    await discover_tools(client, protocol)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Discover RAG tools through available protocols."
    )

    parser.add_argument(
        "--protocol",
        choices=["stdio", "sse", "streamable_http", "rest"],
        required=True,
    )

    args = parser.parse_args()
    asyncio.run(main(args.protocol))