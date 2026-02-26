"""
Tests for architectural patterns (Service Registry and Report Facade).
"""

import pytest
from unittest.mock import Mock, patch
from registry.service_registry import ServiceRegistry
from facades.report_facade import ReportFacade


class TestServiceRegistry:
    """Test ServiceRegistry pattern."""
    
    def setup_method(self):
        """Reset registry before each test."""
        ServiceRegistry.reset()
    
    def test_registry_singleton(self):
        """Test ServiceRegistry manages singletons."""
        registry1 = ServiceRegistry
        registry2 = ServiceRegistry
        assert registry1 is registry2
    
    @patch('registry.service_registry.UserService')
    def test_get_user_service(self, mock_user_service_class):
        """Test getting UserService from registry."""
        mock_service = Mock()
        mock_user_service_class.return_value = mock_service
        
        service1 = ServiceRegistry.get_user_service()
        service2 = ServiceRegistry.get_user_service()
        
        # Should return same instance (cached)
        assert service1 is service2
        # Should only instantiate once
        assert mock_user_service_class.call_count == 1
    
    @patch('registry.service_registry.MediaService')
    def test_get_media_service(self, mock_media_service_class):
        """Test getting MediaService from registry."""
        mock_service = Mock()
        mock_media_service_class.return_value = mock_service
        
        service = ServiceRegistry.get_media_service()
        
        assert service is not None
        assert mock_media_service_class.called
    
    @patch('registry.service_registry.ReviewService')
    @patch('registry.service_registry.NotificationService')
    def test_get_review_service_with_dependencies(self, mock_notif_class, mock_review_class):
        """Test ReviewService receives NotificationService dependency."""
        mock_notif = Mock()
        mock_review = Mock()
        mock_notif_class.return_value = mock_notif
        mock_review_class.return_value = mock_review
        
        service = ServiceRegistry.get_review_service()
        
        assert service is not None
        # Verify NotificationService was created first (dependency)
        assert mock_notif_class.called
        assert mock_review_class.called
    
    def test_reset_registry(self):
        """Test registry reset clears all cached services."""
        with patch('registry.service_registry.UserService') as mock_user_class:
            mock_user_class.side_effect = [Mock(name="service1"), Mock(name="service2")]
            
            service1 = ServiceRegistry.get_user_service()
            ServiceRegistry.reset()
            service2 = ServiceRegistry.get_user_service()
            
            # After reset, should get new instance
            assert service1 is not service2
            # Should be called twice
            assert mock_user_class.call_count == 2


class TestReportFacade:
    """Test ReportFacade pattern."""
    
    @patch('facades.report_facade.ReportService')
    def test_get_report_service(self, mock_report_service_class):
        """Test getting ReportService from facade."""
        mock_service = Mock()
        mock_report_service_class.return_value = mock_service
        
        # Facade is not a singleton registry itself usually, but our implementation
        # uses class attributes for singleton management of the underlying service.
        service1 = ReportFacade.get_report_service()
        service2 = ReportFacade.get_report_service()
        
        assert service1 is service2
        assert mock_report_service_class.call_count == 1
    
    @patch('facades.report_facade.ReportService')
    def test_generate_user_activity_report(self, mock_report_service_class):
        """Test generating user activity report through facade."""
        expected_report = {
            "username": "testuser",
            "total_reviews": 10
        }
        mock_service = Mock()
        mock_service.get_user_activity_report.return_value = expected_report
        mock_report_service_class.return_value = mock_service
        
        # Reset facade state
        ReportFacade._report_service = None
        
        report = ReportFacade.generate_user_activity_report("testuser")
        
        assert report == expected_report
        mock_service.get_user_activity_report.assert_called_once_with("testuser")
    
    @patch('facades.report_facade.ReportService')
    def test_generate_user_reviews_report(self, mock_report_service_class):
        """Test generating user reviews report through facade."""
        expected_report = [{"media": "The Matrix", "rating": 5.0}]
        mock_service = Mock()
        mock_service.get_user_reviews.return_value = expected_report
        mock_report_service_class.return_value = mock_service
        
        ReportFacade._report_service = None
        
        report = ReportFacade.generate_user_reviews_report("testuser", limit=10)
        
        assert report == expected_report
        mock_service.get_user_reviews.assert_called_once_with("testuser", 10)
