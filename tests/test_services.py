"""
Tests for service layer (basic coverage).
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from models.user import User
from models.review import Review


class TestUserService:
    """Test UserService."""
    
    @patch('services.user_service.get_connection')
    def test_create_user_success(self, mock_get_conn, mock_db_connection):
        """Test creating a user successfully."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = {"id": 1, "name": "newuser"}
        
        service = UserService()
        user = service.create_user("newuser", ["action", "drama"])
        
        assert user.name == "newuser"
        assert mock_db_connection.commit.called
    
    @patch('services.user_service.get_connection')
    def test_get_user_by_name_found(self, mock_get_conn, mock_db_connection, sample_user_data):
        """Test getting user by name when exists."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = sample_user_data
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"genre": "action"},
            {"genre": "scifi"}
        ]
        
        service = UserService()
        user = service.get_user_by_name("testuser")
        
        assert user is not None
        assert user.name == "testuser"
    
    @patch('services.user_service.get_connection')
    def test_get_user_by_name_not_found(self, mock_get_conn, mock_db_connection):
        """Test getting user by name when doesn't exist."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = None
        
        service = UserService()
        user = service.get_user_by_name("nonexistent")
        
        assert user is None


class TestMediaService:
    """Test MediaService."""
    
    @patch('services.media_service.get_connection')
    def test_add_media_success(self, mock_get_conn, mock_db_connection):
        """Test adding media successfully."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = {
            "id": 1,
            "name": "The Matrix",
            "genre": "scifi",
            "media_type": "movie",
            "creator": "Wachowski",
            "studio": "Warner Bros",
            "release_year": 1999,
            "seasons": 0
        }
        
        service = MediaService()
        media = service.add_media(
            "movie",
            "The Matrix",
            "scifi",
            creator="Wachowski",
            studio="Warner Bros",
            release_year=1999
        )
        
        assert media.name == "The Matrix"
        assert media.media_type == "movie"
        assert mock_db_connection.commit.called
    
    @patch('services.media_service.get_connection')
    def test_search_by_title(self, mock_get_conn, mock_db_connection, sample_media_data):
        """Test searching media by title."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [sample_media_data]
        
        service = MediaService()
        results = service.search_by_title("Matrix")
        
        assert len(results) == 1
        assert results[0].name == "The Matrix"


class TestReviewService:
    """Test ReviewService."""
    
    @patch('services.review_service.get_connection')
    def test_add_review_success(self, mock_get_conn, mock_db_connection, mock_redis_client):
        """Test adding review successfully."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        # First call returns just the id, second call returns full row
        mock_db_connection.cursor().execute.return_value.fetchone.side_effect = [
            {"id": 1},  # RETURNING id
            {  # SELECT * full row
                "id": 1,
                "media_name": "The Matrix",
                "user_name": "testuser",
                "rating": 4.5,
                "comment": "Great!",
                "upvotes": 0,
                "downvotes": 0,
                "created_at": None
            }
        ]
        
        mock_notification_service = Mock()
        mock_notification_service.notify_new_review.return_value = 2
        
        service = ReviewService(mock_notification_service, mock_redis_client)
        review = service.add_review("The Matrix", "testuser", 4.5, "Great!")
        
        assert review.media_name == "The Matrix"
        assert mock_db_connection.commit.called
        # Observer pattern: notification service called
        assert mock_notification_service.notify_new_review.called
    
    @patch('services.review_service.get_connection')
    def test_get_reviews_for_media(self, mock_get_conn, mock_db_connection, sample_review_data):
        """Test getting all reviews for a media."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [sample_review_data]
        
        service = ReviewService(Mock(), None)
        reviews = service.get_reviews_for_media("The Matrix")
        
        assert len(reviews) == 1
        assert reviews[0].media_name == "The Matrix"


class TestVoteService:
    """Test VoteService."""
    
    @patch('services.vote_service.get_connection')
    def test_upvote_review_success(self, mock_get_conn, mock_db_connection):
        """Test upvoting a review successfully."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        # Mock the sequence: check review exists, check existing vote, get updated counts
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.side_effect = [
            {"id": 1, "user_name": "author"},  # First: review exists check
            None,  # Second: no existing vote
            {"upvotes": 6, "downvotes": 1}  # Third: get updated stats
        ]
        
        service = VoteService()
        result = service.upvote_review(review_id=1, user_name="voter")
        
        assert result["success"] is True
        assert result["upvotes"] == 6
        assert result["downvotes"] == 1
        assert result["net_score"] == 5
        assert mock_db_connection.commit.called
    
    @patch('services.vote_service.get_connection')
    def test_downvote_review_success(self, mock_get_conn, mock_db_connection):
        """Test downvoting a review successfully."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        # Mock the sequence: check review exists, check existing vote, get updated counts
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.side_effect = [
            {"id": 1, "user_name": "author"},  # First: review exists check
            None,  # Second: no existing vote
            {"upvotes": 5, "downvotes": 2}  # Third: get updated stats
        ]
        
        service = VoteService()
        result = service.downvote_review(review_id=1, user_name="voter")
        
        assert result["success"] is True
        assert result["upvotes"] == 5
        assert result["downvotes"] == 2
        assert result["net_score"] == 3
        assert mock_db_connection.commit.called


class TestNotificationService:
    """Test NotificationService (Observer pattern)."""
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_media_genre')
    @patch('utils.redis_helpers.get_redis')
    def test_notify_new_review(self, mock_redis, mock_get_genre, mock_get_conn, mock_db_connection):
        """Test notifying subscribed users of new review."""
        from services.notification_service import NotificationService
        
        mock_get_conn.return_value = mock_db_connection
        mock_get_genre.return_value = "scifi"
        mock_redis.return_value = None
        
        # Mock finding 2 subscribed users
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"id": 1},
            {"id": 2}
        ]
        
        service = NotificationService()
        count = service.notify_new_review("The Matrix", "testuser", 4.5)
        
        assert count == 2
        # Should have inserted 2 notifications
        assert mock_db_connection.cursor().execute.call_count >= 2
        assert mock_db_connection.commit.called
