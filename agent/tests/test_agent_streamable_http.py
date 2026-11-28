
"""End-to-end Agent orchestration test using Streamable HTTP."""

import asyncio
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from agent.agent import Agent  # noqa: E402


async def main() -> None:
    """Run an end-to-end Agent test using Streamable HTTP."""

    logger = logging.getLogger(__name__)

    logger.info("Starting Streamable HTTP Agent test")

    question = "Summarize the main topics discussed in the transcripts."

    logger.info("Question: %s", question)

    agent = Agent(protocol="streamable_http")

    response = await agent.run(
        question=question,
        conversation_id="streamable-http-test",
    )

    logger.info("Agent response:\n%s", response)
    logger.info("Streamable HTTP Agent test completed successfully")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )

    asyncio.run(main())

# Terminal 1 : uv run python server_streamable_http.py
# Terminal 2 : uv run python agent/tests/test_agent_streamable_http.py