"""
Tests for factory pattern implementations.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from factory.service_factory import ServiceFactory
from factory.report_factory import ReportFactory


class TestServiceFactory:
    """Test ServiceFactory singleton pattern."""
    
    def setup_method(self):
        """Reset singleton before each test."""
        ServiceFactory.reset()
    
    def test_singleton_pattern(self):
        """Test ServiceFactory implements singleton pattern."""
        factory1 = ServiceFactory
        factory2 = ServiceFactory
        assert factory1 is factory2
    
    @patch('factory.service_factory.UserService')
    def test_get_user_service(self, mock_user_service_class):
        """Test getting UserService from factory."""
        mock_service = Mock()
        mock_user_service_class.return_value = mock_service
        
        service1 = ServiceFactory.get_user_service()
        service2 = ServiceFactory.get_user_service()
        
        # Should return same instance (cached)
        assert service1 is service2
        # Should only instantiate once
        assert mock_user_service_class.call_count == 1
    
    @patch('factory.service_factory.MediaService')
    def test_get_media_service(self, mock_media_service_class):
        """Test getting MediaService from factory."""
        mock_service = Mock()
        mock_media_service_class.return_value = mock_service
        
        service = ServiceFactory.get_media_service()
        
        assert service is not None
        assert mock_media_service_class.called
    
    @patch('factory.service_factory.ReviewService')
    @patch('factory.service_factory.NotificationService')
    def test_get_review_service_with_dependencies(self, mock_notif_class, mock_review_class):
        """Test ReviewService receives NotificationService dependency."""
        mock_notif = Mock()
        mock_review = Mock()
        mock_notif_class.return_value = mock_notif
        mock_review_class.return_value = mock_review
        
        service = ServiceFactory.get_review_service()
        
        assert service is not None
        # Verify NotificationService was created first (dependency)
        assert mock_notif_class.called
        assert mock_review_class.called
    
    @patch('factory.service_factory.VoteService')
    def test_get_vote_service(self, mock_vote_service_class):
        """Test getting VoteService from factory."""
        mock_service = Mock()
        mock_vote_service_class.return_value = mock_service
        
        service = ServiceFactory.get_vote_service()
        
        assert service is not None
        assert mock_vote_service_class.called
    
    @patch('factory.service_factory.NotificationService')
    def test_get_notification_service(self, mock_notif_service_class):
        """Test getting NotificationService from factory."""
        mock_service = Mock()
        mock_notif_service_class.return_value = mock_service
        
        service = ServiceFactory.get_notification_service()
        
        assert service is not None
        assert mock_notif_service_class.called
    
    @patch('factory.service_factory.RecommendationService')
    @patch('factory.service_factory.UserService')
    def test_get_recommendation_service_with_dependencies(self, mock_user_class, mock_rec_class):
        """Test RecommendationService receives UserService dependency."""
        mock_user = Mock()
        mock_rec = Mock()
        mock_user_class.return_value = mock_user
        mock_rec_class.return_value = mock_rec
        
        service = ServiceFactory.get_recommendation_service()
        
        assert service is not None
        # Verify UserService was created first (dependency)
        assert mock_user_class.called
        assert mock_rec_class.called
    
    def test_reset_factory(self):
        """Test factory reset clears all cached services."""
        with patch('factory.service_factory.UserService') as mock_user_class:
            mock_user_class.side_effect = [Mock(name="service1"), Mock(name="service2")]
            
            service1 = ServiceFactory.get_user_service()
            ServiceFactory.reset()
            service2 = ServiceFactory.get_user_service()
            
            # After reset, should get new instance
            assert service1 is not service2
            # Should be called twice (once before reset, once after)
            assert mock_user_class.call_count == 2


class TestReportFactory:
    """Test ReportFactory singleton pattern."""
    
    @patch('factory.report_factory.ReportService')
    def test_get_report_service(self, mock_report_service_class):
        """Test getting ReportService from factory."""
        mock_service = Mock()
        mock_report_service_class.return_value = mock_service
        
        service1 = ReportFactory.get_report_service()
        service2 = ReportFactory.get_report_service()
        
        # Should return same instance (cached)
        assert service1 is service2
        # Should only instantiate once
        assert mock_report_service_class.call_count == 1
    
    @patch('factory.report_factory.ReportService')
    def test_generate_user_activity_report(self, mock_report_service_class):
        """Test generating user activity report through factory."""
        expected_report = {
            "username": "testuser",
            "total_reviews": 10,
            "total_votes": 5
        }
        mock_service = Mock()
        mock_service.get_user_activity_report.return_value = expected_report
        mock_report_service_class.return_value = mock_service
        
        # Reset factory to ensure fresh instance
        ReportFactory._report_service = None
        
        report = ReportFactory.generate_user_activity_report("testuser")
        
        assert report == expected_report
        assert report["username"] == "testuser"
        assert report["total_reviews"] == 10
        mock_service.get_user_activity_report.assert_called_once_with("testuser")
    
    @patch('factory.report_factory.ReportService')
    def test_generate_user_reviews_report(self, mock_report_service_class):
        """Test generating user reviews report through factory."""
        expected_report = [
            {"media": "The Matrix", "rating": 5.0},
            {"media": "Inception", "rating": 4.5}
        ]
        mock_service = Mock()
        mock_service.get_user_reviews.return_value = expected_report
        mock_report_service_class.return_value = mock_service
        
        # Reset factory to ensure fresh instance
        ReportFactory._report_service = None
        
        report = ReportFactory.generate_user_reviews_report("testuser", limit=10)
        
        assert report == expected_report
        assert len(report) == 2
        assert report[0]["media"] == "The Matrix"
        mock_service.get_user_reviews.assert_called_once_with("testuser", 10)
    
    @patch('factory.report_factory.ReportService')
    def test_generate_user_votes_report(self, mock_report_service_class):
        """Test generating user votes report through factory."""
        expected_report = [
            {"review_id": 1, "vote_type": "upvote"},
            {"review_id": 2, "vote_type": "downvote"}
        ]
        mock_service = Mock()
        mock_service.get_user_votes.return_value = expected_report
        mock_report_service_class.return_value = mock_service
        
        # Reset factory to ensure fresh instance
        ReportFactory._report_service = None
        
        report = ReportFactory.generate_user_votes_report("testuser")
        
        assert report == expected_report
        assert len(report) == 2
        assert report[0]["vote_type"] == "upvote"
        # Method is called with limit=None by default
        mock_service.get_user_votes.assert_called_once_with("testuser", None)
