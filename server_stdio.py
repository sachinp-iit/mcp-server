"""STDIO entry point for the transcript RAG MCP Server."""

from mcp.server.fastmcp import FastMCP

from tools import rag

# Create a dedicated MCP server for transcript RAG operations.
mcp = FastMCP("transcript-rag-server")

# Register only the RAG tools:
# - ingest_transcript_files
# - ask_transcripts

rag.register(mcp)

if __name__ == "__main__":
    # Expose the server over STDIO for native MCP client connections.
    mcp.run(transport="stdio")
