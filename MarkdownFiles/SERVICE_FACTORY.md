# Service Factory Pattern

## Overview

The ServiceFactory implements the **Factory Pattern** with **Singleton** behavior to centralize service creation and manage dependencies across the application.

## Purpose

- **Centralized Service Creation**: Single point for creating all service instances
- **Dependency Management**: Automatically injects required dependencies
- **Singleton Pattern**: Ensures one instance per service (reduces overhead)
- **Clean Code**: Eliminates repetitive service instantiation in scripts

## Architecture

### Before ServiceFactory

```python
# Each script manually creates services
from services.review_service import ReviewService
from services.notification_service import NotificationService

notification_service = NotificationService()
review_service = ReviewService(notification_service=notification_service)
```

Problems:
- Repeated instantiation code in every script
- Manual dependency management
- Multiple instances of same service
- Hard to maintain when dependencies change

### After ServiceFactory

```python
# Scripts use factory
from factory.service_factory import ServiceFactory

review_service = ServiceFactory.get_review_service()
# Dependencies automatically injected!
```

Benefits:
- Single line instantiation
- Automatic dependency injection
- Shared instances (singleton)
- Easy to modify dependencies in one place

## Implementation

### Service Factory Class

```python
class ServiceFactory:
    """
    Factory class for creating and managing service instances.
    Implements singleton pattern for each service type.
    """
    
    # Singleton instances
    _review_service = None
    _user_service = None
    _media_service = None
    _vote_service = None
    _recommendation_service = None
    _notification_service = None
    _cache_service = None
    
    @classmethod
    def get_review_service(cls) -> ReviewService:
        """Get ReviewService instance with dependencies injected."""
        if cls._review_service is None:
            notification_service = cls.get_notification_service()
            cache_service = cls.get_cache_service()
            cls._review_service = ReviewService(
                notification_service=notification_service,
                cache_service=cache_service
            )
        return cls._review_service
```

### Dependency Injection

The factory automatically handles dependencies:

1. **ReviewService** requires:
   - `notification_service` (for Observer pattern)
   - `cache_service` (for Redis caching)

2. **RecommendationService** requires:
   - `user_service` (for user data access)

3. Other services have no dependencies

### Singleton Behavior

```python
# First call creates instance
service1 = ServiceFactory.get_review_service()

# Second call returns same instance
service2 = ServiceFactory.get_review_service()

assert service1 is service2  # True - same object
```

## Usage Examples

### In Scripts

```python
# scripts/add_review.py
from factory.service_factory import ServiceFactory

def main():
    # Get services with one line each
    review_service = ServiceFactory.get_review_service()
    media_service = ServiceFactory.get_media_service()
    user_service = ServiceFactory.get_user_service()
    
    # Use services...
```

### All Available Methods

```python
ServiceFactory.get_review_service()          # ReviewService
ServiceFactory.get_user_service()            # UserService
ServiceFactory.get_media_service()           # MediaService
ServiceFactory.get_vote_service()            # VoteService
ServiceFactory.get_recommendation_service()  # RecommendationService
ServiceFactory.get_notification_service()    # NotificationService
ServiceFactory.get_cache_service()           # Redis
ServiceFactory.get_report_service()          # ReportService (new)
```

### Testing Support

```python
# Reset all singletons for testing
ServiceFactory.reset()

# Create new instances after reset
service = ServiceFactory.get_review_service()
```
Location

**File Location**: `src/factory/service_factory.py`

The ServiceFactory has been moved to a dedicated `factory/` folder to follow proper architectural patterns alongside `ReportFactory`.

## Files Updated

All scripts now use ServiceFactory:

1. **Core Scripts**:
   - `scripts/add_review.py` - Add single review
   - `scripts/bulk_review.py` - Bulk review import
   - `scripts/view_reviews.py` - View reviews with votes

2. **User Scripts**:
   - `scripts/create_user.py` - User creation
   - `scripts/list_users.py` - List all users
   - `scripts/user_activity.py` - View user activity reports (new)
   - `scripts/list_users.py` - List all users

3. **Search & Recommendations**:
   - `scripts/search.py` - Search media
   - `scripts/recommend.py` - Get recommendations
   - `scripts/top_rated.py` - Top-rated media

4. **Utilities**:
   - `scripts/notifications.py` - View notifications
   - `scripts/generate_fake_data.py` - Generate test data
   - `utils/input_helpers.py` - Input validation helpers

## Benefits

### 1. Maintainability
If ReviewService needs a new dependency, update only ServiceFactory:

```python
# Old way: Update 10+ scripts
review_service = ReviewService(notification_service, cache_service, new_dependency)

# New way: Update only ServiceFactory
cls._review_service = ReviewService(
    notification_service=notification_service,
    cache_service=cache_service,
    new_dependency=new_dependency  # Add here only
)
```

### 2. Performance
Singleton pattern reduces overhead:
- Services created once
- Shared database connections
- Cached service state

### 3. Testability
Easy to reset for tests:

```python
def test_review_service():
    ServiceFactory.reset()
    service = ServiceFactory.get_review_service()
    # Test with fresh instance
```

### 4. Consistency
All scripts use services the same way:
- No missed dependencies
- No circular imports
- Uniform initialization

## Design Patterns Used

1. **Factory Pattern**: Encapsulates object creation logic
2. **Singleton Pattern**: Ensures single instance per service
3. **Dependency Injection**: Automatically provides required dependencies
4. **Lazy Initialization**: Services created only when requested

## Related Patterns

- **MediaFactory** (`models/media.py`): Factory for creating different media types (Movie, Song, WebShow)
- **ReportFactory** (`factory/report_factory.py`): Factory for generating user activity reports
- **Observer Pattern**: ReviewService notifies NotificationService (managed by ServiceFactory)
- **Caching**: Redis integration (managed by ServiceFactory)

## Summary

ServiceFactory provides:
- ✅ Centralized service creation
- ✅ Automatic dependency injection
- ✅ Singleton instances
- ✅ Clean, maintainable code
- ✅ Easy testing support
- ✅ Reduced coupling between components
