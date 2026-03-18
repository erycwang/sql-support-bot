#!/usr/bin/env python3
"""Test script to run the SQL support bot"""

from dotenv import load_dotenv
import os
import sqlite3
import requests
from langchain_community.utilities.sql_database import SQLDatabase
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, Field
from langgraph.graph import END, MessagesState, StateGraph, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.sqlite import SqliteSaver
from functools import partial

# LaunchDarkly imports
import ldclient
from ldclient import Context
from ldclient.config import Config as LDConfig
from ldai.client import LDAIClient
from ldai.models import AICompletionConfigDefault, ModelConfig, LDMessage

# Load environment variables
print("Loading environment variables...")
load_dotenv()

# Verify tracing is enabled
print("\n=== LangSmith Tracing Configuration ===")
langchain_v2 = os.getenv("LANGCHAIN_TRACING_V2")
langsmith_tracing = os.getenv("LANGSMITH_TRACING")
api_key = os.getenv("LANGSMITH_API_KEY")
project = os.getenv("LANGSMITH_PROJECT")

if langchain_v2 == "true":
    print("✓ LANGCHAIN_TRACING_V2 enabled (automatic instrumentation active)")
else:
    print("✗ WARNING: LANGCHAIN_TRACING_V2 not set - tracing will NOT work")
    print("  Add 'export LANGCHAIN_TRACING_V2=true' to your .env file")

if langsmith_tracing == "true":
    print("✓ LANGSMITH_TRACING enabled")

if api_key:
    print(f"✓ LANGSMITH_API_KEY configured (ends with: ...{api_key[-8:]})")
else:
    print("✗ LANGSMITH_API_KEY not set")

if project:
    print(f"✓ LANGSMITH_PROJECT: {project}")

print("=" * 50 + "\n")

# Initialize LaunchDarkly
print("=== LaunchDarkly AI Config ===")
ld_sdk_key = os.getenv("LD_SDK_KEY")
ai_client = None

if ld_sdk_key:
    ldclient.set_config(LDConfig(ld_sdk_key))
    ld_client = ldclient.get()
    ai_client = LDAIClient(ld_client)
    print("✓ LaunchDarkly AI client initialized")
else:
    print("⚠ LD_SDK_KEY not set - using hardcoded configs")

print("=" * 50 + "\n")


def get_ai_config(config_key: str, default_prompt: str, default_model: str = "gpt-4o", default_temp: float = 0):
    """Retrieve AI config from LaunchDarkly or use defaults.

    This function is called on every agent invocation to enable real-time
    config updates without server restart.
    """
    if ai_client is None:
        return {
            "enabled": True,
            "model_name": default_model,
            "temperature": default_temp,
            "prompt": default_prompt
        }

    context = Context.builder("default-user").kind("user").build()

    try:
        default_config = AICompletionConfigDefault(
            enabled=False,
            model=ModelConfig(default_model, parameters={"temperature": default_temp}),
            messages=[LDMessage(role="system", content=default_prompt)]
        )

        config = ai_client.config(
            config_key,
            context,
            default_config
        )
    except Exception as e:
        print(f"⚠ LaunchDarkly config error for '{config_key}': {e}. Using defaults.")
        return {
            "enabled": True,
            "model_name": default_model,
            "temperature": default_temp,
            "prompt": default_prompt
        }

    if not config.enabled:
        print(f"⚠ LaunchDarkly config '{config_key}' is disabled. Using defaults.")
        return {
            "enabled": True,
            "model_name": default_model,
            "temperature": default_temp,
            "prompt": default_prompt
        }

    # Extract from LaunchDarkly config with safe fallbacks
    model_name = default_model
    temperature = default_temp
    prompt = default_prompt

    # Get model name if available
    if config.model and config.model.name:
        model_name = config.model.name

    # Get prompt from messages if available
    # Note: Messages must be configured in your LaunchDarkly AI Config dashboard
    if config.messages and len(config.messages) > 0:
        first_msg = config.messages[0]
        if hasattr(first_msg, 'content') and first_msg.content:
            prompt = first_msg.content

    print(f"✓ LaunchDarkly config '{config_key}': model={model_name}, messages={'Yes' if config.messages else 'None (using default prompt)'}")

    return {
        "enabled": config.enabled,
        "model_name": model_name,
        "temperature": temperature,
        "prompt": prompt
    }


# Load the data
print("Loading Chinook database...")
def get_engine_for_chinook_db():
    """Pull sql file, populate in-memory database, and create engine."""
    url = "https://raw.githubusercontent.com/lerocha/chinook-database/master/ChinookDatabase/DataSources/Chinook_Sqlite.sql"
    response = requests.get(url)
    sql_script = response.text

    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.executescript(sql_script)
    return create_engine(
        "sqlite://",
        creator=lambda: connection,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )

engine = get_engine_for_chinook_db()
db = SQLDatabase(engine)
print(f"Available tables: {db.get_usable_table_names()}")

# Note: LLM models are created dynamically per-chain with LaunchDarkly config
print("Models will be initialized dynamically from LaunchDarkly config (or defaults)")

# Define tools
@tool
def get_customer_info(customer_id: int):
    """Look up customer info given their ID. ALWAYS make sure you have the customer ID before invoking this."""
    return db.run(f"SELECT * FROM Customer WHERE CustomerID = {customer_id};")

@tool
def get_albums_by_artist(artist: str):
    """Get albums by an artist."""
    return db.run(
        f"""
        SELECT Album.Title, Artist.Name
        FROM Album
        JOIN Artist ON Album.ArtistId = Artist.ArtistId
        WHERE Artist.Name LIKE '%{artist}%';
        """,
        include_columns=True
    )

@tool
def get_tracks_by_artist(artist: str):
    """Get songs by an artist (or similar artists)."""
    return db.run(
        f"""
        SELECT Track.Name as SongName, Artist.Name as ArtistName
        FROM Album
        LEFT JOIN Artist ON Album.ArtistId = Artist.ArtistId
        LEFT JOIN Track ON Track.AlbumId = Album.AlbumId
        WHERE Artist.Name LIKE '%{artist}%';
        """,
        include_columns=True
    )

@tool
def check_for_songs(song_title):
    """Check if a song exists by its name."""
    return db.run(
        f"""
        SELECT * FROM Track WHERE Name LIKE '%{song_title}%';
        """,
        include_columns=True
    )

# Default prompts (used as fallbacks when LaunchDarkly is not configured)
customer_prompt = """Your job is to help users look up or update customer information.

You have access to tools that can retrieve customer data. Use the get_customer_info tool when a user provides a customer ID.

If you don't have the customer ID, ask the user for it before looking up their information."""

song_system_message = """Your job is to help a customer find any songs they are looking for.

You only have certain tools you can use. If a customer asks you to look something up that you don't know how, politely tell them what you can help with.

When looking up artists and songs, sometimes the artist/song will not be found. In that case, the tools will return information \
on simliar songs and artists. This is intentional, it is not the tool messing up."""

system_message = """Your job is to help as a customer service representative for a music store.

You should interact politely with customers to try to figure out how you can help. You can help in a few ways:

- Customer information: if someone wants to look up, access, or update customer account information. Call the router with `customer`
- Music recommendations: if someone wants to find songs, albums, artists, or any music information. Call the router with `music`

If the user is asking about customer accounts, profiles, or any customer data, route to `customer`.
If the user is asking about music, songs, albums, or artists, route to `music`.
Otherwise, respond."""


# Router model for general agent
class Router(BaseModel):
    """Call this if you are able to route the user to the appropriate representative."""
    choice: str = Field(description="should be one of: music, customer")


def create_dynamic_chain(config_key: str, default_prompt: str, tools: list):
    """
    Creates a chain that fetches config from LaunchDarkly on every invocation.
    This enables real-time prompt/model updates without restart.

    Args:
        config_key: LaunchDarkly AI Config key (e.g., "general-agent-config")
        default_prompt: Fallback prompt if LD is not configured
        tools: List of tools to bind to the model
    """
    def invoke_with_config(messages):
        # Handle both list and dict input (for compatibility with _filter_out_routes)
        if isinstance(messages, dict):
            messages = messages.get("messages", messages)

        # Fetch config at invocation time (not build time)
        config = get_ai_config(config_key, default_prompt)

        # Create model with current config
        model = ChatOpenAI(
            temperature=config["temperature"],
            streaming=True,
            model=config["model_name"]
        )

        # Prepend system message and invoke
        full_messages = [SystemMessage(content=config["prompt"])] + messages
        return model.bind_tools(tools).invoke(full_messages)

    return RunnableLambda(invoke_with_config)


# Create dynamic chains with LaunchDarkly config keys
chain = create_dynamic_chain("general-agent-config", system_message, [Router])
song_recc_chain = create_dynamic_chain("music-agent-config", song_system_message,
                                        [get_albums_by_artist, get_tracks_by_artist, check_for_songs])
customer_chain = create_dynamic_chain("customer-agent-config", customer_prompt, [get_customer_info])

# Helper functions
def add_name(message, name):
    _dict = message.model_dump()
    _dict["name"] = name
    return {"messages": [AIMessage(**_dict)]}

def _get_last_ai_message(messages):
    for m in messages[::-1]:
        if isinstance(m, AIMessage):
            return m
    return None

def _is_tool_call(msg):
    return isinstance(msg, AIMessage) and msg.tool_calls

def _route(messages):
    last_message = messages["messages"][-1]
    if isinstance(last_message, AIMessage):
        if not _is_tool_call(last_message):
            return END
        else:
            if last_message.name == "general":
                tool_calls = last_message.tool_calls
                if len(tool_calls) > 1:
                    raise ValueError
                tool_call = tool_calls[0]
                return tool_call['args']['choice']
            else:
                return "tools"
    last_m = _get_last_ai_message(messages["messages"])
    if last_m is None:
        return "general"
    if last_m.name == "music":
        return "music"
    elif last_m.name == "customer":
        return "customer"
    else:
        return "general"

def _filter_out_routes(messages):
    ms = []
    for m in messages["messages"]:
        if _is_tool_call(m):
            if m.name == "general":
                continue
        ms.append(m)
    return ms

# Build graph
print("Building agent graph...")
tools = [get_albums_by_artist, get_tracks_by_artist, check_for_songs, get_customer_info]
tools_node = ToolNode(tools)

general_node = _filter_out_routes | chain | partial(add_name, name="general")
music_node = _filter_out_routes | song_recc_chain | partial(add_name, name="music")
customer_node = _filter_out_routes | customer_chain | partial(add_name, name="customer")

memory = SqliteSaver.from_conn_string(":memory:")
nodes = {"general": "general", "music": "music", END: END, "tools": "tools", "customer": "customer"}
workflow = StateGraph(MessagesState)
workflow.add_node("general", general_node)
workflow.add_node("music", music_node)
workflow.add_node("customer", customer_node)
workflow.add_node("tools", tools_node)
workflow.add_conditional_edges("general", _route, nodes)
workflow.add_conditional_edges("tools", _route, nodes)
workflow.add_conditional_edges("music", _route, nodes)
workflow.add_conditional_edges("customer", _route, nodes)
workflow.set_conditional_entry_point(_route, nodes)
graph = workflow.compile()
print("Agent graph built successfully!")

# Test with a simple query
print("\n" + "="*50)
print("Testing the agent with: 'Can you help me find songs by The Beatles?'")
print("="*50 + "\n")

# Config for LangSmith tracing
import uuid
config = {
    "run_name": "customer_support_chat_test",
    "tags": ["test", "customer-support"],
    "metadata": {
        "session_id": str(uuid.uuid4()),
        "app_version": "1.0.0",
        "test_run": True
    }
}

test_message = HumanMessage(content="Can you help me find songs by The Beatles?")
for output in graph.stream({"messages": [test_message]}, config=config):
    if END in output or START in output:
        continue
    for key, value in output.items():
        print(f"Output from node '{key}':")
        print("---")
        print(value)
    print("\n---\n")

print("\n✓ Test completed successfully!")
print("Check LangSmith dashboard at https://smith.langchain.com to view traces.")
