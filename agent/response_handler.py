"""Normalize tool results and final responses for the Agent."""

import json
from typing import Any

from langchain_core.messages import BaseMessage


class ResponseHandler:
    """Format tool outputs and model responses consistently."""

    @staticmethod
    def format_tool_result(result: Any) -> str:
        """Convert MCP or REST tool results into readable text."""

        # REST clients typically return dictionaries or other JSON values.
        if isinstance(result, (dict, list)):
            return json.dumps(
                result,
                ensure_ascii=False,
                default=str,
            )

        # MCP CallToolResult may contain structured content.
        structured_content = getattr(
            result,
            "structuredContent",
            None,
        )

        if structured_content is not None:
            return json.dumps(
                structured_content,
                ensure_ascii=False,
                default=str,
            )

        # Extract text blocks from MCP tool results.
        content = getattr(result, "content", None)

        if content is not None:
            text_blocks = []

            for block in content:
                block_text = getattr(block, "text", None)

                if block_text is not None:
                    text_blocks.append(block_text)
                else:
                    text_blocks.append(str(block))

            return "\n".join(text_blocks)

        # Fallback for other result types.
        return str(result)

    @staticmethod
    def format_final_response(message: BaseMessage) -> str:
        """Extract readable content from the final LLM response."""

        content = message.content

        # Handle ordinary text responses.
        if isinstance(content, str):
            return content.strip()

        # Handle structured or multimodal message content.
        if isinstance(content, list):
            text_parts = []

            for item in content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))

            return "\n".join(part for part in text_parts if part).strip()

        return str(content).strip()
