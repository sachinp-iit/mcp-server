"""End-to-end Agent orchestration test using MCP STDIO."""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agent.agent import Agent


def configure_logging() -> None:
    """Configure logs for observing Agent orchestration."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


async def main() -> None:
    """Run the complete Agent workflow over STDIO."""
    agent = Agent(protocol="stdio")

    question = "Summarize the main topics discussed in the transcripts."

    logging.info("Starting STDIO Agent test")
    logging.info("Question: %s", question)

    response = await agent.run(question)

    print("\n========== STDIO AGENT RESPONSE ==========\n")
    print(response)
    print("\n==========================================\n")

    logging.info("STDIO Agent test completed")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(main())
    
    
# uv run python agent/tests/test_agent_stdio.py