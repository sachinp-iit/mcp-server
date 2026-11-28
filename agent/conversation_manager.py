"""Manage conversation history and state for the Agent."""

from collections import defaultdict

from langchain_core.messages import BaseMessage


class ConversationManager:
    """Maintain message history for multiple Agent conversations."""

    def __init__(self, max_messages: int = 50) -> None:
        if max_messages < 1:
            raise ValueError("max_messages must be at least 1.")

        # Store messages separately for each conversation ID.
        self._conversations: dict[str, list[BaseMessage]] = defaultdict(list)
        self.max_messages = max_messages

    def get_messages(self, conversation_id: str) -> list[BaseMessage]:
        """Return a copy of the conversation history."""

        if not conversation_id:
            raise ValueError("conversation_id cannot be empty.")

        # Return a copy to prevent external modification of stored history.
        return list(self._conversations[conversation_id])

    def add_message(
        self,
        conversation_id: str,
        message: BaseMessage,
    ) -> None:
        """Append a message and enforce the configured history limit."""

        if not conversation_id:
            raise ValueError("conversation_id cannot be empty.")

        if not isinstance(message, BaseMessage):
            raise TypeError("message must be a LangChain BaseMessage.")

        history = self._conversations[conversation_id]
        history.append(message)

        # Retain only the most recent messages.
        if len(history) > self.max_messages:
            self._conversations[conversation_id] = history[-self.max_messages :]

    def add_messages(
        self,
        conversation_id: str,
        messages: list[BaseMessage],
    ) -> None:
        """Append multiple messages to a conversation."""

        for message in messages:
            self.add_message(conversation_id, message)

    def clear_conversation(self, conversation_id: str) -> None:
        """Remove the history for a specific conversation."""

        self._conversations.pop(conversation_id, None)

    def clear_all(self) -> None:
        """Remove all stored conversation histories."""

        self._conversations.clear()
