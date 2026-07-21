"""
main.py
=======
CLI entry point demonstrating the Multi-Provider AI Chatbot Framework,
wired up with LangChain + LangGraph.

Architecture:
  * ProviderManager (provider_manager.py) still does 100% of the real work:
    failover, retries, circuit breaking, statistics. Nothing about that
    changes here.
  * We wrap `provider_manager.invoke` as a LangChain `RunnableLambda` so it
    can be composed like any other LangChain component.
  * We build a single-node LangGraph `StateGraph` around that runnable.
    The graph's state holds the running message history as LangChain
    `BaseMessage` objects, using LangGraph's built-in `add_messages`
    reducer, and a `MemorySaver` checkpointer gives us persistent,
    thread-scoped conversation memory for free (no manual history list).
  * Streaming still goes through `provider_manager.stream()` directly and
    is surfaced to the caller via LangGraph's custom stream mode
    (`get_stream_writer`), so token-by-token output still works end to end.

Usage:
    python main.py                     Interactive chat loop
    python main.py --stream            Interactive chat loop using streaming
    python main.py --stats             Print provider statistics and exit
    python main.py --health            Print health report and exit
    python main.py --message "hi"      Send a single message and exit
"""

from __future__ import annotations

import argparse
import sys
from typing import Annotated, Any, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.runnables import Runnable, RunnableConfig, RunnableLambda
from langgraph.checkpoint.memory import MemorySaver
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
import os
from dotenv import load_dotenv
from exceptions import AllProvidersFailedError
from logger import get_logger
from provider_manager import ProviderManager, build_default_manager
from langgraph.checkpoint.postgres import PostgresSaver

load_dotenv()  # Load environment variables from .env file

logger = get_logger("main")


def _get_checkpointer():
    """Attempt PostgreSQL checkpointer connection; fall back to in-memory MemorySaver if unavailable."""
    db_uri = os.getenv("POSTGRES_DB_URI", os.getenv("DB_URI", ""))
    if db_uri and db_uri != "DB_URI":
        try:
            import psycopg
            conn = psycopg.connect(db_uri, autocommit=True)
            checkpointer = PostgresSaver(conn)
            checkpointer.setup()
            return checkpointer
        except Exception as exc:
            logger.warning("PostgreSQL checkpointer unavailable (%s). Falling back to MemorySaver.", exc)
    return MemorySaver()

# Map LangChain message types <-> the plain role/content dicts every
# provider in this framework expects.
_LC_TYPE_TO_ROLE = {"human": "user", "ai": "assistant", "system": "system"}


def to_provider_messages(messages: list[BaseMessage]) -> list[dict]:
    """Convert LangChain BaseMessage objects into the {"role", "content"}
    dict format that ProviderManager.invoke()/stream() expect."""
    converted = []
    for msg in messages:
        # Convert LangChain's message type into the provider role expected
        # by the unified provider interface.
        role = _LC_TYPE_TO_ROLE.get(msg.type, "user")
        converted.append({"role": role, "content": msg.content})
    return converted


def make_chat_runnable(manager: ProviderManager) -> Runnable:
    """Wrap ProviderManager.invoke as a LangChain Runnable so it can be
    composed inside chains / graphs like any other LangChain component."""

    def _invoke(messages: list[dict]) -> str:
        return manager.invoke(messages)

    # Attach a run name for better tracing and log output inside the graph.
    return RunnableLambda(_invoke).with_config({"run_name": "provider_manager_invoke"})


class ChatState(TypedDict):
    """LangGraph state: the full running conversation. `add_messages` is
    LangGraph's built-in reducer -- new messages returned by a node are
    appended to (rather than replacing) the existing list automatically."""

    messages: Annotated[list[BaseMessage], add_messages]


def build_chat_graph(manager: ProviderManager):
    """Build a single-node LangGraph graph around the ProviderManager-backed
    Runnable, with a PostgresSaver checkpointer for persistent memory."""

    chat_runnable = make_chat_runnable(manager)

    def chat_node(state: ChatState, config: RunnableConfig) -> dict:
        provider_messages = to_provider_messages(state["messages"])
        configurable = config.get("configurable", {}) if config else {}
        stream_enabled = bool(configurable.get("stream_enabled", False))

        if stream_enabled:
            # Stream mode: deliver live token chunks from the provider
            # through the graph's custom stream writer.
            writer = get_stream_writer()
            chunks: list[str] = []

            for chunk in manager.stream(provider_messages):
                chunks.append(chunk)      # <-- Missing
                writer(chunk)

            text = "".join(chunks)
        else:
            # Standard mode: invoke ProviderManager.invoke() and wait for the
            # full response before returning it to the graph.
            text = chat_runnable.invoke(provider_messages)
        return {"messages": [AIMessage(content=text)]}

    builder = StateGraph(ChatState)
    builder.add_node("chat", chat_node)
    builder.add_edge(START, "chat")
    builder.add_edge("chat", END)

    # Checkpointer (PostgreSQL if DB_URI is set, else MemorySaver)
    checkpointer = _get_checkpointer()

    return builder.compile(checkpointer=checkpointer)


def run_single_message(graph, message: str, stream: bool) -> None:
    """Send a one-off message through the graph and print the assistant reply."""
    config: RunnableConfig = {"configurable": {"thread_id": "single-shot", "stream_enabled": stream}}
    try:
        if stream:
            for chunk in graph.stream(
                {"messages": [HumanMessage(content=message)]},
                config=config,
                stream_mode="custom",
            ):
                print(chunk, end="", flush=True)
            print()
        else:
            result = graph.invoke({"messages": [HumanMessage(content=message)]}, config=config)
            print(result["messages"][-1].content)
    except AllProvidersFailedError as exc:
        logger.error("All providers failed: %s", exc)
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


def run_interactive(graph, stream: bool) -> None:
    """Start an interactive CLI loop for ongoing chat sessions."""
    print("Multi-Provider AI Chatbot (LangGraph-backed, type 'exit' to quit, 'stats'/'health' for reports)")
    thread_id = "cli-session"
    config: RunnableConfig = {"configurable": {"thread_id": thread_id, "stream_enabled": stream}}

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye.")
            break
        if user_input.lower() in ("stats", "health"):
            # Print the current conversation state for diagnostics.
            print(graph.get_state(config))
            continue

        try:
            if stream:
                print("Assistant: ", end="", flush=True)
                for chunk in graph.stream(
                    {"messages": [HumanMessage(content=user_input)]},
                    config=config,
                    stream_mode="custom",
                ):
                    print(chunk, end="", flush=True)
                print()
            else:
                result = graph.invoke({"messages": [HumanMessage(content=user_input)]}, config=config)
                print(f"Assistant: {result['messages'][-1].content}")
        except AllProvidersFailedError as exc:
            logger.error("All providers failed: %s", exc)
            print(f"Assistant: (error) all providers are currently unavailable: {exc}")
            # Note: the failed human turn stays in the checkpointed history by
            # design (LangGraph's add_messages already appended it before the
            # node raised); we simply don't append a bogus AI reply for it.


def main() -> None:
    """Parse CLI args, initialize the manager and graph, then run chat."""
    parser = argparse.ArgumentParser(description="Multi-Provider AI Chatbot Framework (LangChain + LangGraph)")
    parser.add_argument("--message", type=str, default=None, help="Send a single message and exit")
    parser.add_argument("--stream", action="store_true", help="Use streaming responses")
    parser.add_argument("--stats", action="store_true", help="Print provider statistics and exit")
    parser.add_argument("--health", action="store_true", help="Print health report and exit")
    args = parser.parse_args()

    manager = build_default_manager()
    try:
        if args.stats or args.health:
            # Health/stats mode uses ProviderManager directly and skips the
            # Graph runtime path.
            print(manager.health_report())
            return

        graph = build_chat_graph(manager)

        if args.message:
            run_single_message(graph, args.message, args.stream)
            return

        run_interactive(graph, args.stream)
    finally:
        # Clean up the database connection and stop provider monitoring.
        conn.close()
        manager.shutdown()

if __name__ == "__main__":
    main()