"""Test for all three RAG connectivity protocols."""

import argparse
import asyncio

from agent.mcp_client import MCPClient
from agent.mcp_sse_client import MCPSSEClient
from agent.rest_client import RESTClient


async def discover_tools(client, protocol: str) -> None:
    """Discover RAG tools and execute a sample question."""

    if protocol == "rest":
        # REST client does not require persistent connection.
        tools = await client.list_tools()
        print(f"\n{protocol.upper()} discovered tools:")

        for tool in tools:
            print(f"- {tool['name']}: {tool['description']}")

        return

    # Connect to the MCP server using the selected transport protocol.
    async with client as connection:
        # Discover tools without executing any of them.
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
    else:
        client = RESTClient()

    await discover_tools(client, protocol)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Discover RAG tools thorugh available protocols."
    )

    parser.add_argument("--protocol", choices=["stdio", "sse", "rest"], required=True)

    args = parser.parse_args()
    asyncio.run(main(args.protocol))
