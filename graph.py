"""
graph.py
========

Production-ready LangGraph wrapper for the Multi-Provider AI Framework.

Responsibilities
----------------
1. Build a LangGraph StateGraph.
2. Persist conversation memory in PostgreSQL.
3. Delegate ALL LLM work to ProviderManager.
4. Support streaming.
5. Support thread-based conversations.
6. Keep ProviderManager completely unchanged.

Compatible with:

- LangGraph 1.2.x
- langgraph-checkpoint-postgres 3.x
- psycopg 3.x
"""

from __future__ import annotations

from typing import (
    Annotated,
    Generator,
    TypedDict,
)

import psycopg

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)

from langchain_core.runnables import (
    Runnable,
    RunnableConfig,
    RunnableLambda,
)

from langgraph.graph import (
    START,
    END,
    StateGraph,
)

from langgraph.graph.message import (
    add_messages,
)

from langgraph.config import (
    get_stream_writer,
)

from langgraph.checkpoint.postgres import (
    PostgresSaver,
)

from exceptions import (
    AllProvidersFailedError,
)

from provider_manager import (
    ProviderManager,
)

from logger import (
    get_logger,
)

###########################################################################
# Logger
###########################################################################

logger = get_logger("graph")

###########################################################################
# PostgreSQL Configuration
###########################################################################

DB_URI = (
    "postgresql://postgres:jaydeep123@localhost:5432/chatbot"
)

###########################################################################
# Persistent PostgreSQL Connection
###########################################################################

connection = psycopg.connect(
    DB_URI,
    autocommit=True,
)

###########################################################################
# LangChain message type -> provider role mapping
###########################################################################

ROLE_MAP = {

    "human": "user",

    "ai": "assistant",

    "system": "system",

}

###########################################################################
# Provider role -> LangChain message
###########################################################################

MESSAGE_CLASS = {

    "user": HumanMessage,

    "assistant": AIMessage,

    "system": SystemMessage,

}
###########################################################################
# LangGraph State
###########################################################################

class ChatState(TypedDict):
    """
    LangGraph conversation state.

    LangGraph automatically appends new messages because
    of the add_messages reducer.
    """

    messages: Annotated[
        list[BaseMessage],
        add_messages,
    ]


###########################################################################
# Message Conversion Helpers
###########################################################################

def to_provider_messages(
    messages: list[BaseMessage],
) -> list[dict]:
    """
    Convert LangChain messages into the format expected by
    ProviderManager.

    LangChain:
        HumanMessage("Hi")

    becomes

        {
            "role": "user",
            "content": "Hi"
        }
    """

    converted: list[dict] = []

    for message in messages:

        role = ROLE_MAP.get(
            message.type,
            "user",
        )

        converted.append(
            {
                "role": role,
                "content": str(message.content),
            }
        )

    return converted


###########################################################################

def to_langchain_message(
    role: str,
    content: str,
) -> BaseMessage:
    """
    Convert a provider message into a LangChain message.
    """

    message_class = MESSAGE_CLASS.get(
        role,
        HumanMessage,
    )

    return message_class(
        content=content,
    )


###########################################################################

def to_langchain_messages(
    provider_messages: list[dict],
) -> list[BaseMessage]:
    """
    Convert provider-format messages into LangChain messages.
    """

    result: list[BaseMessage] = []

    for message in provider_messages:

        result.append(

            to_langchain_message(

                role=message.get(
                    "role",
                    "user",
                ),

                content=message.get(
                    "content",
                    "",
                ),

            )

        )

    return result


###########################################################################
# Validation Helpers
###########################################################################

def validate_messages(
    messages: list[dict],
) -> None:
    """
    Validate provider messages before invoking
    ProviderManager.
    """

    if not messages:
        raise ValueError(
            "Conversation contains no messages."
        )

    for message in messages:

        if "role" not in message:
            raise ValueError(
                "Message missing role."
            )

        if "content" not in message:
            raise ValueError(
                "Message missing content."
            )


###########################################################################

def last_user_message(
    messages: list[BaseMessage],
) -> HumanMessage | None:
    """
    Return the most recent HumanMessage.
    """

    for message in reversed(messages):

        if isinstance(
            message,
            HumanMessage,
        ):
            return message

    return None


###########################################################################

def last_ai_message(
    messages: list[BaseMessage],
) -> AIMessage | None:
    """
    Return the most recent AIMessage.
    """

    for message in reversed(messages):

        if isinstance(
            message,
            AIMessage,
        ):
            return message

    return None
###########################################################################
# Provider Runnable
###########################################################################

def make_chat_runnable(
    manager: ProviderManager,
) -> Runnable:
    """
    Wrap ProviderManager.invoke() into a LangChain Runnable.
    """

    def _invoke(
        provider_messages: list[dict],
    ) -> str:

        validate_messages(
            provider_messages,
        )

        return manager.invoke(
            provider_messages,
        )

    return RunnableLambda(
        _invoke,
    ).with_config(
        {
            "run_name": "provider_manager",
        }
    )


###########################################################################
# Chat Node
###########################################################################

def build_chat_node(
    manager: ProviderManager,
):
    """
    Returns the LangGraph node that executes one assistant turn.

    Streaming and non-streaming are both handled here.
    """

    runnable = make_chat_runnable(
        manager,
    )

    def chat_node(
        state: ChatState,
        config: RunnableConfig,
    ) -> dict:

        messages = state["messages"]

        provider_messages = to_provider_messages(
            messages,
        )

        configurable = (
            config.get("configurable", {})
            if config
            else {}
        )

        stream_enabled = bool(
            configurable.get(
                "stream_enabled",
                False,
            )
        )

        ###################################################################
        # STREAM MODE
        ###################################################################

        if stream_enabled:

            writer = get_stream_writer()

            chunks: list[str] = []

            try:

                for chunk in manager.stream(
                    provider_messages,
                ):

                    chunks.append(chunk)

                    writer(chunk)

                text = "".join(chunks)

            except Exception as exc:

                logger.exception(
                    "Streaming provider failed.",
                )

                raise AllProvidersFailedError(
                    str(exc),
                ) from exc

        ###################################################################
        # NORMAL MODE
        ###################################################################

        else:

            try:

                text = runnable.invoke(
                    provider_messages,
                )

            except Exception as exc:

                logger.exception(
                    "Provider invocation failed.",
                )

                raise AllProvidersFailedError(
                    str(exc),
                ) from exc

        ###################################################################
        # Return assistant message
        ###################################################################

        return {

            "messages": [

                AIMessage(
                    content=text,
                )

            ]

        }

    return chat_node