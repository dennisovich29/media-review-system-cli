# System Workflow

## 1. Initial Setup

### Prerequisites
1. Install Rancher Desktop or Docker Desktop
2. Install `uv` package manager
3. Python 3.14.2

### First-Time Setup
```
1. Clone/Download Project
   ↓
2. Start Docker Services
   - docker run redis:alpine (port 6379)
   - docker run postgres:16-alpine (port 5433)
   ↓
3. Set Environment Variables
   - $env:REDIS_URL
   - $env:DATABASE_URL
   ↓
4. Install Dependencies
   - uv sync
   ↓
5. Initialize Database
   - init_db() creates all tables
   ↓
6. Generate Fake Data
   - Creates 50 users
   - Creates 300 media items
   - Creates 1000 reviews
   - Creates notifications
```

## 2. User Creation Workflow

```
User runs: uv run python src/main.py --create-user
   ↓
Enter username
   ↓
Enter subscriptions (comma-separated genres)
   ↓
ServiceFactory.get_user_service()
   ↓
UserService.create_user()
   ├─> Insert into PostgreSQL users table
   ├─> Insert subscriptions into user_subscriptions table
   └─> Clear Redis cache (clear_lookup_cache)
   ↓
Return User object
```

## 3. Add Review Workflow

```
User runs: uv run python src/main.py --add-review
   ↓
Enter username
   ├─> UserService.get_user_by_name()
   │   └─> Redis cache check → PostgreSQL query
   ↓
Enter media name
   ├─> MediaService.search_by_title()
   │   └─> PostgreSQL full-text search
   ↓
Enter rating (1-5) and comment
   ↓
ServiceFactory.get_review_service()
   ↓
ReviewService.add_review()
   ├─> Insert review into PostgreSQL
   │   └─> RETURNING id, upvotes, downvotes (get new review data)
   │
   ├─> Observer Pattern: NotificationService.notify_new_review()
   │   ├─> Get media genre (Redis cached)
   │   ├─> Find subscribed users
   │   │   └─> Query user_subscriptions table
   │   │
   │   └─> For each subscribed user:
   │       └─> Insert notification into PostgreSQL
   │
   ├─> Clear Redis rating cache for this media
   │
   └─> Return Review object (with vote counts)
```

## 4. Bulk Review Workflow (with Threading)

```
User runs: bulk_review.py
   ↓
Enter username (verified via UserService)
   ↓
Enter CSV file path
   ↓
ReviewService.bulk_review_from_file()
   ├─> Parse CSV file
   │   └─> Extract (media_name, rating, comment) rows
   │
   ├─> Threading Mode (use_threading=True)
   │   ├─> Create ThreadPoolExecutor (max_workers=4)
   │   │
   │   └─> For each review:
   │       ├─> Submit to thread pool
   │       │   └─> Thread executes: add_review()
   │       │       ├─> PostgreSQL insert (parallel writes via MVCC)
   │       │       └─> Trigger notifications
   │       │
   │       └─> as_completed() collects results
   │           └─> Progress: "20 reviews added..."
   │
   └─> Return list of Review objects
```

## 5. Search Workflow

```
User runs: search.py
   ↓
Enter search term
   ↓
MediaService.search_by_title(use_fulltext=True)
   ├─> PostgreSQL full-text search query
   │   ├─> to_tsvector('english', name)
   │   ├─> plainto_tsquery('english', search_term)
   │   └─> ts_rank for relevance scoring
   │
   ├─> Uses GIN indexes (100-500x faster)
   │
   └─> Return list of Media objects
   ↓
Display results (ID, Type, Name, Genre, etc.)
```

## 6. Recommendation Workflow

```
User runs: recommend.py
   ↓
Enter username
   ├─> UserService.get_user_by_name()
   │   └─> Redis cache → PostgreSQL
   ↓
Enter media type filter (movie/song/webshow/all)
   ↓
RecommendationService.get_recommendations()
   │
   ├─> Step 1: Subscribed Genre Recommendations (70%)
   │   ├─> _get_genre_recommendations()
   │   │   ├─> PostgreSQL query:
   │   │   │   SELECT m.name, m.genre, AVG(r.rating)
   │   │   │   FROM media_all m
   │   │   │   JOIN reviews r ON m.name = r.media_name
   │   │   │   WHERE m.genre IN (user.subscriptions)
   │   │   │   GROUP BY m.name, m.genre
   │   │   │   HAVING COUNT(r.id) >= 2
   │   │   │   ORDER BY avg_rating DESC
   │   │   │
   │   │   └─> Limit 5 per genre
   │   │
   │   └─> Return top 7 results (70% of 10)
   │
   ├─> Step 2: Global Trending (30%)
   │   ├─> _get_trending()
   │   │   ├─> PostgreSQL query:
   │   │   │   SELECT m.name, m.genre, AVG(r.rating)
   │   │   │   FROM media_all m
   │   │   │   JOIN reviews r ON m.name = r.media_name
   │   │   │   GROUP BY m.name, m.genre
   │   │   │   HAVING COUNT(r.id) >= 3
   │   │   │   ORDER BY avg_rating DESC
   │   │   │
   │   │   └─> Exclude already seen media
   │   │
   │   └─> Fill remaining 3 slots (30% of 10)
   │
   └─> Return combined list (subscribed + trending)
   ↓
Display recommendations with ratings
```

## 7. Notification Workflow

```
User runs: notifications.py
   ↓
Enter username
   ├─> UserService.get_user_by_name()
   │   └─> Redis cache → PostgreSQL
   ↓
Choose: Show only unread? (y/n)
   ↓
NotificationService.get_user_notifications()
   ├─> Get user_id (Redis cached lookup)
   │
   ├─> PostgreSQL query:
   │   SELECT * FROM notifications
   │   WHERE user_id = %s
   │   AND is_read = FALSE (if unread only)
   │   ORDER BY created_at DESC
   │
   └─> Return list of notifications
   ↓
Display notifications
   ├─> Message: "New review for {media} - Rating: {rating}"
   ├─> Created timestamp
   └─> Read status
   ↓
Mark as read?
   └─> NotificationService.mark_as_read()
       └─> UPDATE notifications SET is_read = TRUE
```

## 8. Top Rated Workflow

```
User runs: top_rated.py
   ↓
Select media type (movie/song/webshow/all)
   ↓
Enter number of results (default: 10)
   ↓
ReviewService.get_top_rated()
   ├─> PostgreSQL query:
   │   SELECT media_name, AVG(rating) as avg_rating
   │   FROM reviews r
   │   JOIN media_all m ON r.media_name = m.name
   │   WHERE m.media_type = %s (if filtered)
   │   GROUP BY media_name
   │   ORDER BY avg_rating DESC
   │   LIMIT %s
   │
   └─> Return list of (media_name, avg_rating) tuples
   ↓
Display ranked list with ratings
```

## 9. Cache Invalidation Flow

```
User creates/updates data
   ↓
Service calls: clear_lookup_cache()
   ├─> Redis: DELETE all "user_id:*" keys
   ├─> Redis: DELETE all "media_genre:*" keys
   └─> Forces fresh PostgreSQL queries on next access
   ↓
Next query:
   ├─> Redis MISS → Query PostgreSQL
   ├─> Store result in Redis (TTL: 1 hour)
   └─> Return result
```

## 10. Cache Hit Flow (Redis)

```
Application needs user_id for "Dennis"
   ↓
Call: get_user_id_by_name("Dennis")
   ↓
Check Redis: GET "user_id:dennis"
   │
   ├─> HIT (cached)
   │   └─> Return cached value (~1ms)
   │
   └─> MISS (not cached)
       ├─> Query PostgreSQL (~10ms)
       ├─> Store in Redis: SETEX "user_id:dennis" 3600 {id}
       └─> Return value
```

## 11. Data Generation Flow

```
Run: generate_fake_data.py
   ↓
1. Clear existing data
   └─> DELETE FROM all tables
   ↓
2. Generate users (50)
   ├─> Faker: generate random names
   ├─> Random genre subscriptions
   └─> UserService.create_user() for each
   ↓
3. Generate media (300 total)
   ├─> Movies (100): Faker data + MediaService.add_media()
   ├─> Songs (100): Faker data + MediaService.add_media()
   └─> WebShows (100): Faker data + MediaService.add_media()
   ↓
4. Generate reviews (1000 total)
   ├─> 20 reviews per user
   ├─> Random media selection
   ├─> Random ratings (1-5)
   └─> ReviewService.add_review()
       └─> Triggers NotificationService for each review
   ↓
5. 12. User Activity Report Workflow

```
User runs: uv run python src/main.py --user-activity
   ↓
Enter username
   ├─> UserService.get_user_by_name()
   │   └─> Redis cache → PostgreSQL
   ↓
ReportFactory.generate_user_activity_report()
   ├─> Uses ServiceFactory.get_report_service()
   │
   └─> ReportService.get_user_activity_report()
       │
       ├─> Query 1: Review Statistics
       │   ├─> COUNT(*) as total_reviews
       │   ├─> AVG(rating) as avg_rating
       │   ├─> MAX(created_at) as last_review_date
       │   └─> Credibility score calculation
       │
       ├─> Query 2: Voting Statistics
       │   ├─> COUNT(*) as total_votes
       │   ├─> SUM upvotes and downvotes
       │   └─> Calculate upvote rate
       │
       ├─> Query 3: Media Breakdown
       │   ├─> JOIN reviews with media_all
       │   ├─> GROUP BY media_type
       │   └─> COUNT per type (Movie, Song, WebShow)
       │
       ├─> Query 4: Recent Reviews (Last 10)
       │   ├─> SELECT with upvotes/downvotes
       │   ├─> ORDER BY created_at DESC
       │   └─> LIMIT 10
       │
       └─> Query 5: Recent Votes (Last 10)
           ├─> JOIN review_votes with reviews
           ├─> ORDER BY voted_at DESC
           └─> LIMIT 10
   ↓
Format and Display Report
   ├─> Review Statistics Section
   ├─> Voting Statistics Section
   ├─> Media Breakdown Section
   ├─> Recent Reviews Section
   └─> Recent Votes Section
```

## 13. View Reviews with Voting Workflow

```
User runs: uv run python src/main.py --view-reviews
   ↓
Enter media name
   ├─> MediaService.search_by_title()
   │   └─> PostgreSQL full-text search
   ↓
ReviewService.get_reviews_by_media()
   ├─> PostgreSQL query with JOINs:
   │   SELECT r.*, u.credibility_score,
   │          r.upvotes, r.downvotes,
   │          (r.upvotes - r.downvotes) as net_score
   │   FROM reviews r
   │   JOIN users u ON r.user_name = u.name
   │   WHERE r.media_name = %s
   │   ORDER BY r.created_at DESC
   │
   └─> Return list of Review objects with vote data
   ↓
Display reviews
   ├─> Username (credibility score)
   ├─> Rating (1-5)
   ├─> Comment
   ├─> Vote counts: ⬆ {upvotes} ⬇ {downvotes}
   └─> Net score
```

## 14. Credibility-Adjusted Rating Workflow

```
User runs: uv run python src/main.py --media-rating
   ↓
Enter media name
   ↓
ReviewService.get_credibility_adjusted_rating()
   │
   ├─> Check Redis cache first
   │   └─> Key: "rating:{media_name}"
   │   └─> TTL: 5 minutes
   │
   ├─> On cache MISS:
   │   ├─> PostgreSQL query:
   │   │   SELECT 
   │   │       COUNT(*) as review_count,
   │   │       ROUND(AVG(r.rating)::numeric, 2) as simple_avg,
   │   │       ROUND(SUM(r.rating * GREATEST(1, 1 + (r.upvotes - r.downvotes))) / 
   │   │             SUM(GREATEST(1, 1 + (r.upvotes - r.downvotes)))::numeric, 2) as weighted_avg,
   │   │       SUM(r.upvotes) as total_upvotes,
   │   │       SUM(r.downvotes) as total_downvotes
   │   │   FROM reviews r
   │   │   WHERE r.media_name = %s
   │   │
   │   └─> Store result in Redis cache
   │
   └─> Return rating data
   ↓
Display results
   ├─> Simple Average: X.XX/5 (X reviews)
   ├─> Weighted Average: Y.YY/5 (credibility-adjusted)
   └─> Total Votes: ⬆ X ⬇ Y
```

## System Architecture Overview

```
User Scripts (CLI)
     ↓
Factory Layer
     ├─> ServiceFactory (manages all services)
     └─> ReportFactory (generates reports)
     ↓
Service Layer
     ├─> UserService
     ├─> MediaService
     ├─> ReviewService (with Observer Pattern)
     ├─> VoteService
     ├─> RecommendationService
     ├─> NotificationService (Observer)
     └─> ReportService (new)
     ↓
Caching Layer (Redis)
     ├─> User ID lookups (1 hour TTL)
     ├─> Media genre lookups (1 hour TTL)
     └─> Rating calculations (5 min TTL)
     ↓
Database Layer (PostgreSQL)
     ├─> users, user_subscriptions
     ├─> movies, songs, webshows
     ├─> reviews (with upvotes/downvotes)
     ├─> review_vote
Database Layer (PostgreSQL)
     ├─> users, user_subscriptions
     ├─> movies, songs, webshows
     ├─> reviews
     ├─> notifications
     └─> media_all (VIEW)
```
