"""Provide LLM interactions for the Agent using the existing OpenRouter setup."""

from collections.abc import Sequence
from typing import Any

from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI

from agent.tool_discovery import ToolDefinition
from rag.llm.openrouter import create_llm


class LLMProvider:
    """Handle model invocation and tool binding."""

    def __init__(self, llm: ChatOpenAI | None = None) -> None:
        # Reuse the existing cached OpenRouter LLM configuration.
        self.llm = llm or create_llm()

    @staticmethod
    def _build_tool_schema(
        tool: ToolDefinition,
    ) -> dict[str, Any]:
        """Convert a discovered tool into OpenAI function format."""

        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema
                or {
                    "type": "object",
                    "properties": {},
                },
            },
        }

    async def invoke(
        self,
        messages: Sequence[BaseMessage],
        tools: list[ToolDefinition] | None = None,
    ) -> BaseMessage:
        """Send conversation messages and available tools to the LLM."""

        # Without tools, invoke the model directly.
        if not tools:
            return await self.llm.ainvoke(list(messages))

        # Convert discovered tools into model-compatible schemas.
        tool_schemas = [self._build_tool_schema(tool) for tool in tools]

        # Bind tools for this invocation without changing the base LLM.
        llm_with_tools = self.llm.bind_tools(tool_schemas)

        # Return the model response to the Agent orchestrator.
        return await llm_with_tools.ainvoke(list(messages))
