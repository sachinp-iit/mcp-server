import argparse
import asyncio

from agent import MCPClient


async def main(question: str | None = None) -> None:
    """Connect to MCP Client, discover RAG tools, and optionally ask a query."""

    async with MCPClient() as client:
        """Discover tools dynamically from MCP Server."""
        tools = await client.list_tools()

        print("\nDiscovered MCP tools.")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")

        # Execute the question/query answering tool when a question is supplied.
        if question:
            available_tools = {tool.name for tool in tools}

            if "ask_transcripts" not in available_tools:
                raise RuntimeError("ask_transcripts is not exposed by the mcp server.")

            result = await client.call_tool("ask_transcripts", {"question": question})

            print("\nRAG response:")
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)

            if result.isError:
                raise RuntimeError("The MCP tool returned an error.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RAG MCP Client testing...")
    parser.add_argument(
        "--question", help="Optional question to send to the transcript RAG tool."
    )

    args = parser.parse_args()
    asyncio.run(main(args.question))
