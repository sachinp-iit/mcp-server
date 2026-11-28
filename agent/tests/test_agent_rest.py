"""End-to-end Agent orchestration test using REST."""

import asyncio
import logging
import sys
from pathlib import Path

# Resolve the project root and make its modules importable.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables before initializing the Agent.
import env_loader  # noqa: E402, F401

from agent.agent import Agent  # noqa: E402


def configure_logging() -> None:
    """Configure logs for observing Agent orchestration."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


async def main() -> None:
    """Run the complete Agent workflow over REST."""
    agent = Agent(protocol="rest")

    question = "Summarize the main topics discussed in the transcripts."

    logging.info("Starting REST Agent test")
    logging.info("Question: %s", question)

    response = await agent.run(question)

    print("\n=========== REST AGENT RESPONSE ===========\n")
    print(response)
    print("\n===========================================\n")

    logging.info("REST Agent test completed")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(main())
    
# Terminal 1 : uv run uvicorn api:app --host 127.0.0.1 --port 9001 --reload
# Terminal 2 : uv run python agent/tests/test_agent_rest.py