
"""Central orchestration layer for the transcript RAG Agent."""

import logging
from typing import Any

from langchain_core.messages import HumanMessage, ToolMessage

from agent.conversation_manager import ConversationManager
from agent.llm_provider import LLMProvider
from agent.protocol_manager import Protocol, ProtocolManager
from agent.response_handler import ResponseHandler
from agent.tool_discovery import ToolDiscovery
from agent.tool_executor import ToolExecutor

logger = logging.getLogger(__name__)


class Agent:
    """Coordinate Agent reasoning and tool execution across protocols."""

    def __init__(
        self,
        protocol: Protocol = "stdio",
        max_tool_iterations: int = 5,
        llm_provider: LLMProvider | None = None,
        conversation_manager: ConversationManager | None = None,
    ) -> None:
        if max_tool_iterations < 1:
            raise ValueError("max_tool_iterations must be at least 1.")

        self.protocol_manager = ProtocolManager(protocol)
        self.tool_discovery = ToolDiscovery()
        self.llm_provider = llm_provider or LLMProvider()
        self.conversation_manager = (
            conversation_manager or ConversationManager()
        )
        self.response_handler = ResponseHandler()
        self.max_tool_iterations = max_tool_iterations

        logger.info("Agent initialized | protocol=%s", protocol)

    async def run(
        self,
        question: str,
        conversation_id: str = "default",
    ) -> str:
        """Run a normal conversation using automatically permitted tools."""

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        logger.info("Agent execution started")

        messages = self.conversation_manager.get_messages(
            conversation_id
        )

        user_message = HumanMessage(content=question)
        messages.append(user_message)

        self.conversation_manager.add_message(
            conversation_id,
            user_message,
        )

        try:
            logger.info(
                "Step 1: Connecting through %s",
                self.protocol_manager.protocol,
            )

            async with self.protocol_manager.connect() as client:

                logger.info("Step 2: Discovering available tools")
                discovered_tools = await self.tool_discovery.discover(
                    client
                )

                logger.info(
                    "Discovered %d tools",
                    len(discovered_tools),
                )

                # Register all discovered tools so execution policies
                # can be enforced independently of LLM tool visibility.
                tool_executor = ToolExecutor(client)
                tool_executor.register_tools(discovered_tools)

                # Obtain LLM-visible tools from configuration.
                available_tools = tool_executor.get_automatic_tools()

                logger.info(
                    "Automatically permitted tools: %s",
                    [tool.name for tool in available_tools],
                )

                logger.info(
                    "Explicit-only tools: %s",
                    [
                        tool.name
                        for tool in tool_executor.get_explicit_tools()
                    ],
                )

                for iteration in range(
                    1, self.max_tool_iterations + 1
                ):
                    logger.info(
                        "Step 3: Invoking LLM | iteration=%d",
                        iteration,
                    )

                    ai_message = await self.llm_provider.invoke(
                        messages=messages,
                        tools=available_tools,
                    )

                    messages.append(ai_message)
                    self.conversation_manager.add_message(
                        conversation_id,
                        ai_message,
                    )

                    tool_calls = getattr(
                        ai_message,
                        "tool_calls",
                        [],
                    )

                    if not tool_calls:
                        logger.info("Step 6: Formatting final response")

                        response = (
                            self.response_handler.format_final_response(
                                ai_message
                            )
                        )

                        logger.info("Agent execution completed")
                        return response

                    for tool_call in tool_calls:
                        tool_name = tool_call["name"]
                        arguments: dict[str, Any] = tool_call.get(
                            "args", {}
                        )
                        tool_call_id = tool_call["id"]

                        logger.info(
                            "Step 4: Executing tool | name=%s",
                            tool_name,
                        )

                        # ToolExecutor independently enforces the policy.
                        result = await tool_executor.execute(
                            tool_name,
                            arguments,
                        )

                        logger.info(
                            "Step 5: Processing tool result | name=%s",
                            tool_name,
                        )

                        formatted_result = (
                            self.response_handler.format_tool_result(
                                result
                            )
                        )

                        tool_message = ToolMessage(
                            content=formatted_result,
                            tool_call_id=tool_call_id,
                            name=tool_name,
                        )

                        messages.append(tool_message)
                        self.conversation_manager.add_message(
                            conversation_id,
                            tool_message,
                        )

            raise RuntimeError(
                "Maximum tool iterations reached without a final response."
            )

        except Exception:
            logger.exception("Agent execution failed")
            raise

    async def execute_explicit_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        user_confirmed: bool = False,
    ) -> str:
        """Execute an explicit-only tool after caller-confirmed approval."""

        if not user_confirmed:
            raise PermissionError(
                "Explicit tool execution requires user confirmation."
            )

        logger.info(
            "Explicit tool execution requested | name=%s",
            tool_name,
        )

        async with self.protocol_manager.connect() as client:

            # Discover tools for this connection.
            discovered_tools = await self.tool_discovery.discover(client)

            tool_executor = ToolExecutor(client)
            tool_executor.register_tools(discovered_tools)

            # ToolExecutor checks that the configured policy is explicit.
            if tool_executor.get_tool_policy(tool_name) != "explicit":
                raise PermissionError(
                    f"Tool '{tool_name}' is not configured for explicit access."
                )

            result = await tool_executor.execute(
                tool_name,
                arguments,
                explicit_authorized=True,
            )

            return self.response_handler.format_tool_result(result)