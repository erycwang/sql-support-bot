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
# Optionally add LD_SDK_KEY for LaunchDarkly AI Configs
```

**Running the Agent:**
```bash
# Interactive notebook (recommended)
jupyter notebook agent.ipynb

# Or run the test script
python test_agent.py
```

## Key Integrations

This project demonstrates three key integrations for production AI applications:

| Integration | Purpose | Configuration |
|-------------|---------|---------------|
| **LaunchDarkly AI Configs** | Dynamic prompt/model updates without redeployment | `LD_SDK_KEY` in `.env` |
| **LangSmith Tracing** | Automatic observability for agent flows, tool calls, LLM responses | `LANGCHAIN_TRACING_V2=true` in `.env` |
| **Harmony UI (Next.js)** | Custom-styled chat frontend with amber/gold theme | `npm run dev` in `frontend/` |
| **Chainlit Frontend** | Quick-start chat interface with built-in features | `chainlit run chat_app.py` |

See detailed sections below for configuration and usage.

## Running the Frontends

This project includes two web-based chat interfaces:

### Harmony UI (Next.js Frontend)

A custom-styled React frontend with a warm amber/gold design theme.

**Requirements:** Node.js 18+, the FastAPI backend running

**Start the backend API:**
```bash
# From the project root (with virtual environment activated)
uvicorn api:app --reload --port 8001
```

**Start the frontend:**
```bash
cd frontend
npm install    # First time only
npm run dev
```

**Access:** http://localhost:3000

**Features:**
- Custom "Harmony" branding with amber/gold color palette
- Streaming responses from the agent
- Suggested prompt buttons
- Session-based conversations

### Chainlit Frontend

A quick-start chat interface using Chainlit with built-in features.

**Start Chainlit:**
```bash
# From the project root (with virtual environment activated)
chainlit run chat_app.py
```

**Access:** http://localhost:8000

**Features:**
- Streaming responses
- Toggle to show/hide tool calls and agent routing details
- Built-in "New Chat" button
- Session-based conversation history

## Development Guidelines

**Virtual Environment:**
- Always run scripts using the virtual environment (`.venv`)
- Activate before running: `source .venv/bin/activate` (or `.venv\Scripts\activate` on Windows)
- Example: `.venv/bin/python test_agent.py`

**Logging:**
- Add console logs at important execution points to help verify code behavior
- Log key events: agent routing decisions, tool calls, database queries, and error conditions
- Use descriptive log messages that clearly indicate what's happening

## LangSmith Tracing

This application uses LangSmith for observability and tracing.

**Configuration:**
Tracing is enabled via `.env` file:
```bash
LANGCHAIN_TRACING_V2=true          # Required for automatic LangChain tracing
LANGSMITH_API_KEY=<your-api-key>   # Authentication
LANGSMITH_PROJECT=sql-support-bot  # Project name
```

**How It Works:**
- `LANGCHAIN_TRACING_V2=true` automatically enables tracing for all LangChain components
- No code changes needed - ChatOpenAI, tools, chains automatically instrumented
- Each graph invocation creates a hierarchical trace showing:
  - General agent routing decisions (Router tool)
  - Specialized agent invocations (music/customer)
  - Tool executions (SQL queries)
  - LLM responses with tokens and timing

**Viewing Traces:**
1. Run: `python test_agent.py` or use `agent.ipynb`
2. Visit: https://smith.langchain.com
3. Navigate to project: `sql-support-bot`
4. View trace timeline with full conversation flow

**Troubleshooting:**
If traces don't appear:
- Verify `.env` has `LANGCHAIN_TRACING_V2=true`
- Check API key is valid
- Look for verification output when running `test_agent.py`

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
- `agent.py` - Agent module imported by frontends
- `test_agent.py` - Standalone Python script (extracted from notebook)
- `api.py` - FastAPI backend for the Next.js frontend
- `chat_app.py` - Chainlit chat interface
- `frontend/` - Next.js "Harmony" frontend with custom styling
- `.env` - Configuration (gitignored, requires OPENAI_API_KEY)
- `pyproject.toml` - Dependencies (requires Python 3.13+)

## Dependencies

**Python (backend):**
- `langchain-openai` - GPT-4o integration
- `langgraph` - Graph orchestration framework
- `langchain-community` - SQL database utilities
- `langgraph-checkpoint-sqlite` - Conversation persistence
- `launchdarkly-server-sdk` - LaunchDarkly feature flags
- `launchdarkly-server-sdk-ai` - LaunchDarkly AI Configs
- `fastapi` - API backend for Next.js frontend
- `uvicorn` - ASGI server for FastAPI
- `chainlit` - Chainlit chat interface

**Node.js (frontend/):**
- `next` - React framework
- `framer-motion` - Animations
- `lucide-react` - Icons
- `tailwindcss` - Styling

## LaunchDarkly AI Configs

This application supports dynamic agent configuration via LaunchDarkly AI Configs, allowing prompts, model parameters, and model selection to be updated without code redeployment.

**Configuration:**
Add to your `.env` file:
```bash
LD_SDK_KEY=<your-launchdarkly-sdk-key>
```

**How It Works:**
- Configs are fetched on **every agent invocation** (per-request), enabling real-time updates
- Changes in LaunchDarkly dashboard take effect immediately on the next request
- LaunchDarkly SDK uses local caching with streaming updates, so "fetching" reads from local cache (fast)
- If `LD_SDK_KEY` is not set, the system falls back to hardcoded defaults

**AI Config Keys:**
Create these AI Configs in your LaunchDarkly dashboard:
| Config Key | Agent | Purpose |
|------------|-------|---------|
| `general-agent-config` | Router/Supervisor | Routes users to music or customer agents |
| `music-agent-config` | Music Agent | Handles song/album/artist queries |
| `customer-agent-config` | Customer Agent | Handles profile/account queries |

**Config Structure (Completion Mode):**
Each config should include:
- **Model name**: e.g., `gpt-4o`, `gpt-4-turbo`
- **Temperature**: Model temperature parameter (e.g., `0` for deterministic)
- **System message**: The agent's system prompt (role: `system`)

**Dynamic Chain Architecture:**
```python
def create_dynamic_chain(config_key: str, default_prompt: str, tools: list):
    """Creates a chain that fetches config from LaunchDarkly on every invocation."""
    def invoke_with_config(messages):
        config = get_ai_config(config_key, default_prompt)  # Fetched at runtime
        model = ChatOpenAI(
            temperature=config["temperature"],
            model=config["model_name"]
        )
        full_messages = [SystemMessage(content=config["prompt"])] + messages
        return model.bind_tools(tools).invoke(full_messages)
    return RunnableLambda(invoke_with_config)
```

**Testing:**
1. **Without LaunchDarkly**: Run `python test_agent.py` without `LD_SDK_KEY` - uses hardcoded defaults
2. **With LaunchDarkly**:
   - Create AI Configs in LaunchDarkly dashboard
   - Set `LD_SDK_KEY` in `.env`
   - Verify console shows "✓ LaunchDarkly AI client initialized"
3. **Real-time updates**: Change a prompt in LaunchDarkly → send new message → verify new prompt takes effect
