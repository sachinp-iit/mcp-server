
"""Streamable HTTP entry point for the transcript RAG MCP Server."""

from mcp.server.fastmcp import FastMCP

from tools import rag

# Create the MCP server on a dedicated port.
mcp = FastMCP(
    name="transcript-rag-server",
    host="127.0.0.1",
    port=8001,
    streamable_http_path="/mcp",
)

# Register transcript ingestion and question-answering tools.
rag.register(mcp)


if __name__ == "__main__":
    # Expose the MCP server using Streamable HTTP.
    mcp.run(transport="streamable-http")
    
# Run : uv run python server_streamable_http.py