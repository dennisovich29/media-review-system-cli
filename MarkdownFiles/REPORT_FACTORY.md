# Report Factory Pattern

## Overview

The ReportFactory implements the **Factory Pattern** to generate comprehensive user activity reports. It provides a centralized way to create formatted reports for different aspects of user behavior in the review system.

## Purpose

- **Centralized Report Generation**: Single point for creating all report types
- **Factory Pattern**: Encapsulates report creation logic
- **Clean API**: Simple interface for generating complex reports
- **Extensibility**: Easy to add new report types

## Location

**File Location**: `src/factory/report_factory.py`

## Architecture

### Report Types

1. **User Activity Report**: Complete overview of user's activity
   - Review statistics
   - Voting statistics
   - Media breakdown by type
   - Recent activity
   
2. **User Reviews Report**: Detailed view of user's reviews
   - All reviews with ratings
   - Media types reviewed
   - Chronological order

3. **User Votes Report**: Detailed view of voting behavior
   - All votes cast (upvotes/downvotes)
   - Voting patterns
   - Chronological order

## Implementation

### ReportFactory Class

```python
class ReportFactory:
    """
    Factory class for generating user activity reports.
    Uses ReportService to fetch data and formats it for display.
    """
    
    def __init__(self):
        """Initialize with ServiceFactory for dependency injection."""
        from factory.service_factory import ServiceFactory
        self.report_service = ServiceFactory.get_report_service()
    
    def generate_user_activity_report(self, user_name: str) -> dict:
        """
        Generate comprehensive user activity report.
        
        Returns:
            dict with keys:
                - user: User object
                - review_stats: Dict with review statistics
                - voting_stats: Dict with voting statistics
                - media_breakdown: List of media types with counts
                - recent_reviews: List of recent reviews
                - recent_votes: List of recent votes
        """
```

### Usage Example

```python
from factory.report_factory import ReportFactory

# Create factory instance
report_factory = ReportFactory()

# Generate user activity report
report = report_factory.generate_user_activity_report("john_doe")

# Access report data
print(f"Total Reviews: {report['review_stats']['total_reviews']}")
print(f"Total Votes: {report['voting_stats']['total_votes']}")
print(f"Credibility Score: {report['review_stats']['credibility_score']}")

# Display recent activity
for review in report['recent_reviews']:
    print(f"{review['media_name']}: {review['rating']}/5")
```

## Report Service Integration

The ReportFactory uses **ReportService** (`services/report_service.py`) for data access:

```python
class ReportService:
    """Service for generating user activity reports."""
    
    def get_user_activity_report(self, user_name: str) -> dict:
        """
        Fetch comprehensive user activity data from database.
        
        Returns dict with:
            - user: User object
            - review_stats: Total, avg rating, credibility
            - voting_stats: Total votes, upvotes, downvotes
            - media_breakdown: Reviews by media type
            - recent_reviews: Last 10 reviews
            - recent_votes: Last 10 votes
        """
```

## Database Queries

ReportService executes optimized SQL queries:

### Review Statistics Query
```sql
SELECT 
    COUNT(*) as total_reviews,
    ROUND(AVG(rating)::numeric, 2) as avg_rating,
    MAX(created_at) as last_review_date
FROM reviews
WHERE user_name = $1
```

### Voting Statistics Query
```sql
SELECT 
    COUNT(*) as total_votes,
    SUM(CASE WHEN vote_type = 'upvote' THEN 1 ELSE 0 END) as total_upvotes,
    SUM(CASE WHEN vote_type = 'downvote' THEN 1 ELSE 0 END) as total_downvotes
FROM review_votes
WHERE user_name = $1
```

### Media Breakdown Query
```sql
SELECT 
    m.media_type,
    COUNT(*) as count
FROM reviews r
JOIN media_all m ON r.media_name = m.name
WHERE r.user_name = $1
GROUP BY m.media_type
ORDER BY count DESC
```

### Recent Reviews Query
```sql
SELECT 
    r.media_name,
    r.rating,
    r.comment,
    r.created_at,
    m.media_type,
    r.upvotes,
    r.downvotes
FROM reviews r
JOIN media_all m ON r.media_name = m.name
WHERE r.user_name = $1
ORDER BY r.created_at DESC
LIMIT 10
```

### Recent Votes Query
```sql
SELECT 
    rv.review_id,
    rv.vote_type,
    rv.voted_at,
    r.media_name,
    r.user_name as review_author
FROM review_votes rv
JOIN reviews r ON rv.review_id = r.id
WHERE rv.user_name = $1
ORDER BY rv.voted_at DESC
LIMIT 10
```

## CLI Integration

The report factory is used by `scripts/user_activity.py`:

```bash
# View user activity report
uv run python src/main.py --user-activity
```

### Sample Output

```
╔══════════════════════════════════════════════════════════╗
║          USER ACTIVITY REPORT: john_doe                  ║
╚══════════════════════════════════════════════════════════╝

📊 REVIEW STATISTICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Reviews        : 15
Average Rating       : 4.2/5
Credibility Score    : 8
Last Review          : 2024-01-15 14:30:22

🗳️  VOTING STATISTICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Votes          : 42
Upvotes Given        : 35
Downvotes Given      : 7
Upvote Rate          : 83.3%

📺 MEDIA BREAKDOWN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Movie                : 8 reviews
Song                 : 4 reviews
WebShow              : 3 reviews

📝 RECENT REVIEWS (Last 10)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Inception (Movie) - 5.0/5 ⬆ 12 ⬇ 2
   "Mind-bending masterpiece"
   2024-01-15 14:30:22

2. Bohemian Rhapsody (Song) - 4.5/5 ⬆ 8 ⬇ 1
   "Iconic performance"
   2024-01-14 10:15:33
...

🔔 RECENT VOTES (Last 10)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. ⬆ UPVOTED review of "The Dark Knight" by user_42
   2024-01-15 16:45:12

2. ⬆ UPVOTED review of "Parasite" by user_18
   2024-01-15 15:20:08
...
```

## Data Flow

```
User Request
    ↓
user_activity.py (CLI Script)
    ↓
ReportFactory.generate_user_activity_report(username)
    ↓
ReportService.get_user_activity_report(username)
    ↓
PostgreSQL Database Queries
    ↓
Return Aggregated Data
    ↓
Format and Display Report
```

## Benefits

### 1. Separation of Concerns
- **ReportFactory**: Handles report creation and formatting logic
- **ReportService**: Handles database queries and data aggregation
- **CLI Scripts**: Handle user interaction and display

### 2. Extensibility
Easy to add new report types:

```python
def generate_media_popularity_report(self, media_name: str) -> dict:
    """New report type for media analysis."""
    return self.report_service.get_media_popularity(media_name)
```

### 3. Reusability
Reports can be used in multiple contexts:
- CLI scripts
- Web API endpoints
- Background analytics tasks
- Email summaries

### 4. Testability
Factory pattern makes testing straightforward:

```python
def test_user_activity_report():
    factory = ReportFactory()
    report = factory.generate_user_activity_report("test_user")
    
    assert 'review_stats' in report
    assert 'voting_stats' in report
    assert report['user'].name == "test_user"
```

## Design Patterns Used

1. **Factory Pattern**: Encapsulates report creation logic
2. **Dependency Injection**: Uses ServiceFactory for ReportService
3. **Single Responsibility**: Each report type has dedicated method
4. **Data Transfer Object**: Returns structured dict with all data

## Related Components

- **ServiceFactory** (`factory/service_factory.py`): Provides ReportService instance
- **ReportService** (`services/report_service.py`): Data access layer for reports
- **user_activity.py** (`scripts/user_activity.py`): CLI interface for reports
- **UserService** (`services/user_service.py`): Provides user data and credibility scores

## Future Enhancements

Potential new report types:
- **Media Statistics Report**: Aggregated stats for specific media
- **Genre Trends Report**: Popular genres and trends over time
- **Admin Dashboard Report**: System-wide statistics
- **User Comparison Report**: Compare multiple users' activity
- **Notification Summary Report**: Notification delivery statistics

## Summary

ReportFactory provides:
- ✅ Centralized report generation
- ✅ Clean factory pattern implementation
- ✅ Comprehensive user activity tracking
- ✅ Easy integration with CLI and services
- ✅ Extensible architecture for new report types
- ✅ Separation of concerns (factory, service, database)
