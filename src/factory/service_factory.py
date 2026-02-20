"""
Service Factory Pattern - Centralized service creation with dependency management.

Provides singleton instances of services with proper dependency injection.
"""

from services.review_service import ReviewService
from services.user_service import UserService
from services.media_service import MediaService
from services.vote_service import VoteService
from services.recommendation_service import RecommendationService
from services.notification_service import NotificationService
from services import redis as cache_service


class ServiceFactory:
    """
    Factory Pattern for creating service instances.
    
    Manages service dependencies and provides singleton instances.
    All services are lazily initialized on first access.
    """
    
    # Singleton instances
    _review_service = None
    _user_service = None
    _media_service = None
    _vote_service = None
    _recommendation_service = None
    _notification_service = None
    
    @classmethod
    def get_review_service(cls) -> ReviewService:
        """
        Get ReviewService instance with notification and cache dependencies.
        
        Returns:
            ReviewService: Singleton instance with injected dependencies
        """
        if cls._review_service is None:
            notification_service = cls.get_notification_service()
            cls._review_service = ReviewService(
                notification_service=notification_service,
                cache_service=cache_service
            )
        return cls._review_service
    
    @classmethod
    def get_user_service(cls) -> UserService:
        """
        Get UserService instance.
        
        Returns:
            UserService: Singleton instance
        """
        if cls._user_service is None:
            cls._user_service = UserService()
        return cls._user_service
    
    @classmethod
    def get_media_service(cls) -> MediaService:
        """
        Get MediaService instance.
        
        Returns:
            MediaService: Singleton instance
        """
        if cls._media_service is None:
            cls._media_service = MediaService()
        return cls._media_service
    
    @classmethod
    def get_vote_service(cls) -> VoteService:
        """
        Get VoteService instance.
        
        Returns:
            VoteService: Singleton instance
        """
        if cls._vote_service is None:
            cls._vote_service = VoteService()
        return cls._vote_service
    
    @classmethod
    def get_recommendation_service(cls) -> RecommendationService:
        """
        Get RecommendationService instance with user service dependency.
        
        Returns:
            RecommendationService: Singleton instance with injected dependencies
        """
        if cls._recommendation_service is None:
            user_service = cls.get_user_service()
            cls._recommendation_service = RecommendationService(user_service)
        return cls._recommendation_service
    
    @classmethod
    def get_notification_service(cls) -> NotificationService:
        """
        Get NotificationService instance.
        
        Returns:
            NotificationService: Singleton instance
        """
        if cls._notification_service is None:
            cls._notification_service = NotificationService()
        return cls._notification_service
    
    @classmethod
    def reset(cls):
        """
        Reset all singleton instances.
        
        Useful for testing or when you need fresh service instances.
        """
        cls._review_service = None
        cls._user_service = None
        cls._media_service = None
        cls._vote_service = None
        cls._recommendation_service = None
        cls._notification_service = None
