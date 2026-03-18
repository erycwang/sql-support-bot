# Harmony

Harmony is an AI-powered customer support chat assistant for a music store. You can ask it to find artists, albums, and tracks, or look up your account info — and it figures out the right way to help.

Under the hood, it uses a multi-agent architecture where a general-purpose router hands off each query to a specialized agent (music or customer), which then hits a SQL database to answer the question.

What makes this interesting from a production standpoint:

- **Real-time prompt control** via [LaunchDarkly AI Configs](https://launchdarkly.com) — the system prompt for each agent can be updated live in the LaunchDarkly dashboard and takes effect on the next request, no redeployment needed
- **Full observability** with [LangSmith](https://smith.langchain.com) — every agent hop, tool call, and LLM response is traced end-to-end, and user thumbs up/down feedback flows back into LangSmith for evaluation
- **Custom chat UI** built in Next.js with a warm amber/gold theme, streaming responses, and a live agent activity panel that shows routing decisions and tool calls as they happen

## Setup

```bash
uv venv && uv sync
cp .env.example .env
# Add OPENAI_API_KEY (required), LANGSMITH_API_KEY and LD_SDK_KEY (optional)
```

## Running

```bash
# Backend
uvicorn api:app --reload --port 8001

# Frontend (http://localhost:3000)
cd frontend && npm install && npm run dev
```
