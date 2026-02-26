# UML Diagrams

## Project Structure

```
ReviewSystemCli/
├── src/
│   ├── database/                   # Database Module
│   │   └── database_op.py         # SQLite schema init + re-exports DB helpers
│   ├── registry/                   # Service Registry (Singleton DI)
│   │   ├── service_registry.py    # Singleton service manager
│   ├── facades/                    # Facade Pattern
│   │   └── report_facade.py       # Simplified reporting interface
│   ├── models/                     # Domain Models (plain Python, not ORM)
│   │   ├── user.py                # User model with genre subscriptions
│   │   ├── media.py               # Media models + MediaFactory
│   │   └── review.py              # Review model (with votes)
│   ├── services/                   # Business Logic
│   │   ├── redis.py               # Redis cache service (re-exports redis_helpers)
│   │   ├── user_service.py        # User CRUD operations
│   │   ├── media_service.py       # Media operations + COLLATE NOCASE title search
│   │   ├── review_service.py      # Review operations (Observer)
│   │   ├── vote_service.py        # Voting validation + app-managed counter updates
│   │   ├── notification_service.py # Observer for reviews
│   │   ├── recommendation_service.py # Redis-cached recommendations
│   │   └── report_service.py      # User activity reports
│   ├── scripts/                    # CLI Scripts (one per command)
│   │   ├── create_user.py         # Create new user
│   │   ├── add_review.py          # Add single review
│   │   ├── bulk_review.py         # ThreadPoolExecutor bulk import (CSV)
│   │   ├── view_reviews.py        # View reviews for media
│   │   ├── vote_review.py         # Upvote/downvote a review
│   │   ├── search.py              # COLLATE NOCASE media title search
│   │   ├── recommend.py           # Personalized recommendations
│   │   ├── top_rated.py           # Top-rated media
│   │   ├── notifications.py       # View user notifications
│   │   ├── user_activity.py       # Activity reports (via ReportFacade)
│   │   ├── media_rating.py        # Credibility-weighted ratings
│   │   ├── list_media.py          # List all media with Redis cache
│   │   ├── list_users.py          # List all registered users
│   │   ├── cache_refresher.py     # Manual cache warm-up script
│   │   └── generate_fake_data.py  # Seed database with fake data
│   ├── utils/                      # Utilities
│       ├── cache_config.py        # Centralized cache TTL (2 min) & key prefixes
│   │   ├── database_helpers.py    # SQLite connection (sqlite3, WAL) + indexed helpers
│   │   ├── redis_helpers.py       # Redis client singleton (optional)
│   │   ├── input_helpers.py       # CLI input validation
│   │   └── display_helpers.py     # Formatted CLI output helpers
│   └── main.py                     # CLI entry point (argparse, 14 flags)
├── tests/                          # Test suite
│   ├── conftest.py                # Shared fixtures
│   ├── test_factory.py            # Factory pattern tests
│   ├── test_models.py             # Domain model tests
│   ├── test_report_service.py     # Report service tests
│   ├── test_services.py           # Service layer tests
│   └── test_utils.py              # Utility tests
├── MarkdownFiles/                  # Extended documentation
├── UML_DIAGRAMS.md                 # Full Mermaid UML suite
├── TECHNICAL_DEEP_DIVE.md          # Architecture deep dive
├── README.md
├── review_system.db                # SQLite database file (auto-created)
├── sample_reviews.csv              # Example bulk review CSV
├── pyproject.toml                  # Dependencies
└── pytest.ini                      # Test configuration
```

## 1. Class Diagram - Core Domain Models

```mermaid
classDiagram
    %% Title: Domain Models - Media Review System

    class User {
        +int id
        +string name
        +list~string~ subscriptions
        +__init__(name, subscriptions)
        +subscribe(genre)
        +unsubscribe(genre)
        +__repr__() string
    }

    class Media {
        <<abstract>>
        +int id
        +string name
        +string genre
        +string media_type
        +string creator
        +string studio
        +int release_year
        +int seasons
        +string _creator_label$
        +string _studio_label$
        +detail_str() string
        +__repr__() string
    }

    class Movie {
        +string _creator_label$
        +string _studio_label$
        +__init__(name, genre, creator, studio, release_year)
        +detail_str() string
    }

    class Song {
        +string _creator_label$
        +string _studio_label$
        +__init__(name, genre, creator, studio, release_year)
        +detail_str() string
    }

    class WebShow {
        +string _creator_label$
        +string _studio_label$
        +__init__(name, genre, creator, studio, release_year, seasons)
        +detail_str() string
    }

    class Review {
        +int id
        +string media_name
        +string user_name
        +float rating
        +string comment
        +string created_at
        +int upvotes
        +int downvotes
        +__init__(media_name, user_name, rating, comment)
        +net_score() int
        +__repr__() string
    }

    class MediaFactory {
        <<factory>>
        -dict _registry$
        +supported_types()$ list
        +create(media_type, name, genre, kwargs)$ Media
    }

    Media <|-- Movie : Inheritance
    Media <|-- Song : Inheritance
    Media <|-- WebShow : Inheritance
    MediaFactory ..> Media : creates
    MediaFactory --> Movie
    MediaFactory --> Song
    MediaFactory --> WebShow
```

## 2. Class Diagram - Service Layer & Factories

```mermaid
classDiagram
    %% Title: Service Layer and Factories - Media Review System

    class ServiceRegistry {
        <<singleton>>
        -ReviewService _review_service$
        -UserService _user_service$
        -MediaService _media_service$
        -VoteService _vote_service$
        -RecommendationService _recommendation_service$
        -NotificationService _notification_service$
        +get_review_service()$ ReviewService
        +get_user_service()$ UserService
        +get_media_service()$ MediaService
        +get_vote_service()$ VoteService
        +get_recommendation_service()$ RecommendationService
        +get_notification_service()$ NotificationService
        +reset()$
    }

    class ReportFacade {
        <<facade>>
        -ReportService _report_service$
        +get_report_service()$ ReportService
        +generate_user_activity_report(user_name)$ dict
        +generate_user_reviews_report(user_name, limit)$ list
        +generate_user_votes_report(user_name)$ list
    }

    class UserService {
        +create_user(name, subscriptions) User
        +get_user_by_name(name) User
        +get_user_by_id(id) User
        +list_users() list
        +subscribe_user(name, genre) User
        -_row_to_user(conn, row)$ User
    }

    class MediaService {
        -dict _TABLE_BY_TYPE$
        +add_media(media_type, name, genre, kwargs) Media
        +get_media_by_name(name) Media
        +list_media(media_type) list
        +search_by_title(title) list
        -_row_to_media(row)$ Media
    }

    class ReviewService {
        -NotificationService _notification_service
        -CacheService _cache_service
        +__init__(notification_service, cache_service)
        +add_review(media_name, user_name, rating, comment) Review
        +bulk_review_from_file(path, user_name, max_workers) list
        +get_reviews_for_media(media_name) list
        +get_review_by_id(review_id) Review
        +get_top_rated(n, media_type) list
        +get_credibility_adjusted_rating(media_name) dict
        -_bulk_review_threaded(user_name, rows, max_workers) list
        -_row_to_review(row)$ Review
    }

    class VoteService {
        +upvote_review(review_id, user_name) dict
        +downvote_review(review_id, user_name) dict
        +get_vote_stats(review_id) dict
        +get_user_votes(user_name) list
        -_vote_review(review_id, user_name, vote_type) dict
    }

    class NotificationService {
        <<observer>>
        +notify_new_review(media_name, reviewer_name, rating) int
        +get_user_notifications(user_name, unread_only) list
        +mark_as_read(user_name, notification_id) int
        +get_unread_count(user_name) int
    }

    class RecommendationService {
        -UserService user_service
        -Redis redis_client
        +__init__(user_service)
        +get_recommendations(user_name, n, media_type) list
        -_get_genre_recommendations(genres, limit_per_genre, media_type) list
        -_get_trending(limit, media_type) list
    }

    class CacheConfig {
        <<config>>
        +int CACHE_TTL_SECONDS$
        +int CACHE_TTL_MINUTES$
        +string CACHE_PREFIX_RECOMMENDATIONS$
        +string CACHE_PREFIX_RATING$
        +string CACHE_PREFIX_MEDIA_LIST$
        +string CACHE_PREFIX_USER_REPORT$
    }

    class ReportService {
        +get_user_activity_report(user_name) dict
        +get_user_reviews(user_name, limit) list
        +get_user_votes(user_name) list
    }

    class RedisService {
        <<utility>>
        +get_redis()$ Redis
    }

    class DatabaseHelpers {
        <<utility>>
        +get_connection()$ Connection
        +get_user_id_by_name(name)$ int
        +get_media_genre(name)$ string
    }

    class DatabaseOp {
        <<module>>
        +init_db()$
    }

    ServiceRegistry --> UserService : manages
    ServiceRegistry --> MediaService : manages
    ServiceRegistry --> ReviewService : manages
    ServiceRegistry --> VoteService : manages
    ServiceRegistry --> NotificationService : manages
    ServiceRegistry --> RecommendationService : manages

    ReportFacade --> ReportService : delegates
```

## 3. Sequence Diagram - Add Review with Notifications

```mermaid
sequenceDiagram
    %% Title: Add Review with Notifications
    actor User
    participant Script as add_review.py
    participant SR as ServiceRegistry
    participant RS as ReviewService
    participant DB as SQLite
    participant NS as NotificationService
    participant Redis
 
    User->>Script: Enter username
    Script->>SR: get_user_service()
    SR-->>Script: UserService
    Script->>DB: Get user by name
    DB-->>Script: User object
 
    User->>Script: Enter media name
    Script->>SR: get_media_service()
    SR-->>Script: MediaService
    Script->>DB: Search media
    DB-->>Script: Media object
 
    User->>Script: Enter rating and comment
    Script->>SR: get_review_service()
    SR-->>Script: ReviewService
    Script->>RS: add_review(media_name, user_name, rating, comment)

    activate RS
    RS->>DB: INSERT INTO reviews
    DB-->>RS: New review ID
    RS->>DB: SELECT review by ID
    DB-->>RS: Review row

    Note over RS,NS: Observer Pattern Notification
    RS->>NS: notify_new_review(media_name, user_name, rating)

    activate NS
    NS->>DB: SELECT genre FROM media WHERE name = ?
    DB-->>NS: Genre e.g. scifi

    NS->>DB: SELECT users subscribed to genre
    DB-->>NS: List of subscribed user IDs

    loop For each subscribed user
        NS->>DB: INSERT INTO notifications
    end

    NS-->>RS: Notification count
    deactivate NS

    RS-->>Script: Review object
    deactivate RS

    Script-->>User: Review added successfully
```

## 4. Sequence Diagram - Bulk Review with Threading

```mermaid
sequenceDiagram
    actor User
    participant Script as bulk_review.py
    participant RS as ReviewService
    participant TP as ThreadPool
    participant T1 as Thread 1
    participant T2 as Thread 2
    participant T3 as Thread 3
    participant T4 as Thread 4
    participant DB as SQLite
    participant NS as NotificationService

    User->>Script: Provide CSV path and username
    Script->>RS: bulk_review_from_file(csv_path, user_name, max_workers=4)
    RS->>RS: Parse CSV rows
    
    RS->>TP: Create ThreadPoolExecutor(max_workers=4)
    
    rect rgba(155, 157, 160, 0.33)
        par Thread 1
            RS->>T1: submit(add_review, row1)
            T1->>DB: INSERT review
            T1->>NS: notify_new_review
            T1-->>TP: Review object
        and Thread 2
            RS->>T2: submit(add_review, row2)
            T2->>DB: INSERT review
            T2->>NS: notify_new_review
            T2-->>TP: Review object
        and Thread 3
            RS->>T3: submit(add_review, row3)
            T3->>DB: INSERT review
            T3->>NS: notify_new_review
            T3-->>TP: Review object
        and Thread 4
            RS->>T4: submit(add_review, row4)
            T4->>DB: INSERT review
            T4->>NS: notify_new_review
            T4-->>TP: Review object
        end
    end
    
    TP->>RS: as_completed() yields results
    RS->>Script: List of Review objects
    Script-->>User: All reviews added
```

## 5. Sequence Diagram - Recommendation Generation (Redis Cache Strategy)

```mermaid
sequenceDiagram
    actor User
    participant Script as recommend.py
    participant RecS as RecommendationService
    participant US as UserService
    participant Redis as Redis Cache
    participant DB as SQLite

    User->>Script: Enter username
    Script->>RecS: get_recommendations(user, n=10)
    
    RecS->>US: get_user_by_name(username)
    Note over US,DB: Indexed query (1-2ms)
    US->>DB: SELECT id, name FROM users WHERE name = ?
    DB-->>US: User row
    US->>DB: SELECT genre FROM user_subscriptions WHERE user_id = ?
    DB-->>US: List of subscriptions
    US-->>RecS: User object with subscriptions
    
    rect rgba(155, 157, 160, 0.33)
        Note over RecS,Redis: Redis Cache (TTL: 2 min)
        RecS->>Redis: GET rec:{user}:{n}:{type}
        
        alt Cache Hit
            Redis-->>RecS: Cached recommendations (1-2ms)
            RecS-->>Script: Return cached results
        else Cache Miss or Expired
            Redis-->>RecS: None
            
            RecS->>DB: Query subscribed genres (70%)
            Note over RecS,DB: SELECT ROUND(AVG(r.rating),2), COUNT(*)<br/>FROM (movies UNION ALL songs UNION ALL webshows) m<br/>JOIN reviews r WHERE LOWER(m.genre) IN (subscriptions)
            DB-->>RecS: Top rated items
            
            RecS->>DB: Query trending (30%)
            Note over RecS,DB: SELECT ROUND(AVG(r.rating),2), COUNT(*)<br/>FROM (movies UNION ALL songs UNION ALL webshows) m<br/>JOIN reviews r ORDER BY avg_rating DESC
            DB-->>RecS: Global trending items
            
            RecS->>RecS: Combine and deduplicate
            
            RecS->>Redis: SETEX rec:user:n:type TTL=CACHE_TTL_SECONDS json_results
            Note over RecS,Redis: Cache for 2 min
            
            RecS-->>Script: Return fresh results
        end
    end
    
    Script-->>User: Display recommendations
```

## 6. Sequence Diagram - Credibility-Weighted Rating with Redis Cache

```mermaid
sequenceDiagram
    actor User
    participant Script as media_rating.py
    participant RS as ReviewService
    participant Redis as Redis Cache
    participant DB as SQLite

    User->>Script: Request rating for media
    Script->>RS: get_credibility_adjusted_rating(media_name)
    
    RS->>Redis: GET rating:{media_name}
    rect rgba(155, 157, 160, 0.33)
        alt Cache Hit (within 2 min TTL)
            Redis-->>RS: Cached rating data
            RS-->>Script: Return cached result (1ms)
        else Cache Miss or Expired
            Redis-->>RS: None
            
            RS->>DB: Complex Query with Credibility
            Note over RS,DB: SELECT ROUND(SUM(rating * weight) / SUM(weight), 2)<br/>WHERE weight = 1.0 + (upvotes - downvotes) * 0.1<br/>GROUP BY media_name
            DB-->>RS: Aggregated rating data (50-100ms)
            
            RS->>Redis: SETEX rating:media_name TTL=CACHE_TTL_SECONDS json_result
            Note over RS,Redis: Cache for 2 min
            
            RS-->>Script: Return fresh result
        end
    end
    
    Script-->>User: Display weighted rating
```

## 7. Component Diagram - System Architecture

```mermaid
graph TB
    %% Title: System Architecture - Media Review System

    subgraph CLI["CLI Layer - 14 scripts"]
        direction LR
        S1[create_user.py]
        S2[add_review.py]
        S3[bulk_review.py]
        S4[view_reviews.py]
        S5[vote_review.py]
        S6[search.py]
        S7[recommend.py]
        S8[notifications.py]
        S9[top_rated.py]
        S10[user_activity.py]
        S11[media_rating.py]
        S12[list_media.py]
        S13[list_users.py]
        S14[generate_fake_data.py]
    end

    subgraph Registry["Registry Layer (registry/)"]
        direction TB
        SR[ServiceRegistry<br/>Registry Pattern]
    end

    subgraph Facade["Facade Layer (facades/)"]
        direction TB
        RF[ReportFacade<br/>Facade Pattern]
    end

    subgraph Services["Service Layer (services/)"]
        direction TB
        US[UserService]
        MS[MediaService]
        RS[ReviewService]
        VS[VoteService]
        NS[NotificationService<br/>Observer Pattern]
        RCS[RecommendationService<br/>Redis Caching]
        RPS[ReportService]
    end

    subgraph Models["Domain Models (models/)"]
        direction LR
        User[User]
        Media[Media + Factory]
        Review[Review]
    end

    subgraph Utils["Utilities (utils/)"]
        direction TB
        CC[cache_config.py<br/>Centralized TTL: 2 min]
        DBH[database_helpers.py]
        RH[redis_helpers.py]
        IH[input_helpers.py]
        DH[display_helpers.py]
    end

    subgraph Data["Data Layer"]
        direction LR
        PG[(SQLite<br/>review_system.db)]
        RD[(Redis Cache<br/>Port 6379)]
    end

    %% CLI to Registry/Facade
    S1 --> SR
    S2 --> SR
    S3 --> SR
    S4 --> SR
    S5 --> SR
    S6 --> SR
    S7 --> SR
    S8 --> SR
    S9 --> SR
    S10 --> RF
    S11 --> SR
    S12 --> SR
    S13 --> SR
    S14 --> SR

    %% Registry to Services
    SR -.manages.-> US
    SR -.manages.-> MS
    SR -.manages.-> RS
    SR -.manages.-> VS
    SR -.manages.-> NS
    SR -.manages.-> RCS
    RF -.delegates.-> RPS

    %% Service Dependencies
    RS --> NS
    RCS --> US

    %% Services to Models
    US -.uses.-> User
    MS -.uses.-> Media
    RS -.uses.-> Review

    %% Services to Utils
    US --> DBH
    MS --> DBH
    RS --> DBH
    VS --> DBH
    NS --> DBH
    RCS --> DBH
    RPS --> DBH
    
    RCS --> RH
    RS --> RH
    RCS -.uses.-> CC
    RS -.uses.-> CC
    RPS -.uses.-> CC

    %% Utils to Data
    DBH --> PG
    RH --> RD
```

## 8. Entity Relationship Diagram

```mermaid
erDiagram
    %% Title: Database Schema - Media Review System

    users ||--o{ user_subscriptions : has
    users ||--o{ reviews : writes
    users ||--o{ notifications : receives
    users ||--o{ review_votes : casts

    movies ||--o{ reviews : reviewed_in
    songs ||--o{ reviews : reviewed_in
    webshows ||--o{ reviews : reviewed_in

    reviews ||--o{ review_votes : has

    users {
        int id PK
        text name UK
    }

    user_subscriptions {
        int id PK
        int user_id FK
        text genre
    }

    movies {
        int id PK
        text name UK
        text genre
        text creator
        text studio
        int release_year
        int seasons
    }

    songs {
        int id PK
        text name UK
        text genre
        text creator
        text studio
        int release_year
        int seasons
    }

    webshows {
        int id PK
        text name UK
        text genre
        text creator
        text studio
        int release_year
        int seasons
    }

    reviews {
        int id PK
        text media_name
        text user_name
        real rating
        text comment
        text created_at
        int upvotes
        int downvotes
    }

    review_votes {
        int id PK
        int review_id FK
        text user_name
        text vote_type
    }

    notifications {
        int id PK
        int user_id FK
        text message
        text media_name
        int is_read
        text created_at
    }
```

## 9. State Diagram - Review Lifecycle

```mermaid
stateDiagram-v2
    %% Title: Review Lifecycle State Diagram

    [*] --> Submitted : User submits review
    Submitted --> Validating : Check constraints
    Validating --> Invalid : User or media not found
    Validating --> Persisting : Validation passed
    Invalid --> [*] : Return error
    Persisting --> Persisted : INSERT INTO reviews
    Persisted --> Notifying : Trigger Observer Pattern

    state Notifying {
        [*] --> CheckingSubscribers
        CheckingSubscribers --> NoSubscribers : No matches
        CheckingSubscribers --> CreatingNotifications : Users found
        NoSubscribers --> [*]
        CreatingNotifications --> [*] : Notifications inserted
    }

    Notifying --> Complete : Notifications sent
    Complete --> [*] : Review added successfully
```

## 10. Activity Diagram - Recommendation Algorithm

```mermaid
flowchart TD
    %% Title: Recommendation Algorithm Flow

    Start([User requests recommendations]) --> GetUser[Get User from UserService]
    GetUser --> CheckCache{Check Redis Cache}

    CheckCache -->|Cache Hit| ReturnCached[Return cached results FAST 1-2ms]
    CheckCache -->|Cache Miss| CheckSubs{User has subscriptions?}

    CheckSubs -->|Yes| QueryGenre[Query subscribed genres via SQLite UNION ALL - 70 pct]
    CheckSubs -->|No| SkipGenre[Skip to trending]

    QueryGenre --> LimitGenre[Limit 5 per genre - Order by rating DESC]
    LimitGenre --> MergeGenre[Collect genre results]
    SkipGenre --> MergeGenre

    MergeGenre --> CheckRemaining{Remaining slots?}

    CheckRemaining -->|Yes| QueryTrending[Query global trending - 30 pct]
    CheckRemaining -->|No| CacheResults

    QueryTrending --> Deduplicate[Exclude already seen media]
    Deduplicate --> FillSlots[Fill remaining slots up to n=10]
    FillSlots --> CacheResults[Cache in Redis TTL 2 min]

    CacheResults --> Return[Return combined recommendations]
    ReturnCached --> DisplayResults
    Return --> DisplayResults([Display to user])
```

## 11. Deployment Diagram

```mermaid
graph TB
    subgraph UserMachine["User Machine - Windows"]
        subgraph OptRedis["Optional: Redis on localhost:6379"]
            Redis[Redis Server<br/>Port: 6379<br/>Docker or WSL or native]
        end

        subgraph PyEnv["Python Virtual Environment - uv"]
            Main[main.py<br/>argparse dispatcher]
            Scripts[CLI Scripts<br/>src/scripts]
            Registry[Registry Layer<br/>src/registry]
            Facade[Facade Layer<br/>src/facades]
            Services[Service Layer<br/>src/services]
            Database[src/database/database_op.py<br/>SQLite schema init]
            Models[Domain Models<br/>src/models]
            Utils[src/utils<br/>database_helpers, redis_helpers<br/>cache_config, input, display]
        end

        SQLiteFile[(SQLite Database<br/>review_system.db<br/>WAL mode)]
    end

    Main --> Scripts
    Scripts --> Registry
    Scripts --> Facade
    Registry --> Services
    Facade --> Services
    Services --> Models
    Services --> Database
    Database --> Utils
    Services --> Utils
    Utils --> SQLiteFile
    Utils -.optional.-> Redis
```
