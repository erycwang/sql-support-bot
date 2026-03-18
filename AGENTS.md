Project: Harmony

Purpose
- AI-powered customer support chat for a music store, built with a multi-agent LangGraph system over the Chinook database.
- Backend: LangGraph + LangChain tools, with LaunchDarkly AI Configs for real-time prompt control and LangSmith for tracing and evals.
- Frontend: Custom Next.js chat UI ("Harmony") with streaming responses, agent activity panel, and user feedback.

Primary entry points
- agent.py: Tools, prompts, router, and LangGraph workflow.
- api.py: FastAPI SSE streaming backend for the frontend.
- frontend/app/page.tsx: Main chat UI page.

Key flows
- General agent routes to music or customer agent via the Router tool.
- Tools query an in-memory SQLite DB populated from the Chinook SQL script URL.
- Backend streams node outputs as SSE events to the frontend.

Local setup
- Python: `uv venv` then `uv sync` (or `python -m venv .venv` + `pip install -e .`)
- Node: `cd frontend` then `npm install`

Run commands
- Notebook: `jupyter notebook agent.ipynb`
- FastAPI backend: `uvicorn api:app --reload --port 8001`
- Next.js frontend: `cd frontend` then `npm run dev` (expects API on :8001)

Environment variables
- OPENAI_API_KEY: required for LLM calls.
- LD_SDK_KEY: optional; enables LaunchDarkly AI Configs in `agent.py`.
- LANGCHAIN_TRACING_V2=true, LANGSMITH_API_KEY, LANGSMITH_PROJECT: optional; enables LangSmith tracing.

Notes
- Session memory is in-process only (FastAPI `sessions` dict).
- Feedback posts to LangSmith using run_id captured during streaming.
- Docs and brainstorm notes live in `docs/`.
