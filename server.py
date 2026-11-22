"""MCP SSE entry point for the transcript RAG MCP Server."""

from mcp.server.fastmcp import FastMCP

from tools import rag

# Create the RAG MCP server.
mcp = FastMCP("transcript-rag-server")

# Register transcript ingestion and question-answering tools.
rag.register(mcp)

if __name__ == "__main__":
    # Expose the MCP server using Server-Sent Events (SSE)
    mcp.run(transport="sse")
