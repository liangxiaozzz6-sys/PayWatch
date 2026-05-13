import sys
import os
import pytest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
config.DATA_PROVIDER = "mock"


@pytest.fixture(autouse=True)
def force_mock_provider():
    with patch.object(config, "DATA_PROVIDER", "mock"):
        yield


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client that returns controlled responses."""
    mock_client = MagicMock()

    def make_response(content="test reply", tool_calls=None):
        msg = MagicMock()
        msg.content = content
        msg.tool_calls = tool_calls
        choice = MagicMock()
        choice.message = msg
        resp = MagicMock()
        resp.choices = [choice]
        return resp

    def make_stream_chunks(content="test reply"):
        chunks = []
        for char in content:
            chunk = MagicMock()
            delta = MagicMock()
            delta.content = char
            choice = MagicMock()
            choice.delta = delta
            chunk.choices = [choice]
            chunks.append(chunk)
        return iter(chunks)

    mock_client._make_response = make_response
    mock_client._make_stream = make_stream_chunks
    return mock_client


@pytest.fixture
def mock_db_cursor():
    """Mock database cursor for UserProfile tests."""
    cursor = MagicMock()
    cursor.fetchall.return_value = []
    cursor.fetchone.return_value = None

    ctx = MagicMock()
    ctx.__enter__ = MagicMock(return_value=cursor)
    ctx.__exit__ = MagicMock(return_value=False)

    return cursor, ctx
