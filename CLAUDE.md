# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup and Development Commands

**Environment Setup:**
```bash
# Create virtual environment and install dependencies
uv venv
uv sync

# Or with traditional Python tools
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

**Configuration:**
```bash
# Copy and configure environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

**Running the Agent:**
```bash
# Interactive notebook (recommended)
jupyter notebook agent.ipynb

# Or run the test script
python test_agent.py
```

## Architecture Overview

This is a **multi-agent customer support chatbot** built with LangGraph that uses specialized agents to handle different types of queries about a music store database (Chinook sample database).

### Three-Tier Agent System

1. **General Agent (Router)**: Entry point that analyzes user intent and routes to specialized agents using a `Router` Pydantic model with choices: `music` or `customer`

2. **Music Agent**: Handles music inquiries with three SQL-based tools:
   - `get_albums_by_artist()` - Fuzzy search for albums
   - `get_tracks_by_artist()` - Fuzzy search for songs by artist
   - `check_for_songs()` - Search songs by title
   - All queries use `LIKE '%query%'` for fuzzy matching

3. **Customer Agent**: Handles account information with one tool:
   - `get_customer_info(customer_id)` - Looks up customer by ID

### LangGraph Orchestration Pattern

**State Management:**
- Uses `MessagesState` with a `messages` list containing conversation history
- Conversation persistence available via `SqliteSaver` checkpoint

**Graph Structure:**
```
Entry → _route() → [general|music|customer|tools] → _route() → ... → END
```

Four nodes with conditional routing between them:
- `general`, `music`, `customer`: Agent nodes that call LLM
- `tools`: Executes tool calls from agents

**Routing Logic:**
The `_route()` function determines next node based on:
- Whether last message has tool calls
- Which agent (`name` attribute) produced the message
- What the Router tool call args specify

Returns `END` when agent responds without tool calls (conversation complete).

### Agent Node Composition

Each agent node is a pipeline (using LangChain's `|` operator):

```python
agent_node = _filter_out_routes | chain | partial(add_name, name="agent_name")
```

1. **Filter**: Remove routing tool calls from previous agent
2. **Chain**: Prepend system prompt + call LLM with bound tools
3. **Add Name**: Tag output with agent name for routing

### Tool System

**Tool Definition:**
- Uses `@tool` decorator with descriptive docstrings (docstrings become LLM context)
- Each agent gets only relevant tools via `model.bind_tools([...])`

**Tool Execution:**
- `ToolNode` from `langgraph.prebuilt` automatically executes tools and returns results
- Tools are Python functions that execute SQL queries via `db.run()`

### Key Patterns

**Message Naming:**
Every AI message gets a `name` attribute identifying its source agent. This enables the router to maintain agent context across turns.

**Tool Call Filtering:**
`_filter_out_routes()` removes Router tool calls from conversation history before passing to specialized agents, keeping context clean.

**Dynamic System Prompts:**
System prompts are prepended to messages on every invocation rather than stored in state:
```python
def get_agent_messages(messages):
    return [SystemMessage(content=agent_prompt)] + messages
```

**End-to-End Flow Example:**
```
User: "Find songs by The Beatles"
→ general agent (routes with Router tool to "music")
→ music agent (calls get_tracks_by_artist)
→ tools node (executes SQL query)
→ music agent (receives results, generates response)
→ END
```

## Database

- **In-memory SQLite** populated from Chinook sample database (fetched from GitHub)
- **Tables**: Album, Artist, Customer, Employee, Genre, Invoice, InvoiceLine, MediaType, Playlist, PlaylistTrack, Track
- **Pattern**: All tool queries use fuzzy LIKE matching for user-friendly search

## Important Files

- `agent.ipynb` - Complete implementation in interactive notebook format
- `test_agent.py` - Standalone Python script (extracted from notebook)
- `.env` - Configuration (gitignored, requires OPENAI_API_KEY)
- `pyproject.toml` - Dependencies (requires Python 3.13+)

## Dependencies

- `langchain-openai` - GPT-4o integration
- `langgraph` - Graph orchestration framework
- `langchain-community` - SQL database utilities
- `langgraph-checkpoint-sqlite` - Conversation persistence
