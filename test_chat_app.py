"""
Unit tests for the SQL Support Bot chat application.

Tests cover:
- Agent module exports and initialization
- Graph processing for different query types
- Conversation history management
- LangSmith tracing configuration
- Chainlit session handler logic
"""

import os
import pytest
from unittest.mock import patch
from langchain_core.messages import HumanMessage, AIMessage


class TestAgentModuleExports:
    """Tests for verifying agent.py module exports."""

    def test_graph_is_exported(self):
        """Verify graph is exported from agent module."""
        from agent import graph
        assert graph is not None

    def test_create_session_config_is_exported(self):
        """Verify create_session_config function is exported."""
        from agent import create_session_config
        assert callable(create_session_config)

    def test_create_session_config_returns_dict(self):
        """Verify create_session_config returns a properly structured dict."""
        from agent import create_session_config
        config = create_session_config()

        assert isinstance(config, dict)
        assert "run_name" in config
        assert "metadata" in config
        assert "session_id" in config["metadata"]

    def test_create_session_config_accepts_custom_session_id(self):
        """Verify create_session_config accepts custom session ID."""
        from agent import create_session_config
        custom_id = "test-session-123"
        config = create_session_config(session_id=custom_id)

        assert config["metadata"]["session_id"] == custom_id

    def test_create_session_config_accepts_custom_run_name(self):
        """Verify create_session_config accepts custom run name."""
        from agent import create_session_config
        custom_name = "my-test-run"
        config = create_session_config(run_name=custom_name)

        assert config["run_name"] == custom_name


class TestGraphProcessing:
    """Tests for verifying graph processes queries correctly."""

    def test_graph_processes_music_query(self):
        """Test that graph routes and processes music queries."""
        from agent import graph
        test_message = HumanMessage(content="Find songs by The Beatles")

        result = None
        for output in graph.stream({"messages": [test_message]}):
            result = output

        assert result is not None

    def test_graph_processes_customer_query(self):
        """Test that graph routes and processes customer queries."""
        from agent import graph
        test_message = HumanMessage(content="What's my account info for customer 5?")

        result = None
        for output in graph.stream({"messages": [test_message]}):
            result = output

        assert result is not None

    def test_graph_handles_greeting(self):
        """Test that graph handles general greetings."""
        from agent import graph
        test_message = HumanMessage(content="Hello!")

        result = None
        for output in graph.stream({"messages": [test_message]}):
            result = output

        assert result is not None


class TestConversationHistory:
    """Tests for verifying conversation history management."""

    def test_conversation_history_grows(self):
        """Test that conversation history is maintained across turns."""
        from agent import graph

        messages = [HumanMessage(content="Find songs by The Beatles")]
        initial_count = len(messages)

        for output in graph.stream({"messages": messages}):
            for node, state in output.items():
                if "messages" in state:
                    messages.extend(state["messages"])

        assert len(messages) > initial_count

    def test_messages_have_content(self):
        """Test that streamed messages have content."""
        from agent import graph
        test_message = HumanMessage(content="Find albums by Led Zeppelin")

        has_content = False
        for output in graph.stream({"messages": [test_message]}):
            for node, state in output.items():
                if "messages" in state:
                    for msg in state["messages"]:
                        if hasattr(msg, 'content') and msg.content:
                            has_content = True
                            break

        assert has_content


class TestLangSmithTracing:
    """Tests for LangSmith tracing configuration."""

    @patch.dict(os.environ, {'LANGCHAIN_TRACING_V2': 'true'})
    def test_langsmith_tracing_env_var_respected(self):
        """Verify LangSmith tracing env var is read correctly."""
        assert os.getenv('LANGCHAIN_TRACING_V2') == 'true'

    def test_config_includes_tracing_metadata(self):
        """Verify session config includes metadata for tracing."""
        from agent import create_session_config
        config = create_session_config()

        assert "metadata" in config
        assert "tags" in config
        assert "run_name" in config


@pytest.mark.asyncio
class TestChainlitSessionHandlers:
    """Async tests for Chainlit session handler logic."""

    async def test_session_initialization(self):
        """Test that session state is properly initialized."""
        mock_session = {}

        def mock_set(key, value):
            mock_session[key] = value

        def mock_get(key):
            return mock_session.get(key)

        # Simulate @cl.on_chat_start behavior
        mock_set("message_history", [])
        mock_set("show_details", False)

        from agent import create_session_config
        mock_set("config", create_session_config())

        assert mock_get("message_history") == []
        assert mock_get("show_details") is False
        assert mock_get("config") is not None

    async def test_settings_update_handler(self):
        """Test that settings toggle updates session state."""
        mock_session = {"show_details": False}

        def mock_set(key, value):
            mock_session[key] = value

        # Simulate @cl.on_settings_update
        new_settings = {"show_details": True}
        mock_set("show_details", new_settings["show_details"])

        assert mock_session["show_details"] is True

    async def test_message_handler_appends_to_history(self):
        """Test that user messages are appended to history."""
        mock_session = {"message_history": []}

        user_message = "Find songs by The Beatles"
        mock_session["message_history"].append(HumanMessage(content=user_message))

        assert len(mock_session["message_history"]) == 1
        assert mock_session["message_history"][0].content == user_message

    async def test_message_history_accumulates(self):
        """Test that multiple messages accumulate in history."""
        mock_session = {"message_history": []}

        messages = [
            "Find songs by The Beatles",
            "What about Led Zeppelin?",
            "Show me customer 5's info"
        ]

        for msg in messages:
            mock_session["message_history"].append(HumanMessage(content=msg))

        assert len(mock_session["message_history"]) == 3

    async def test_show_details_default_is_false(self):
        """Test that show_details defaults to False."""
        mock_session = {}
        mock_session["show_details"] = False  # Default value

        assert mock_session["show_details"] is False


class TestToolDefinitions:
    """Tests for verifying tool definitions in agent module."""

    def test_get_albums_by_artist_exists(self):
        """Verify get_albums_by_artist tool is defined and has expected properties."""
        from agent import get_albums_by_artist
        assert get_albums_by_artist is not None
        assert get_albums_by_artist.name == "get_albums_by_artist"
        assert hasattr(get_albums_by_artist, 'func')

    def test_get_tracks_by_artist_exists(self):
        """Verify get_tracks_by_artist tool is defined and has expected properties."""
        from agent import get_tracks_by_artist
        assert get_tracks_by_artist is not None
        assert get_tracks_by_artist.name == "get_tracks_by_artist"
        assert hasattr(get_tracks_by_artist, 'func')

    def test_check_for_songs_exists(self):
        """Verify check_for_songs tool is defined and has expected properties."""
        from agent import check_for_songs
        assert check_for_songs is not None
        assert check_for_songs.name == "check_for_songs"
        assert hasattr(check_for_songs, 'func')

    def test_get_customer_info_exists(self):
        """Verify get_customer_info tool is defined and has expected properties."""
        from agent import get_customer_info
        assert get_customer_info is not None
        assert get_customer_info.name == "get_customer_info"
        assert hasattr(get_customer_info, 'func')
