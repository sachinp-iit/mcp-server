"""Discover and normalize tools exposed by protocol clients."""

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ToolDefinition:
    """Common representation of a tool across all protocols."""

    name: str
    description: str
    input_schema: dict[str, Any]

    # Preserve the original client-side name for actual execution.
    execution_name: str


class ToolDiscovery:
    """Discover tools and convert them into a common representation."""

    @staticmethod
    def _normalize_name(name: str) -> str:
        """Remove FastAPI-generated suffixes from REST operation IDs."""

        # Example:
        # ask_transcripts_rag_ask_post -> ask_transcripts
        # ingest_transcript_files_rag_ingest_post -> ingest_transcript_files
        normalized = re.sub(
            r"_rag_(ask|ingest)_(get|post|put|patch|delete)$",
            "",
            name,
            flags=re.IGNORECASE,
        )

        return normalized

    @staticmethod
    def _get_attribute(tool: Any, attribute: str, default: Any = None) -> Any:
        """Read a field from either an MCP tool object or REST dictionary."""

        if isinstance(tool, dict):
            return tool.get(attribute, default)

        return getattr(tool, attribute, default)

    async def discover(self, client: Any) -> list[ToolDefinition]:
        """Retrieve and normalize tools from the connected client."""

        # Both MCP and REST clients expose an asynchronous list_tools method.
        discovered_tools = await client.list_tools()

        normalized_tools: list[ToolDefinition] = []
        registered_names: set[str] = set()

        for tool in discovered_tools:
            # Read the original name before normalization.
            execution_name = self._get_attribute(tool, "name")

            if not execution_name:
                continue

            normalized_name = self._normalize_name(execution_name)

            # Prevent ambiguous tool names from reaching the Agent.
            if normalized_name in registered_names:
                raise ValueError(f"Duplicate tool name discovered: {normalized_name}")

            description = self._get_attribute(
                tool,
                "description",
                "",
            )

            input_schema = self._get_attribute(
                tool,
                "inputSchema",
                {},
            )

            # Store both names:
            # normalized_name is used by the Agent and LLM.
            # execution_name is used by the protocol client.
            normalized_tools.append(
                ToolDefinition(
                    name=normalized_name,
                    description=description or "",
                    input_schema=input_schema or {},
                    execution_name=execution_name,
                )
            )

            registered_names.add(normalized_name)

        return normalized_tools
