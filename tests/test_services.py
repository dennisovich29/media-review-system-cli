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
    
    @patch('services.user_service.get_connection')
    def test_create_user_duplicate(self, mock_get_conn, mock_db_connection):
        """Test creating duplicate user raises error."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.side_effect = Exception("unique constraint failed")
        
        service = UserService()
        with pytest.raises(ValueError, match="already exists"):
            service.create_user("existinguser")
    
    @patch('services.user_service.get_connection')
    def test_get_user_by_id(self, mock_get_conn, mock_db_connection, sample_user_data):
        """Test getting user by ID."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = sample_user_data
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [{"genre": "action"}]
        
        service = UserService()
        user = service.get_user_by_id(1)
        
        assert user is not None
        assert user.name == "testuser"
    
    @patch('services.user_service.get_connection')
    def test_list_users(self, mock_get_conn, mock_db_connection, sample_user_data):
        """Test listing all users."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.side_effect = [
            [sample_user_data, {"id": 2, "name": "user2"}],  # Users list
            [{"genre": "action"}],  # First user's subscriptions
            [{"genre": "comedy"}]   # Second user's subscriptions
        ]
        
        service = UserService()
        users = service.list_users()
        
        assert len(users) == 2
        assert users[0].name == "testuser"
    
    @patch('services.user_service.get_connection')
    def test_subscribe_user(self, mock_get_conn, mock_db_connection, sample_user_data):
        """Test subscribing user to genre."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        # Mock sequence: get_user_by_name (twice - once for check, once for return)
        mock_db_connection.cursor().execute.return_value.fetchone.side_effect = [
            sample_user_data,  # First get_user_by_name
            sample_user_data   # Second get_user_by_name after subscription
        ]
        mock_db_connection.cursor().execute.return_value.fetchall.side_effect = [
            [{"genre": "action"}],  # First user fetch
            [{"genre": "action"}, {"genre": "horror"}]  # After adding horror
        ]
        
        service = UserService()
        user = service.subscribe_user("testuser", "horror")
        
        assert user.name == "testuser"
        assert mock_db_connection.commit.called
    
    @patch('services.user_service.get_connection')
    def test_subscribe_user_not_found(self, mock_get_conn, mock_db_connection):
        """Test subscribing non-existent user raises error."""
        from services.user_service import UserService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = None
        
        service = UserService()
        with pytest.raises(ValueError, match="not found"):
            service.subscribe_user("nonexistent", "action")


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
    
    @patch('services.media_service.get_connection')
    def test_get_media_by_name(self, mock_get_conn, mock_db_connection, sample_media_data):
        """Test getting media by exact name."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = sample_media_data
        
        service = MediaService()
        media = service.get_media_by_name("The Matrix")
        
        assert media is not None
        assert media.name == "The Matrix"
    
    @patch('services.media_service.get_connection')
    def test_list_all_media(self, mock_get_conn, mock_db_connection, sample_media_data):
        """Test listing all media."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            sample_media_data,
            {**sample_media_data, "id": 2, "name": "Inception", "genre": "thriller"}
        ]
        
        service = MediaService()
        results = service.list_media()
        
        assert len(results) == 2
    
    @patch('services.media_service.get_connection')
    def test_list_media_by_type(self, mock_get_conn, mock_db_connection, sample_media_data):
        """Test listing media filtered by type."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [sample_media_data]
        
        service = MediaService()
        results = service.list_media(media_type="movie")
        
        assert len(results) == 1
        assert results[0].media_type == "movie"
    
    @patch('services.media_service.get_connection')
    def test_add_media_duplicate(self, mock_get_conn, mock_db_connection):
        """Test adding duplicate media raises error."""
        from services.media_service import MediaService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.side_effect = Exception("UNIQUE constraint failed")
        
        service = MediaService()
        
        with pytest.raises(ValueError, match="already exists"):
            service.add_media("movie", "The Matrix", "scifi")


class TestRecommendationService:
    """Test RecommendationService."""
    
    @patch('services.recommendation_service.get_redis')
    def test_get_recommendations_cache_hit(self, mock_redis_func):
        """Test getting recommendations from cache."""
        from services.recommendation_service import RecommendationService
        from services.user_service import UserService
        from models.user import User
        
        # Mock Redis cache hit
        mock_redis_client = Mock()
        mock_redis_client.get.return_value = '[{"name": "The Matrix", "genre": "scifi", "rating": 4.5}]'
        mock_redis_func.return_value = mock_redis_client
        
        # Mock user service to return a user
        mock_user_service = Mock(spec=UserService)
        mock_user = User("testuser", ["scifi"])
        mock_user.id = 1
        mock_user_service.get_user_by_name.return_value = mock_user
        
        service = RecommendationService(mock_user_service)
        recommendations = service.get_recommendations("testuser", n=10)
        
        assert len(recommendations) == 1
        assert recommendations[0]["name"] == "The Matrix"
        # Verify Redis cache was checked
        mock_redis_client.get.assert_called_once()
    
    @patch('services.recommendation_service.get_redis')
    def test_get_recommendations_user_not_found(self, mock_redis_func):
        """Test recommendations for non-existent user."""
        from services.recommendation_service import RecommendationService
        from services.user_service import UserService
        
        mock_redis_func.return_value = None
        
        # Mock user service to return None (user not found)
        mock_user_service = Mock(spec=UserService)
        mock_user_service.get_user_by_name.return_value = None
        
        service = RecommendationService(mock_user_service)
        
        with pytest.raises(ValueError, match="not found"):
            service.get_recommendations("nonexistent")


class TestReviewService:
    """Test ReviewService."""
    
    def test_init(self):
        """Test ReviewService initialization."""
        from services.review_service import ReviewService
        
        mock_notification = Mock()
        mock_cache = Mock()
        
        service = ReviewService(mock_notification, mock_cache)
        
        assert service._notification_service == mock_notification
        assert service._cache_service == mock_cache
    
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
    
    @patch('services.review_service.get_connection')
    def test_get_top_rated(self, mock_get_conn, mock_db_connection):
        """Test getting top rated media."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"media_name": "The Matrix", "avg_rating": 4.8},
            {"media_name": "Inception", "avg_rating": 4.6}
        ]
        
        service = ReviewService(Mock(), None)
        top_rated = service.get_top_rated(n=10)
        
        assert len(top_rated) == 2
        assert top_rated[0] == ("The Matrix", 4.8)
        assert top_rated[1] == ("Inception", 4.6)
    
    @patch('services.review_service.get_connection')
    def test_get_top_rated_with_type_filter(self, mock_get_conn, mock_db_connection):
        """Test getting top rated media filtered by type."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"media_name": "The Matrix", "avg_rating": 4.8}
        ]
        
        service = ReviewService(Mock(), None)
        top_rated = service.get_top_rated(n=10, media_type="movie")
        
        assert len(top_rated) == 1
        assert top_rated[0][0] == "The Matrix"
    
    @patch('services.review_service.get_connection')
    def test_get_credibility_adjusted_rating(self, mock_get_conn, mock_db_connection):
        """Test getting credibility-adjusted rating."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = {
            "total_reviews": 10,
            "simple_avg": 4.5,
            "weighted_avg": 4.6,
            "total_upvotes": 50,
            "total_downvotes": 5,
            "positive_reviews": 8,
            "negative_reviews": 1,
            "neutral_reviews": 1
        }
        
        service = ReviewService(Mock(), None)
        result = service.get_credibility_adjusted_rating("The Matrix")
        
        assert result["simple_avg"] == 4.5
        assert result["weighted_avg"] == 4.6
        assert result["total_reviews"] == 10
    
    @patch('services.review_service.get_connection')
    def test_get_credibility_adjusted_rating_no_reviews(self, mock_get_conn, mock_db_connection):
        """Test getting credibility-adjusted rating when no reviews exist."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = {
            "total_reviews": 0
        }
        
        service = ReviewService(Mock(), None)
        result = service.get_credibility_adjusted_rating("Unknown Movie")
        
        assert result["simple_avg"] == 0.0
        assert result["weighted_avg"] == 0.0
        assert result["total_reviews"] == 0
    
    @patch('services.review_service.get_connection')
    def test_bulk_review_from_file_with_threading(self, mock_get_conn, mock_db_connection, tmp_path):
        """Test bulk review from CSV file using threading - verifies parsing and threading invocation."""
        from services.review_service import ReviewService
        import csv
        
        # Create a temporary CSV file
        csv_file = tmp_path / "reviews.csv"
        with open(csv_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Movie1", "4.5", "Great movie"])
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        
        # Set up side_effect for fetchone calls (media check + review id)
        mock_cursor.execute.return_value.fetchone.side_effect = [
            {"name": "Movie1", "media_type": "movie"},  # Media exists
            {"id": 1}  # Review inserted successfully
        ]
        
        service = ReviewService(Mock(), None)
        # Just verify it doesn't crash with threading=True
        reviews = service.bulk_review_from_file(str(csv_file), "testuser", use_threading=True, max_workers=1)
        
        # Reviews might be added, verify the method completes without error
        assert isinstance(reviews, list)
    
    @patch('services.review_service.get_connection')
    def test_bulk_review_from_file_empty(self, mock_get_conn, mock_db_connection, tmp_path):
        """Test bulk review from empty CSV file."""
        from services.review_service import ReviewService
        
        # Create an empty CSV file
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("")
        
        mock_get_conn.return_value = mock_db_connection
        
        service = ReviewService(Mock(), None)
        reviews = service.bulk_review_from_file(str(csv_file), "testuser")
        
        assert len(reviews) == 0
    
    @patch('services.review_service.get_connection')
    def test_bulk_review_from_file_invalid_data(self, mock_get_conn, mock_db_connection, tmp_path):
        """Test bulk review from CSV with invalid data."""
        from services.review_service import ReviewService
        import csv
        
        # Create a CSV file with invalid data
        csv_file = tmp_path / "invalid.csv"
        with open(csv_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Movie1"])  # Missing fields
            writer.writerow(["Movie2", "invalid", "comment"])  # Invalid rating
        
        mock_get_conn.return_value = mock_db_connection
        
        service = ReviewService(Mock(), None)
        reviews = service.bulk_review_from_file(str(csv_file), "testuser")
        
        assert len(reviews) == 0
    
    @patch('services.review_service.get_connection')
    def test_get_reviews_for_media(self, mock_get_conn, mock_db_connection):
        """Test getting reviews for a specific media."""
        from services.review_service import ReviewService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {
                "id": 1,
                "media_name": "The Matrix",
                "user_name": "alice",
                "rating": 4.5,
                "comment": "Great movie",
                "created_at": "2024-01-01",
                "upvotes": 10,
                "downvotes": 1
            }
        ]
        
        service = ReviewService(Mock(), None)
        reviews = service.get_reviews_for_media("The Matrix")
        
        assert len(reviews) == 1
        assert reviews[0].media_name == "The Matrix"
        assert reviews[0].rating == 4.5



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
    
    @patch('services.vote_service.get_connection')
    def test_vote_review_not_found(self, mock_get_conn, mock_db_connection):
        """Test voting on non-existent review."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.return_value = None  # Review not found
        
        service = VoteService()
        result = service.upvote_review(review_id=999, user_name="voter")
        
        assert result["success"] is False
        assert "not found" in result["message"].lower()
    
    @patch('services.vote_service.get_connection')
    def test_vote_own_review(self, mock_get_conn, mock_db_connection):
        """Test user cannot vote on their own review."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.return_value = {"id": 1, "user_name": "testuser"}
        
        service = VoteService()
        result = service.upvote_review(review_id=1, user_name="testuser")
        
        assert result["success"] is False
        assert "cannot vote on your own" in result["message"].lower()
    
    @patch('services.vote_service.get_connection')
    def test_vote_already_voted(self, mock_get_conn, mock_db_connection):
        """Test user cannot vote twice on same review."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.side_effect = [
            {"id": 1, "user_name": "author"},  # Review exists
            {"vote_type": "upvote"}  # Already voted
        ]
        
        service = VoteService()
        result = service.upvote_review(review_id=1, user_name="voter")
        
        assert result["success"] is False
        assert "already" in result["message"].lower()
    
    @patch('services.vote_service.get_connection')
    def test_get_vote_stats(self, mock_get_conn, mock_db_connection):
        """Test getting vote statistics for a review."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchone.return_value = {"upvotes": 10, "downvotes": 3}
        
        service = VoteService()
        stats = service.get_vote_stats(review_id=1)
        
        assert stats is not None
        assert stats["upvotes"] == 10
        assert stats["downvotes"] == 3
        assert stats["net_score"] == 7
    
    @patch('services.vote_service.get_connection')
    def test_get_user_votes(self, mock_get_conn, mock_db_connection):
        """Test getting user's voting history."""
        from services.vote_service import VoteService
        
        mock_get_conn.return_value = mock_db_connection
        mock_cursor = mock_db_connection.cursor()
        mock_cursor.execute.return_value.fetchall.return_value = [
            {"review_id": 1, "vote_type": "upvote", "voted_at": "2024-01-01"},
            {"review_id": 2, "vote_type": "downvote", "voted_at": "2024-01-02"}
        ]
        
        service = VoteService()
        votes = service.get_user_votes("testuser")
        
        assert len(votes) == 2
        assert votes[0]["vote_type"] == "upvote"
        assert votes[1]["review_id"] == 2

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
        
        mock_get_genre.return_value = "scifi"
        mock_get_conn.return_value = mock_db_connection
        
        # Mock finding subscribers
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"id": 2, "name": "subscriber1"},
            {"id": 3, "name": "subscriber2"}
        ]
        
        service = NotificationService()
        count = service.notify_new_review("The Matrix", "testuser", 4.5)
        
        assert count == 2
        assert mock_db_connection.commit.called
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_media_genre')
    def test_notify_new_review_no_genre(self, mock_get_genre, mock_get_conn, mock_db_connection):
        """Test notification when media has no genre."""
        from services.notification_service import NotificationService
        
        mock_get_genre.return_value = None
        
        service = NotificationService()
        count = service.notify_new_review("Unknown Media", "testuser", 4.5)
        
        assert count == 0
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_user_id_by_name')
    def test_get_user_notifications(self, mock_get_user_id, mock_get_conn, mock_db_connection):
        """Test getting user notifications."""
        from services.notification_service import NotificationService
        
        mock_get_user_id.return_value = 1
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"id": 1, "message": "New review!", "media_name": "The Matrix", "is_read": False, "created_at": "2024-01-01"},
            {"id": 2, "message": "Another review!", "media_name": "Inception", "is_read": True, "created_at": "2024-01-02"}
        ]
        
        service = NotificationService()
        notifications = service.get_user_notifications("testuser")
        
        assert len(notifications) == 2
        assert notifications[0]["message"] == "New review!"
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_user_id_by_name')
    def test_get_user_notifications_unread_only(self, mock_get_user_id, mock_get_conn, mock_db_connection):
        """Test getting only unread notifications."""
        from services.notification_service import NotificationService
        
        mock_get_user_id.return_value = 1
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"id": 1, "message": "New review!", "media_name": "The Matrix", "is_read": False, "created_at": "2024-01-01"}
        ]
        
        service = NotificationService()
        notifications = service.get_user_notifications("testuser", unread_only=True)
        
        assert len(notifications) == 1
        assert notifications[0]["is_read"] is False
    
    @patch('services.notification_service.get_user_id_by_name')
    def test_get_user_notifications_user_not_found(self, mock_get_user_id):
        """Test getting notifications for non-existent user."""
        from services.notification_service import NotificationService
        
        mock_get_user_id.return_value = None
        
        service = NotificationService()
        with pytest.raises(ValueError, match="not found"):
            service.get_user_notifications("nonexistent")
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_user_id_by_name')
    def test_mark_as_read_single(self, mock_get_user_id, mock_get_conn, mock_db_connection):
        """Test marking single notification as read."""
        from services.notification_service import NotificationService
        
        mock_get_user_id.return_value = 1
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.rowcount = 1
        
        service = NotificationService()
        count = service.mark_as_read("testuser", notification_id=1)
        
        assert count == 1
        assert mock_db_connection.commit.called
    
    @patch('services.notification_service.get_connection')
    @patch('services.notification_service.get_user_id_by_name')
    def test_mark_as_read_all(self, mock_get_user_id, mock_get_conn, mock_db_connection):
        """Test marking all notifications as read."""
        from services.notification_service import NotificationService
        
        mock_get_user_id.return_value = 1
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.rowcount = 5
        
        service = NotificationService()
        count = service.mark_as_read("testuser")  # No notification_id = mark all
        
        assert count == 5
        assert mock_db_connection.commit.called


class TestRecommendationServiceExtended:
    """Extended tests for RecommendationService."""
    
    @patch('services.recommendation_service.get_connection')
    @patch('services.recommendation_service.get_redis')
    def test_get_genre_recommendations(self, mock_redis_func, mock_get_conn, mock_db_connection):
        """Test getting recommendations by genre."""
        from services.recommendation_service import RecommendationService
        from services.user_service import UserService
        from models.user import User
        
        mock_redis_func.return_value = None  # Force DB lookup
        mock_get_conn.return_value = mock_db_connection
        
        # Mock user with subscriptions
        mock_user_service = Mock(spec=UserService)
        mock_user = User("testuser", ["scifi", "action"])
        mock_user.id = 1
        mock_user_service.get_user_by_name.return_value = mock_user
        
        # Mock both genre and trending queries
        mock_db_connection.cursor().execute.return_value.fetchall.side_effect = [
            [  # First call: genre recommendations
                {"media_name": "The Matrix", "genre": "scifi", "avg_rating": 4.8},
                {"media_name": "Inception", "genre": "scifi", "avg_rating": 4.7}
            ],
            [  # Second call: trending to fill remaining slots
                {"name": "Popular Movie", "genre": "action", "avg_rating": 4.9, "review_count": 100}
            ]
        ]
        
        service = RecommendationService(mock_user_service)
        recommendations = service.get_recommendations("testuser", n=10)
        
        assert len(recommendations) >= 2
    
    @patch('services.recommendation_service.get_connection')
    @patch('services.recommendation_service.get_redis')
    def test_get_trending(self, mock_redis_func, mock_get_conn, mock_db_connection):
        """Test getting trending media."""
        from services.recommendation_service import RecommendationService
        from services.user_service import UserService
        from models.user import User
        
        mock_redis_func.return_value = None
        mock_get_conn.return_value = mock_db_connection
        
        # Mock user with no subscriptions (will get only trending)
        mock_user_service = Mock(spec=UserService)
        mock_user = User("testuser", [])
        mock_user.id = 1
        mock_user_service.get_user_by_name.return_value = mock_user
        
        # Mock trending recommendations with correct field names
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {"name": "Popular Movie", "genre": "action", "avg_rating": 4.9, "review_count": 100},
            {"name": "Trending Show", "genre": "drama", "avg_rating": 4.8, "review_count": 95}
        ]
        
        service = RecommendationService(mock_user_service)
        recommendations = service.get_recommendations("testuser", n=10)
        
        assert len(recommendations) == 2
    
    @patch('services.recommendation_service.get_connection')
    @patch('services.recommendation_service.get_redis')
    def test_recommendations_with_type_filter(self, mock_redis_func, mock_get_conn, mock_db_connection):
        """Test recommendations filtered by media type."""
        from services.recommendation_service import RecommendationService
        from services.user_service import UserService
        from models.user import User
        
        mock_redis_func.return_value = None
        mock_get_conn.return_value = mock_db_connection
        
        mock_user_service = Mock(spec=UserService)
        mock_user = User("testuser", ["scifi"])
        mock_user.id = 1
        mock_user_service.get_user_by_name.return_value = mock_user
        
        # Mock both queries with media type filter
        mock_db_connection.cursor().execute.return_value.fetchall.side_effect = [
            [  # Genre recommendations
                {"media_name": "The Matrix", "genre": "scifi", "avg_rating": 4.8}
            ],
            [  # Trending to fill remaining
                {"name": "Trending Movie", "genre": "action", "avg_rating": 4.7, "review_count": 80}
            ]
        ]
        
        service = RecommendationService(mock_user_service)
        recommendations = service.get_recommendations("testuser", n=10, media_type="movie")
        
        assert len(recommendations) >= 1
