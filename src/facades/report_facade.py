"""Report Facade - Simplified interface for generating reports."""
from typing import Dict, Any
from services.report_service import ReportService


class ReportFacade:
    """
    Facade class for report generation.
    Provides a simplified interface for complex reporting analytics.
    """
    
    _report_service = None
    
    @classmethod
    def get_report_service(cls) -> ReportService:
        """Get ReportService singleton instance."""
        if cls._report_service is None:
            cls._report_service = ReportService()
        return cls._report_service
    
    @classmethod
    def generate_user_activity_report(cls, user_name: str) -> Dict[str, Any]:
        """
        Generate user activity report.
        
        Args:
            user_name: Username to generate report for
            
        Returns:
            Comprehensive activity report dictionary
        """
        report_service = cls.get_report_service()
        return report_service.get_user_activity_report(user_name)
    
    @classmethod
    def generate_user_reviews_report(cls, user_name: str, limit: int = None):
        """
        Generate report of user's reviews.
        
        Args:
            user_name: Username to get reviews for
            limit: Maximum number of reviews to return
            
        Returns:
            List of review dictionaries
        """
        report_service = cls.get_report_service()
        return report_service.get_user_reviews(user_name, limit)
    
    @classmethod
    def generate_user_votes_report(cls, user_name: str, limit: int = None):
        """
        Generate report of user's voting activity.
        
        Args:
            user_name: Username to get votes for
            limit: Maximum number of votes to return
            
        Returns:
            List of vote dictionaries
        """
        report_service = cls.get_report_service()
        return report_service.get_user_votes(user_name, limit)
    
    @classmethod
    def reset(cls):
        """Reset facade singleton for testing."""
        cls._report_service = None
