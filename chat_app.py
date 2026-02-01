"""
Chainlit Chat Interface for SQL Support Bot

A web-based chat interface that wraps the multi-agent LangGraph system.
Features:
- Streaming responses from the agent
- Toggle to show/hide tool calls and agent routing
- Session-based conversation history
- Built-in "New Chat" button for resetting
- User feedback integration with LangSmith

Run with: chainlit run chat_app.py
"""

import os
import chainlit as cl
from langchain_core.messages import HumanMessage, AIMessage
from langsmith import traceable, Client as LangSmithClient
from langsmith.run_helpers import get_current_run_tree
from agent import graph, create_session_config

# Map Chainlit message_id -> trace_id for feedback linking
# In production, use Redis or a database
message_trace_mapping: dict[str, str] = {}


@cl.on_chat_start
async def start():
    """Initialize a new chat session."""
    # Initialize session state
    cl.user_session.set("message_history", [])
    cl.user_session.set("config", create_session_config())
    cl.user_session.set("show_details", False)

    # Add settings toggle for showing tool calls/routing
    settings = await cl.ChatSettings([
        cl.input_widget.Switch(
            id="show_details",
            label="Show tool calls & routing",
            initial=False
        )
    ]).send()

    # Send welcome message
    await cl.Message(
        content="Welcome to the Music Store Support Bot! I can help you with:\n"
                "- **Finding music**: Search for songs, albums, and artists\n"
                "- **Account information**: Look up customer profiles\n\n"
                "How can I help you today?"
    ).send()


@cl.on_settings_update
async def settings_update(settings):
    """Handle settings toggle changes."""
    cl.user_session.set("show_details", settings["show_details"])


@cl.on_message
async def main(message: cl.Message):
    """Process incoming user messages."""
    # Get session state
    history = cl.user_session.get("message_history")
    config = cl.user_session.get("config")
    show_details = cl.user_session.get("show_details")

    # Add user message to history
    history.append(HumanMessage(content=message.content))

    response_content = ""
    final_message = None

    # Stream through the graph
    async for output in graph.astream({"messages": history}, config=config):
        for node, state in output.items():
            if "messages" not in state:
                continue

            last_msg = state["messages"][-1]

            # Show intermediate steps if toggle enabled
            if show_details and node in ["general", "music", "customer", "tools"]:
                async with cl.Step(name=f"{node}") as step:
                    if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                        # Format tool calls nicely
                        tool_info = []
                        for tc in last_msg.tool_calls:
                            tool_info.append(f"**{tc['name']}**({tc['args']})")
                        step.output = "Tool calls:\n" + "\n".join(tool_info)
                    elif hasattr(last_msg, 'content') and last_msg.content:
                        # Show truncated content for tool results
                        content = last_msg.content
                        if len(content) > 500:
                            content = content[:500] + "..."
                        step.output = content

            # Capture final response content
            if hasattr(last_msg, 'content') and last_msg.content:
                # Only capture AI messages as final response (not tool messages)
                if isinstance(last_msg, AIMessage):
                    response_content = last_msg.content

            # Add all messages to history
            history.extend(state["messages"])

    # Send the final response
    if response_content:
        await cl.Message(content=response_content).send()
    else:
        await cl.Message(content="I apologize, but I couldn't process your request. Please try again.").send()
