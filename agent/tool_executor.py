
"""Execute discovered tools with configuration-driven access control."""

from pathlib import Path
from typing import Any

import yaml

from agent.tool_discovery import ToolDefinition


class ToolExecutor:
    """Execute tools while enforcing configured access policies."""

    VALID_POLICIES = {"automatic", "explicit", "disabled"}

    def __init__(
        self,
        client: Any,
        policy_file: str | Path | None = None,
    ) -> None:
        self.client = client

        # Resolve the default configuration relative to the project root.
        project_root = Path(__file__).resolve().parents[1]
        self.policy_file = (
            Path(policy_file)
            if policy_file
            else project_root / "config" / "tools.yaml"
        )

        self._tools: dict[str, ToolDefinition] = {}
        self._policies: dict[str, str] = {}
        self._default_policy = "disabled"

        self._load_policies()

    def _load_policies(self) -> None:
        """Load and validate Agent access policies from YAML."""

        if not self.policy_file.is_file():
            raise FileNotFoundError(
                f"Tool policy configuration not found: {self.policy_file}"
            )

        with self.policy_file.open("r", encoding="utf-8") as file:
            config = yaml.safe_load(file) or {}

        agent_access = config.get("agent_access")

        if not isinstance(agent_access, dict):
            raise ValueError(
                "Missing or invalid 'agent_access' configuration."
            )

        default_policy = agent_access.get("default_policy", "disabled")

        if default_policy not in self.VALID_POLICIES:
            raise ValueError(
                f"Invalid default tool policy: {default_policy}"
            )

        policies = agent_access.get("policies", {})

        if not isinstance(policies, dict):
            raise ValueError("'agent_access.policies' must be a mapping.")

        validated_policies: dict[str, str] = {}

        for tool_name, metadata in policies.items():
            if not isinstance(metadata, dict):
                raise ValueError(
                    f"Invalid policy configuration for tool: {tool_name}"
                )

            access = metadata.get("access")

            if access not in self.VALID_POLICIES:
                raise ValueError(
                    f"Invalid access policy for tool '{tool_name}': {access}"
                )

            validated_policies[tool_name] = access

        self._default_policy = default_policy
        self._policies = validated_policies

    def register_tools(
        self,
        tools: list[ToolDefinition],
    ) -> None:
        """Register dynamically discovered tools."""

        self._tools = {
            tool.name: tool
            for tool in tools
        }

    def get_tool_policy(self, tool_name: str) -> str:
        """Return the configured policy for a discovered tool."""

        return self._policies.get(
            tool_name,
            self._default_policy,
        )

    def get_automatic_tools(self) -> list[ToolDefinition]:
        """Return tools permitted for normal LLM-driven conversations."""

        return [
            tool
            for tool in self._tools.values()
            if self.get_tool_policy(tool.name) == "automatic"
        ]

    def get_explicit_tools(self) -> list[ToolDefinition]:
        """Return tools requiring an explicit user operation."""

        return [
            tool
            for tool in self._tools.values()
            if self.get_tool_policy(tool.name) == "explicit"
        ]

    async def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        explicit_authorized: bool = False,
    ) -> Any:
        """Execute a tool only when its configured policy permits it."""

        tool = self._tools.get(tool_name)

        if tool is None:
            raise ValueError(f"Unknown tool: {tool_name}")

        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        policy = self.get_tool_policy(tool_name)

        if policy == "disabled":
            raise PermissionError(
                f"Execution denied: tool '{tool_name}' is disabled."
            )

        if policy == "explicit" and not explicit_authorized:
            raise PermissionError(
                f"Tool '{tool_name}' requires explicit authorization."
            )

        # Use the original protocol-specific name for client execution.
        result = await self.client.call_tool(
            tool.execution_name,
            arguments,
        )

        # Detect errors returned by native MCP clients.
        if getattr(result, "isError", False):
            raise RuntimeError(
                f"Tool execution failed: {tool_name}"
            )

        return result