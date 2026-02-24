"""
Pytest configuration and shared fixtures.
"""

import pytest
import sqlite3
from unittest.mock import Mock, MagicMock
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


@pytest.fixture
def mock_db_connection():
    """Mock SQLite connection."""
    conn = Mock(spec=sqlite3.Connection)
    cursor = Mock()
    conn.cursor.return_value = cursor
    cursor.execute.return_value = cursor
    cursor.fetchone.return_value = None
    cursor.fetchall.return_value = []
    cursor.lastrowid = 1
    cursor.rowcount = 0
    conn.commit.return_value = None
    conn.close.return_value = None
    return conn


@pytest.fixture
def mock_redis_client():
    """Mock Redis client."""
    redis_mock = Mock()
    redis_mock.get.return_value = None
    redis_mock.setex.return_value = True
    redis_mock.delete.return_value = 1
    redis_mock.scan_iter.return_value = []
    return redis_mock


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "id": 1,
        "name": "testuser",
        "subscriptions": ["action", "scifi"]
    }


@pytest.fixture
def sample_media_data():
    """Sample media data for testing."""
    return {
        "id": 1,
        "name": "The Matrix",
        "genre": "scifi",
        "media_type": "movie",
        "creator": "Wachowski",
        "studio": "Warner Bros",
        "release_year": 1999,
        "seasons": 0
    }


@pytest.fixture
def sample_review_data():
    """Sample review data for testing."""
    return {
        "id": 1,
        "media_name": "The Matrix",
        "user_name": "testuser",
        "rating": 4.5,
        "comment": "Great movie!",
        "upvotes": 5,
        "downvotes": 1,
        "created_at": "2024-01-01 12:00:00"
    }
