"""
FastAPI Backend for the Music Support Chat

This API wraps the LangGraph agent and provides streaming responses
to the Next.js frontend.

Run with: uvicorn api:app --reload --port 8001
"""

import json
import uuid
from typing import Dict, List, Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, AIMessage
from langsmith import traceable, Client as LangSmithClient
from langsmith.run_helpers import get_current_run_tree

from agent import graph, create_session_config

app = FastAPI(
    title="Music Support Chat API",
    description="API for the multi-agent music store support chatbot",
    version="1.0.0"
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session storage (for demo purposes)
# In production, use Redis or a database
sessions: Dict[str, List[Any]] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: str


class ResetRequest(BaseModel):
    session_id: str


def serialize_message(msg: Any) -> dict:
    """Serialize a LangChain message to a JSON-compatible dict."""
    result = {
        "content": getattr(msg, "content", ""),
        "type": type(msg).__name__,
    }

    # Include tool calls if present
    if hasattr(msg, "tool_calls") and msg.tool_calls:
        result["tool_calls"] = [
            {
                "name": tc.get("name", ""),
                "args": tc.get("args", {}),
            }
            for tc in msg.tool_calls
        ]

    # Include name if present
    if hasattr(msg, "name") and msg.name:
        result["name"] = msg.name

    # Include run_id for feedback if present
    if hasattr(msg, "response_metadata") and msg.response_metadata:
        run_id = msg.response_metadata.get("langsmith_run_id")
        if run_id:
            result["run_id"] = run_id

    return result


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Send a message to the agent and stream the response.

    Returns a Server-Sent Events stream with agent activity and responses.
    """
    session_id = request.session_id
    message = request.message

    # Initialize or get session history
    if session_id not in sessions:
        sessions[session_id] = []

    history = sessions[session_id]

    # Add user message to history
    user_message = HumanMessage(content=message)
    history.append(user_message)

    # Create a snapshot of history for the graph invocation.
    # This prevents trace corruption from post-invocation mutations.
    # See: https://github.com/langchain-ai/langsmith-sdk/issues/706
    input_messages = list(history)

    # Create config for tracing
    config = create_session_config(
        session_id=session_id,
        run_name=f"chat_{session_id[:8]}"
    )

    async def generate():
        """Stream responses from the graph."""
        # Collect new messages to add AFTER streaming completes.
        # This prevents mutating history during graph execution,
        # which can cause LangSmith traces to show incorrect inputs.
        new_messages_to_add = []

        try:
            async for output in graph.astream({"messages": input_messages}, config=config):
                # Process each node's output
                for node, state in output.items():
                    if "messages" not in state:
                        continue

                    # Get the latest message(s) from this node
                    new_messages = state["messages"]

                    for msg in new_messages:
                        # Collect messages to add later (don't mutate history during streaming)
                        new_messages_to_add.append(msg)

                        # Serialize and send the event
                        event_data = {
                            node: {
                                "messages": [serialize_message(msg)]
                            }
                        }
                        yield f"data: {json.dumps(event_data)}\n\n"

            # Add all new messages to history AFTER streaming completes
            history.extend(new_messages_to_add)

            # Send completion signal
            yield f"data: {json.dumps({'done': True})}\n\n"

        except Exception as e:
            # Still add collected messages on error so conversation state is preserved
            history.extend(new_messages_to_add)
            error_data = {"error": str(e)}
            yield f"data: {json.dumps(error_data)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.post("/api/reset")
async def reset(request: ResetRequest):
    """
    Reset a chat session by clearing its history.
    """
    session_id = request.session_id

    if session_id in sessions:
        del sessions[session_id]

    return {"status": "ok", "session_id": session_id}


class FeedbackRequest(BaseModel):
    run_id: str
    score: int  # 0 = thumbs down, 1 = thumbs up
    comment: str | None = None


@app.post("/api/feedback")
async def submit_feedback(request: FeedbackRequest):
    """Submit user feedback to LangSmith."""
    try:
        client = LangSmithClient()
        client.create_feedback(
            run_id=request.run_id,
            key="user_feedback",
            score=request.score,
            comment=request.comment,
        )
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "music-support-chat-api"}


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Music Support Chat API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }
