# System Flow Documentation

## 1. Application Startup Flow

```
┌─────────────────────────────────────┐
│ User executes: uv run python main.py│
│ with command flags (e.g. --help)    │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Import services/__init__.py        │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Import services/database.py        │
│   - Loads DATABASE_URL env var      │
│   - Loads REDIS_URL env var         │
│   - Executes init_db()              │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   init_db() function runs            │
│   - Connects to PostgreSQL          │
│   - Creates CITEXT extension        │
│   - Creates all tables if not exist │
│   - Creates media_all view          │
│   - Creates indexes (B-tree, GIN)   │
│   - Creates review_votes table      │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   Import factory layer               │
│   - ServiceFactory (singleton)      │
│   - ReportFactory                   │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   ServiceFactory initializes         │
│   services on-demand:               │
│   - UserService                     │
│   - MediaService                    │
│   - ReviewService                   │
│   - VoteService                     │
│   - NotificationService             │
│   - RecommendationService           │
│   - ReportService (new)             │
│   - CacheService (Redis)            │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   main.py: Parse command flags       │
│   Execute corresponding script      │
└─────────────────────────────────────┘
```

## 2. User Creation Flow

```
┌─────────────────────────────┐
│ User: --create-user         │
└─────────────────────────────┘
           ↓
┌─────────────────────────────┐
│ Input: username             │
└─────────────────────────────┘
           ↓
┌─────────────────────────────┐
│ Input: subscriptions        │
│ (comma-separated)           │
└─────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ ServiceFactory.get_user_service()      │
└────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│ UserService.create_user()           │
│  ├─> INSERT INTO users              │
│  │    RETURNING id, credibility=0   │
│  ├─> For each subscription:         │
│  │    INSERT INTO user_subscriptions│
│  └─> clear_lookup_cache()           │
│       └─> Redis: DELETE user_id:*   │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────┐
│ Return User object          │
│ Display: ✔ User created     │
└─────────────────────────────┘
```

## 3. Re--add-review  Flow (Single)

```
┌──────────────────────────────┐
│ User: add_review.py          │
└──────────────────────────────┘
           ↓
┌──────────────────────────────────────────┐
│ Input: username                          │
│  └─> UserService.get_user_by_name()     │
│       ├─> Check Redis: user_id:username │
│       │    ├─> HIT: return cached ID    │
│       │    └─> MISS: query PostgreSQL   │
│       │             └─> Cache in Redis  │
│       └─> Return User object            │
└──────────────────────────────────────────┘
           ↓
┌──────────────────────────────────────────┐
│ Input: media name                        │
│  └─> MediaService.search_by_title()     │
│       └─> PostgreSQL full-text search   │
│            (to_tsvector + GIN index)    │
│       └─> Return Media object           │
└──────────────────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Input: rating (1-5)          │
└──────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Input: comment               │
└──────────────────────────────┘
           ↓
┌──────────────────────────────────────────────────┐
│ ReviewService.add_review()                       │
│  ├─> INSERT INTO reviews                         │
│  │    (media_name, user_name, rating, comment)  │
│  │    RETURNING id                               │
│  │                                               │
│  ├─> Fetch inserted review                       │
│  │                                               │
│  └─> NotificationService.notify_new_review()     │
│       ├─> Get media genre (Redis cached)        │
│       │    └─> get_media_genre()                │
│       │         ├─> Redis: GET media_genre:name │
│       │         └─> Cache result                │
│       │                                          │
│       ├─> Find subscribed users                 │
│       │    └─> SELECT users with subscription   │
│       │                                          │
│       └─> For each subscribed user:             │
│            └─> INSERT INTO notifications        │
│                 (user_id, message, media_name)  │
└──────────────────────────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Display: ✔ Review added      │
└──────────────────────────────┘
```

## 4. Bulk Review Flow (With Threading)

```
┌─────────────────────────────────┐
│ User: bulk_review.py            │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Input: username (validated)     │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Input: CSV file path            │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────┐
│ Parse CSV file                              │
│  └─> Read all rows: (media, rating, comment)│
└─────────────────────────────────────────────┘
           ↓
┌───────────────────────────────────────────────┐
│ ReviewService.bulk_review_from_file()         │
│  use_threading=True, max_workers=4           │
└───────────────────────────────────────────────┘
           ↓
┌───────────────────────────────────────────────┐
│ Create ThreadPoolExecutor(max_workers=4)      │
└───────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Submit all reviews to thread pool                   │
│                                                      │
│ Thread 1 ┐                                          │
│ Thread 2 ├─> Each executes: add_review()           │
│ Thread 3 │    ├─> PostgreSQL INSERT (parallel)      │
│ Thread 4 ┘    ├─> NotificationService (parallel)    │
│                └─> Return Review object             │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│ as_completed() collects results         │
│  └─> Print progress every 20 reviews    │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Display: ✔ All reviews added    │
└─────────────────────────────────┘
```

## 5. Search Flow

```
┌──────────────────────────────┐
│ User: search.py              │
└──────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Input: search term           │
└──────────────────────────────┘
           ↓
┌────────────────────────────────────────────────┐
│ MediaService.search_by_title()                 │
│  use_fulltext=True                             │
│                                                │
│  PostgreSQL Query:                             │
│  SELECT *, ts_rank(...) AS rank                │
│  FROM media_all                                │
│  WHERE to_tsvector('english', name) @@        │
│        plainto_tsquery('english', $search)    │
│  ORDER BY rank DESC                            │
│                                                │
│  Uses: GIN index on to_tsvector(name)         │
└────────────────────────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Return list of Media objects │
└──────────────────────────────┘
           ↓
┌──────────────────────────────┐
│ Display formatted results    │
│ (ID, Type, Name, Genre, etc.)│
└──────────────────────────────┘
```

## 6. Recommendation Flow

```
┌────────────────────────────────┐
│ User: recommend.py             │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: username                │
│  └─> Get User (Redis cached)   │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: media type filter       │
│ (movie/song/webshow/all)       │
└────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ RecommendationService.get_recommendations()         │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Step 1: Subscribed Genre Recommendations (70%)      │
│  _get_genre_recommendations()                       │
│                                                      │
│  PostgreSQL Query:                                  │
│  SELECT m.name, m.genre, AVG(r.rating),             │
│         COUNT(r.id)                                 │
│  FROM media_all m                                   │
│  JOIN reviews r ON m.name = r.media_name            │
│  WHERE m.genre IN (user.subscriptions)              │
│  GROUP BY m.name, m.genre                           │
│  HAVING COUNT(r.id) >= 2                            │
│  ORDER BY avg_rating DESC                           │
│                                                      │
│  Returns: Top 5 per genre, max 7 total             │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Step 2: Global Trending (30%)                       │
│  _get_trending()                                    │
│                                                      │
│  PostgreSQL Query:                                  │
│  SELECT m.name, m.genre, AVG(r.rating)              │
│  FROM media_all m                                   │
│  JOIN reviews r ON m.name = r.media_name            │
│  GROUP BY m.name, m.genre                           │
│  HAVING COUNT(r.id) >= 3                            │
│  ORDER BY avg_rating DESC                           │
│                                                      │
│  Exclude already seen media                         │
│  Returns: Remaining 3 slots                         │
└─────────────────────────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Combine: subscribed + trending │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Display: 10 recommendations    │
│ (Name, Genre, Rating, Source)  │
└────────────────────────────────┘
```

## 7. Notification Flow

```
┌────────────────────────────────┐
│ User: notifications.py         │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: username                │
│  └─> Get User (Redis cached)   │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: Show unread only? (y/n) │
└────────────────────────────────┘
           ↓
┌──────────────────────────────────────────────┐
│ NotificationService.get_user_notifications() │
│  ├─> Get user_id (Redis cached lookup)      │
│  │                                           │
│  └─> PostgreSQL Query:                       │
│       SELECT * FROM notifications            │
│       WHERE user_id = %s                     │
│       AND is_read = FALSE (if unread only)   │
│       ORDER BY created_at DESC               │
└──────────────────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Display notifications          │
│ (Message, Media, Timestamp)    │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: Mark as read? (y/n)     │
└────────────────────────────────┘
           ↓ (if yes)
┌────────────────────────────────┐
│ NotificationService.mark_as_read│
│  └─> UPDATE notifications       │
│       SET is_read = TRUE        │
│       WHERE id IN (...)         │
└────────────────────────────────┘
```

## 8. Redis Cache Flow

```
┌─────────────────────────────────┐
│ Application requests user_id    │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ get_user_id_by_name("Dennis")   │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Redis: GET "user_id:dennis"     │
└─────────────────────────────────┘
           ↓
    ┌─────┴─────┐
    │           │
   HIT         MISS
    │           │
    ↓           ↓
┌────────┐  ┌─────────────────────────────┐
│ Return │  │ PostgreSQL Query:           │
│ cached │  │ SELECT id FROM users        │
│ value  │  │ WHERE name = 'Dennis'       │
│ (~1ms) │  └─────────────────────────────┘
└────────┘           ↓
              ┌─────────────────────────────┐
              │ Redis: SETEX                │
              │ "user_id:dennis" 3600 {id}  │
              │ (TTL: 1 hour)               │
              └─────────────────────────────┘
                      ↓
              ┌─────────────────────┐
              │ Return value (~10ms)│
              └─────────────────────┘
```

## 9. Cache Invalidation Flow

```
┌─────────────────────────────────┐
│ User creates/updates data       │
│ (new user, media update, etc.)  │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Service calls:                  │
│ clear_lookup_cache()            │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│ Redis operations:                       │
│  ├─> KEYS "user_id:*"                   │
│  │    └─> DELETE all matching keys      │
│  │                                       │
│  └─> KEYS "media_genre:*"               │
│       └─> DELETE all matching keys      │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Next request:                   │
│  └─> Redis MISS                 │
│       └─> Fresh PostgreSQL query│
│            └─> Cache new result │
└─────────────────────────────────┘
```

## 10. Data Generation Flow

```
┌────────────────────────────────┐
│ main.py or generate_fake_data.py│
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ clear_all_data()               │
│  └─> DELETE FROM all tables    │
└────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Generate Users (50)                    │
│  └─> For i in range(50):               │
│       ├─> Faker: random name           │
│       ├─> Random subscriptions (1-4)   │
│       └─> UserService.create_user()    │
└────────────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Generate Movies (100)                  │
│  └─> For i in range(100):              │
│       ├─> Faker: random movie data     │
│       └─> MediaService.add_media()     │
│            (type='movie')              │
└────────────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Generate Songs (100)                   │
│  └─> For i in range(100):              │
│       ├─> Faker: random song data      │
│       └─> MediaService.add_media()     │
│            (type='song')               │
└────────────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Generate WebShows (100)                │
│  └─> For i in range(100):              │
│       ├─> Faker: random webshow data   │
│       └─> MediaService.add_media()     │
│            (type='webshow')            │
└────────────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Generate Reviews (1000)                │
│  └─> For each user (50 users):         │
│       └─> For i in range(20):          │
│            ├─> Random media            │
│            ├─> Random rating (1-5)     │
│            ├─> Faker: comment          │
│            └─> ReviewService.add_review()│
│                 └─> Triggers notifications│
└────────────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Complete: Ready for use        │
└────────────────────────────────┘
```

## 12. User Activity Report Flow

```
┌────────────────────────────────┐
│ User: --user-activity          │
└────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Input: username                │
│  └─> Get User (Redis cached)   │
└────────────────────────────────┘
           ↓
┌──────────────────────────────────────────────────┐
│ ReportFactory.generate_user_activity_report()    │
│  └─> Uses ServiceFactory.get_report_service()   │
└──────────────────────────────────────────────────┘
           ↓
┌────────────────────────────────────────────────────┐
│ ReportService.get_user_activity_report()           │
│                                                    │
│  Step 1: Review Statistics Query                  │
│  ├─> COUNT(*) as total_reviews                    │
│  ├─> AVG(rating) as avg_rating                    │
│  ├─> MAX(created_at) as last_review               │
│  └─> User credibility score                       │
│                                                    │
│  Step 2: Voting Statistics Query                  │
│  ├─> COUNT(*) as total_votes                      │
│  ├─> SUM(upvotes) as total_upvotes                │
│  ├─> SUM(downvotes) as total_downvotes            │
│  └─> Calculate upvote_rate                        │
│                                                    │
│  Step 3: Media Breakdown Query                    │
│  ├─> JOIN reviews with media_all                  │
│  ├─> GROUP BY media_type                          │
│  └─> COUNT per type (Movie/Song/WebShow)          │
│                                                    │
│  Step 4: Recent Reviews Query (Last 10)           │
│  ├─> SELECT with upvotes/downvotes                │
│  ├─> ORDER BY created_at DESC                     │
│  └─> LIMIT 10                                     │
│                                                    │
│  Step 5: Recent Votes Query (Last 10)             │
│  ├─> JOIN review_votes with reviews               │
│  ├─> ORDER BY voted_at DESC                       │
│  └─> LIMIT 10                                     │
└────────────────────────────────────────────────────┘
           ↓
┌────────────────────────────────┐
│ Return aggregated data dict    │
└────────────────────────────────┘
           ↓
┌────────────────────────────────────────┐
│ Format and Display Report              │
│  ├─> Review Statistics Section         │
│  ├─> Voting Statistics Section         │
│  ├─> Media Breakdown Section           │
│  ├─> Recent Reviews (with vote counts) │
│  └─> Recent Votes (with details)       │
└────────────────────────────────────────┘
```

## System Component Interaction

```
┌─────────────┐
│ User Scripts│
└──────┬──────┘
       │
       ↓
┌──────────────────────────────────────┐
│       Factory Layer (NEW)            │
│  ┌────────────┬─────────────────┐    │
│  │ServiceFact.│ ReportFactory   │    │
│  └────────────┴─────────────────┘    │
└───────────┬──────────────────────────┘
            │
            ↓
┌──────────────────────────────────────┐
│         Service Layer                │
│  ┌────────────┬─────────────────┐    │
│  │UserService │ MediaService    │    │
│  ├────────────┼─────────────────┤    │
│  │ReviewServ. │ NotificationServ│    │
│  ├────────────┼─────────────────┤    │
│  │VoteService │ ReportService   │    │
│  └────────────┴─────────────────┘    │
└───────────┬──────────────────────────┘
            │
      ┌─────┴─────┐
      ↓           ↓
┌──────────┐  ┌────────────┐
│  Redis   │  │ PostgreSQL │
│  Cache   │  │  Database  │
│          │  │            │
│ user_id: │  │ - users    │
│ {cached} │  │ - reviews  │
│          │  │ - votes    │
│ genre:   │  │ - media    │
│ {cached} │  │ - notif    │
│          │  │ - subs     │
│ rating:  │  │            │
│ {5min}   │  │            │
└──────────┘  └────────────┘
```
