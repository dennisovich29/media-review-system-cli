"""
Tests for ReportService.
"""

import pytest
from unittest.mock import Mock, patch


class TestReportService:
    """Test ReportService reports."""
    
    @patch('services.report_service.get_connection')
    def test_get_user_activity_report(self, mock_get_conn, mock_db_connection):
        """Test generating user activity report."""
        from services.report_service import ReportService
        
        mock_get_conn.return_value = mock_db_connection
        # Need more fetchone calls for complete report
        mock_db_connection.cursor().execute.return_value.fetchone.side_effect = [
            {"id": 1, "name": "testuser"},  # User info
            {  # Review stats
                "total_reviews": 5,
                "avg_rating_given": 4.2,
                "min_rating": 3.0,
                "max_rating": 5.0,
                "total_upvotes_received": 20,
                "total_downvotes_received": 2,
                "net_score": 18
            },
            {"total_votes_cast": 15, "upvotes_cast": 10, "downvotes_cast": 5}  # Voting activity
        ]
        mock_db_connection.cursor().execute.return_value.fetchall.side_effect = [
            [{"genre": "scifi"}, {"genre": "action"}],  # Subscriptions
            [  # Reviews
                {
                    "id": 1,
                    "media_name": "The Matrix",
                    "rating": 4.5,
                    "comment": "Great!",
                    "created_at": "2024-01-01",
                    "upvotes": 10,
                    "downvotes": 1,
                    "net_score": 9
                }
            ],
            [{"review_id": 1, "vote_type": "upvote", "voted_at": "2024-01-15", "media_name": "Movie1", "review_author": "user1"}],  # votes_cast
            [{"media_type": "Movie", "count": 3}]  # media types
        ]
        
        service = ReportService()
        report = service.get_user_activity_report("testuser")
        
        assert report is not None
        assert report["user"]["name"] == "testuser"
        assert report["review_stats"]["total_reviews"] == 5
    
    @patch('services.report_service.get_connection')
    def test_get_user_activity_report_not_found(self, mock_get_conn, mock_db_connection):
        """Test report for non-existent user."""
        from services.report_service import ReportService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchone.return_value = None
        
        service = ReportService()
        report = service.get_user_activity_report("nonexistent")
        
        assert report is None
    
    @patch('services.report_service.get_connection')
    def test_get_user_reviews(self, mock_get_conn, mock_db_connection):
        """Test getting user's reviews."""
        from services.report_service import ReportService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {
                "id": 1,
                "media_name": "The Matrix",
                "rating": 4.5,
                "comment": "Great!",
                "created_at": "2024-01-01",
                "upvotes": 10,
                "downvotes": 1,
                "net_score": 9
            },
            {
                "id": 2,
                "media_name": "Inception",
                "rating": 4.0,
                "comment": "Good!",
                "created_at": "2024-01-02",
                "upvotes": 8,
                "downvotes": 0,
                "net_score": 8
            }
        ]
        
        service = ReportService()
        reviews = service.get_user_reviews("testuser", limit=10)
        
        assert len(reviews) == 2
        assert reviews[0]["media_name"] == "The Matrix"
        assert reviews[0]["rating"] == 4.5
        assert reviews[0]["id"] == 1
    
    @patch('services.report_service.get_connection')
    def test_get_user_votes(self, mock_get_conn, mock_db_connection):
        """Test getting user's voting history."""
        from services.report_service import ReportService
        
        mock_get_conn.return_value = mock_db_connection
        mock_db_connection.cursor().execute.return_value.fetchall.return_value = [
            {
                "review_id": 1,
                "vote_type": "upvote",
                "media_name": "The Matrix",
                "review_author": "alice",
                "voted_at": "2024-01-01",
                "rating": 5
            },
            {
                "review_id": 2,
                "vote_type": "downvote",
                "media_name": "Inception",
                "review_author": "bob",
                "voted_at": "2024-01-02",
                "rating": 4
            }
        ]
        
        service = ReportService()
        votes = service.get_user_votes("testuser")
        
        assert len(votes) == 2
        assert votes[0]["vote_type"] == "upvote"
        assert votes[1]["vote_type"] == "downvote"

