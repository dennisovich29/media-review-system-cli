"""
Tests for utility modules.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from utils.cache_config import (
    CACHE_TTL_SECONDS,
    CACHE_TTL_MINUTES,
    CACHE_PREFIX_RECOMMENDATIONS,
    CACHE_PREFIX_RATING,
    CACHE_PREFIX_MEDIA_LIST,
    MATERIALIZED_VIEW_REFRESH_MINUTES
)


class TestCacheConfig:
    """Test cache configuration constants."""
    
    def test_cache_ttl_seconds(self):
        """Test cache TTL is 600 seconds (10 minutes)."""
        assert CACHE_TTL_SECONDS == 600
    
    def test_cache_ttl_minutes(self):
        """Test cache TTL in minutes is 10."""
        assert CACHE_TTL_MINUTES == 10
    
    def test_cache_prefixes(self):
        """Test cache key prefixes are defined."""
        assert CACHE_PREFIX_RECOMMENDATIONS == "rec"
        assert CACHE_PREFIX_RATING == "rating"
        assert CACHE_PREFIX_MEDIA_LIST == "media_list"
    
    def test_materialized_view_refresh(self):
        """Test materialized view refresh interval matches cache TTL."""
        assert MATERIALIZED_VIEW_REFRESH_MINUTES == CACHE_TTL_MINUTES
    
    def test_ttl_consistency(self):
        """Test TTL consistency across seconds and minutes."""
        assert CACHE_TTL_SECONDS == CACHE_TTL_MINUTES * 60


class TestDatabaseHelpers:
    """Test database helper functions."""
    
    @patch('utils.database_helpers.get_connection')
    def test_get_user_id_by_name_found(self, mock_get_conn):
        """Test getting user ID when user exists."""
        from utils.database_helpers import get_user_id_by_name
        
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.return_value = mock_cursor
        mock_cursor.fetchone.return_value = {"id": 123}
        mock_get_conn.return_value = mock_conn
        
        result = get_user_id_by_name("testuser")
        
        assert result == 123
        mock_cursor.execute.assert_called_once()
        mock_conn.close.assert_called_once()
    
    @patch('utils.database_helpers.get_connection')
    def test_get_user_id_by_name_not_found(self, mock_get_conn):
        """Test getting user ID when user doesn't exist."""
        from utils.database_helpers import get_user_id_by_name
        
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None
        mock_get_conn.return_value = mock_conn
        
        result = get_user_id_by_name("nonexistent")
        
        assert result is None
        mock_conn.close.assert_called_once()
    
    @patch('utils.database_helpers.get_connection')
    def test_get_media_genre_found(self, mock_get_conn):
        """Test getting media genre when media exists."""
        from utils.database_helpers import get_media_genre
        
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.return_value = mock_cursor
        mock_cursor.fetchone.return_value = {"genre": "scifi"}
        mock_get_conn.return_value = mock_conn
        
        result = get_media_genre("The Matrix")
        
        assert result == "scifi"
        mock_cursor.execute.assert_called_once()
        mock_conn.close.assert_called_once()
    
    @patch('utils.database_helpers.get_connection')
    def test_get_media_genre_not_found(self, mock_get_conn):
        """Test getting media genre when media doesn't exist."""
        from utils.database_helpers import get_media_genre
        
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None
        mock_get_conn.return_value = mock_conn
        
        result = get_media_genre("Nonexistent Media")
        
        assert result is None
        mock_conn.close.assert_called_once()


class TestRedisHelpers:
    """Test Redis helper functions."""
    
    @patch('utils.redis_helpers.redis.from_url')
    def test_get_redis_success(self, mock_redis_from_url):
        """Test getting Redis client successfully."""
        from utils.redis_helpers import get_redis
        
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_redis_from_url.return_value = mock_client
        
        # Clear singleton cache
        import utils.redis_helpers
        utils.redis_helpers._redis_client = None
        
        result = get_redis()
        
        assert result is not None
        mock_client.ping.assert_called_once()
    
    @patch('utils.redis_helpers.redis.from_url')
    def test_get_redis_failure(self, mock_redis_from_url):
        """Test Redis client returns None on connection failure."""
        from utils.redis_helpers import get_redis
        
        # Mock connection failure
        mock_redis_from_url.side_effect = Exception("Connection failed")
        
        # Clear singleton cache to force new connection attempt
        import utils.redis_helpers
        utils.redis_helpers._redis_client = None
        
        # Should catch exception and return None
        result = get_redis()
        assert result is None
    
    @patch('utils.redis_helpers.redis.from_url')
    def test_get_redis_singleton(self, mock_redis_from_url):
        """Test Redis client uses singleton pattern."""
        from utils.redis_helpers import get_redis
        
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_redis_from_url.return_value = mock_client
        
        # Clear singleton cache
        import utils.redis_helpers
        utils.redis_helpers._redis_client = None
        
        client1 = get_redis()
        client2 = get_redis()
        
        assert client1 is client2
        # Should only create Redis instance once
        assert mock_redis_from_url.call_count == 1


class TestInputHelpers:
    """Test input helper functions."""
    
    @patch('utils.input_helpers.ServiceFactory.get_user_service')
    @patch('builtins.input')
    def test_prompt_and_validate_user_found(self, mock_input, mock_get_service):
        """Test prompting for user when user exists."""
        from utils.input_helpers import prompt_and_validate_user
        from models.user import User
        
        mock_input.return_value = "testuser"
        mock_service = Mock()
        mock_service.get_user_by_name.return_value = User("testuser", [])
        mock_get_service.return_value = mock_service
        
        result = prompt_and_validate_user()
        
        assert result is not None
        assert result.name == "testuser"
    
    @patch('utils.input_helpers.ServiceFactory.get_user_service')
    @patch('builtins.input')
    def test_prompt_and_validate_user_not_found(self, mock_input, mock_get_service):
        """Test prompting for user when user doesn't exist."""
        from utils.input_helpers import prompt_and_validate_user
        
        mock_input.return_value = "nonexistent"
        mock_service = Mock()
        mock_service.get_user_by_name.return_value = None
        mock_get_service.return_value = mock_service
        
        result = prompt_and_validate_user()
        
        assert result is None
    
    @patch('builtins.input')
    def test_prompt_for_input_valid(self, mock_input):
        """Test prompting for generic input."""
        from utils.input_helpers import prompt_for_input
        
        mock_input.return_value = "Valid Input"
        result = prompt_for_input("Enter text:")
        
        assert result == "Valid Input"
    
    @patch('builtins.input')
    def test_prompt_for_input_empty_not_allowed(self, mock_input):
        """Test prompt rejects empty input when not allowed."""
        from utils.input_helpers import prompt_for_input
        
        mock_input.return_value = ""
        result = prompt_for_input("Enter text:", allow_empty=False)
        
        assert result is None
