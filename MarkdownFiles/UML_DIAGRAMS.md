# UML Diagrams

## Project Structure

```
ReviewSystemCli/
├── src/
│   ├── factory/                    # Factory Pattern
│   │   ├── service_factory.py     # Singleton service factory
│   │   └── report_factory.py      # Report generation factory
│   ├── models/                     # Domain Models
│   │   ├── user.py                # User model
│   │   ├── media.py               # Media models + MediaFactory
│   │   └── review.py              # Review model (with votes)
│   ├── services/                   # Business Logic
│   │   ├── database.py            # PostgreSQL connection
│   │   ├── redis.py               # Redis cache service
│   │   ├── user_service.py        # User operations
│   │   ├── media_service.py       # Media operations
│   │   ├── review_service.py      # Review operations (Observer)
│   │   ├── vote_service.py        # Voting operations
│   │   ├── notification_service.py # Observer for reviews
│   │   ├── recommendation_service.py # Recommendations
│   │   └── report_service.py      # User activity reports
│   ├── scripts/                    # CLI Scripts
│   │   ├── create_user.py
│   │   ├── add_review.py
│   │   ├── bulk_review.py
│   │   ├── view_reviews.py
│   │   ├── vote_review.py
│   │   ├── search.py
│   │   ├── recommend.py
│   │   ├── top_rated.py
│   │   ├── notifications.py
│   │   ├── user_activity.py       # Activity reports
│   │   ├── media_rating.py        # Credibility-weighted ratings
│   │   ├── list_media.py          # List all media with Redis cache
│   │   ├── cache_refresher.py     # Background daemon (10-min refresh)
│   │   └── ...
│   ├── utils/                      # Utilities
│   │   ├── cache_config.py        # Centralized cache TTL & config
│   │   ├── database_helpers.py    # PostgreSQL helpers
│   │   ├── redis_helpers.py       # Redis connection singleton
│   │   ├── input_helpers.py       # User input validation
│   │   └── display_helpers.py     # Output formatting
│   └── main.py                     # CLI entry point
└── pyproject.toml
```

## 1. Class Diagram - Core Domain Models

```mermaid
---
title: Domain Models - Media Review System
---
classDiagram
    %% Core Domain Models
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
        +int|None id
        +string name
        +string genre
        +string media_type
        +string creator
        +string studio
        +int release_year
        +int seasons
        +string _creator_label$
        +string _studio_label$
        +detail_str()* string
        +__repr__() string
    }

    class Movie {
        +string _creator_label$ = "Director"
        +string _studio_label$ = "Studio"
        +__init__(name, genre, creator, studio, release_year)
        +detail_str() string
    }

    class Song {
        +string _creator_label$ = "Artist"
        +string _studio_label$ = "Album"
        +__init__(name, genre, creator, studio, release_year)
        +detail_str() string
    }

    class WebShow {
        +string _creator_label$ = "Creator"
        +string _studio_label$ = "Platform"
        +__init__(name, genre, creator, studio, release_year, seasons)
        +detail_str() string
    }

    class Review {
        +int id
        +string media_name
        +string user_name
        +float rating
        +string comment
        +datetime created_at
        +int upvotes
        +int downvotes
        +__init__(media_name, user_name, rating, comment)
        +net_score() int
        +__repr__() string
    }

    class MediaFactory {
        <<factory>>
        -dict~string,type~ _registry$
        +supported_types()$ list~string~
        +create(media_type, name, genre, **kwargs)$ Media
    }

    %% Relationships
    Media <|-- Movie : Inheritance
    Media <|-- Song : Inheritance
    Media <|-- WebShow : Inheritance
    MediaFactory ..> Media : creates
    MediaFactory --> Movie : registry["movie"]
    MediaFactory --> Song : registry["song"]
    MediaFactory --> WebShow : registry["webshow"]

    %% Notes
    note for MediaFactory "Factory Pattern: Creates correct Media subclass\nbased on media_type string parameter.\nSupports: movie, song, webshow"
    note for Media "Abstract base class with polymorphic\ndetail_str() method for type-specific display"
```

## 2. Class Diagram - Service Layer & Factories

```mermaid
---
title: Service Layer & Factories - Media Review System
---
classDiagram
    %% Factory Pattern
    class ServiceFactory {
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

    class ReportFactory {
        <<singleton>>
        -ReportService _report_service$
        +get_report_service()$ ReportService
        +generate_user_activity_report(user_name)$ dict
        +generate_user_reviews_report(user_name, limit)$ list
        +generate_user_votes_report(user_name)$ list
    }

    %% Core Services
    class UserService {
        +create_user(name, subscriptions) User
        +get_user_by_name(name) User|None
        +get_user_by_id(id) User|None
        +list_users() list~User~
        +subscribe_user(name, genre) User
        -_row_to_user(conn, row)$ User
    }

    class MediaService {
        -dict _TABLE_BY_TYPE$
        +add_media(media_type, name, genre, **kwargs) Media
        +get_media_by_name(name) Media|None
        +list_media(media_type) list~Media~
        +search_by_title(title, use_fulltext) list~Media~
        -_row_to_media(row)$ Media
    }

    class ReviewService {
        -NotificationService _notification_service
        -CacheService _cache_service
        +__init__(notification_service, cache_service)
        +add_review(media_name, user_name, rating, comment) Review
        +bulk_review_from_file(path, user, use_threading, max_workers) list~Review~
        +get_reviews_for_media(media_name) list~Review~
        +get_reviews_by_user(user_name) list~Review~
        +get_top_rated(n, media_type) list~tuple~
        +get_credibility_adjusted_rating(media_name) dict
        -_bulk_review_threaded(user_name, rows, max_workers) list~Review~
        -_bulk_review_sequential(user_name, rows) list~Review~
        -_row_to_review(row)$ Review
    }

    class VoteService {
        +upvote_review(review_id, user_name) dict
        +downvote_review(review_id, user_name) dict
        +get_vote_stats(review_id) dict|None
        +get_user_votes(user_name) list~dict~
        -_vote_review(review_id, user_name, vote_type) dict
    }

    class NotificationService {
        <<observer>>
        +notify_new_review(media_name, reviewer_name, rating) int
        +get_user_notifications(user_name, unread_only) list~dict~
        +mark_as_read(user_name, notification_id) int
        +get_unread_count(user_name) int
    }

    class RecommendationService {
        -UserService user_service
        -Redis redis_client
        +__init__(user_service)
        +get_recommendations(user_name, n, media_type) list~dict~
        -_get_genre_recommendations(genres, limit_per_genre, media_type) list~dict~
        -_get_trending(limit, media_type) list~dict~
    }

    class CacheConfig {
        <<config>>
        +int CACHE_TTL_SECONDS$ = 600
        +int CACHE_TTL_MINUTES$ = 10
        +int MATERIALIZED_VIEW_REFRESH_MINUTES$ = 10
        +string CACHE_PREFIX_RECOMMENDATIONS$ = "rec"
        +string CACHE_PREFIX_RATING$ = "rating"
        +string CACHE_PREFIX_MEDIA_LIST$ = "media_list"
        +string CACHE_PREFIX_USER_REPORT$ = "user_report"
    }

    class ReportService {
        +get_user_activity_report(user_name) dict|None
        +get_user_reviews(user_name, limit) list~dict~
        +get_user_votes(user_name) list~dict~
    }

    class RedisService {
        <<utility>>
        +get_redis()$ Redis|None
    }

    class DatabaseService {
        <<utility>>
        +get_connection()$ Connection
        +get_user_id_by_name(name)$ int|None
        +get_media_genre(name)$ string|None
        +init_db()$
    }

    %% Relationships
    ServiceFactory --> UserService : creates
    ServiceFactory --> MediaService : creates
    ServiceFactory --> ReviewService : creates
    ServiceFactory --> VoteService : creates
    ServiceFactory --> NotificationService : creates
    ServiceFactory --> RecommendationService : creates
    
    RecommendationService ..> CacheConfig : uses constants
    ReviewService ..> CacheConfig : uses constants
    ReportService ..> CacheConfig : uses constants
```

## 3. Sequence Diagram - Add Review with Notifications

```mermaid
---
title: Add Review with Notifications - Media Review System
---
sequenceDiagram
    actor User
    participant Script as add_review.py
    participant SF as ServiceFactory
    participant RS as ReviewService
    participant DB as PostgreSQL
    participant NS as NotificationService
    participant Redis

    User->>Script: Enter username
    Script->>SF: get_user_service()
    SF-->>Script: UserService
    Script->>DB: Get user by name
    DB-->>Script: User object
    
    User->>Script: Enter media name
    Script->>SF: get_media_service()
    SF-->>Script: MediaService
    Script->>DB: Search media
    DB-->>Script: Media object
    
    User->>Script: Enter rating & comment
    Script->>SF: get_review_service()
    SF-->>Script: ReviewService
    Script->>RS: add_review(media_name, user_name, rating, comment)
    
    activate RS
    RS->>DB: INSERT INTO reviews VALUES(...)
    DB-->>RS: Review ID
    RS->>DB: SELECT review by ID
    DB-->>RS: Review row
    
    Note over RS,NS: Observer Pattern Notification
    RS->>NS: notify_new_review(media_name, user_name, rating)
    
    activate NS
    NS->>DB: SELECT genre FROM media WHERE name = ?
    DB-->>NS: Genre (e.g., "scifi")
    
    NS->>DB: SELECT users WHERE subscribed to genre
    DB-->>NS: List of subscribed user IDs
    
    loop For each subscribed user
        NS->>DB: INSERT INTO notifications
    end
    
    NS-->>RS: Notification count
    deactivate NS
    
    RS-->>Script: Review object
    deactivate RS
    
    Script-->>User: ✅ Review added successfully
    User->>Script: Enter rating & comment
    Script->>RS: add_review(media, user, rating, comment)
    
    RS->>DB: INSERT INTO reviews
    DB-->>RS: Review ID
    
    RS->>NS: notify_new_review(media, user, rating)
    
    NS->>Redis: GET media_genre:{media}
    alt Cache Hit
        Redis-->>NS: genre (cached)
    else Cache Miss
        NS->>DB: SELECT genre FROM media
        DB-->>NS: genre
        NS->>Redis: SETEX media_genre:{media}
    end
    
    NS->>DB: SELECT subscribed users
    DB-->>NS: List of user IDs
    
    loop For each subscribed user
        NS->>DB: INSERT notification
    end
    
    NS-->>RS: Notifications sent
    RS-->>Script: Review object
    Script-->>User: ✔ Review added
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
    participant DB as PostgreSQL
    participant NS as NotificationService

    User->>Script: Provide CSV file
    Script->>RS: bulk_review_from_file(csv, user, threading=True)
    RS->>RS: Parse CSV rows
    
    RS->>TP: Create ThreadPoolExecutor(max_workers=4)
    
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
    
    TP->>RS: as_completed() yields results
    RS->>Script: List of Review objects
    Script-->>User: ✔ All reviews added
```

## 5. Sequence Diagram - Recommendation Generation (3-Tier Cache Strategy)

```mermaid
sequenceDiagram
    actor User
    participant Script as recommend.py
    participant RecS as RecommendationService
    participant US as UserService
    participant Redis as Redis Cache
    participant DB as PostgreSQL

    User->>Script: Enter username
    Script->>RecS: get_recommendations(user, n=10)
    
    RecS->>US: get_user_by_name(username)
    Note over US,DB: Indexed query (1-2ms)
    US->>DB: SELECT id, name FROM users WHERE name = ?
    DB-->>US: User row
    US->>DB: SELECT genre FROM user_subscriptions WHERE user_id = ?
    DB-->>US: List of subscriptions
    US-->>RecS: User object with subscriptions
    
    rect rgb(103, 102, 102)
        Note over RecS,Redis: Tier 1: Redis Cache (TTL: 10 min - standardized)
        RecS->>Redis: GET rec:{user}:{n}:{type}
        
        alt Cache Hit - Fresh Data
            Redis-->>RecS: Cached recommendations (1-2ms)
            RecS-->>Script: Return cached results
        else Cache Miss or Expired
            Redis-->>RecS: None
            
            rect rgb(124, 124, 125)
                Note over RecS,DB: Tier 2: Materialized View (Pre-computed)
                RecS->>DB: Query subscribed genres (70%)
                Note over RecS,DB: SELECT AVG(rating), COUNT(*)<br/>FROM media_all_cached + reviews<br/>WHERE genre IN (subscriptions)<br/>Uses: idx_media_cached_genre
                DB-->>RecS: Top rated (10-30ms)
                
                RecS->>DB: Query trending (30%)
                Note over RecS,DB: SELECT AVG(rating), COUNT(*)<br/>FROM media_all_cached + reviews<br/>Uses: idx_reviews_media_name
                DB-->>RecS: Global trending (10-30ms)
            end
            
            RecS->>RecS: Combine & deduplicate
            
            RecS->>Redis: SETEX rec:{user}:{n}:{type} CACHE_TTL_SECONDS <results>
            Note over RecS,Redis: Cache for 10 min (standardized TTL)
            
            RecS-->>Script: Return fresh results
        end
    end
    
    Script-->>User: Display recommendations
    
    Note over RecS,DB: Fallback: If materialized view stale,<br/>query real-time from media tables<br/>MV auto-refresh: 10 min (matches cache TTL)
```

## 6. Sequence Diagram - Credibility-Weighted Rating with Redis Cache

```mermaid
sequenceDiagram
    actor User
    participant Script as media_rating.py
    participant RS as ReviewService
    participant Redis as Redis Cache
    participant DB as PostgreSQL

    User->>Script: Request rating for media
    Script->>RS: get_credibility_adjusted_rating(media_name)
    
    RS->>Redis: GET rating:{media_name}
    
    alt Cache Hit (within 10 min TTL)
        Redis-->>RS: Cached rating data
        RS-->>Script: Return cached result (1ms)
    else Cache Miss or Expired
        Redis-->>RS: None
        
        RS->>DB: Complex Query with Credibility
        Note over RS,DB: SELECT SUM(rating * credibility_weight)<br/>/ SUM(credibility_weight)<br/>WHERE credibility = 1.0 + (upvotes - downvotes) * 0.1<br/>GROUP BY media_name
        DB-->>RS: Aggregated rating data (50-100ms)
        
        RS->>Redis: SETEX rating:{media_name} CACHE_TTL_SECONDS <result>
        Note over RS,Redis: Cache for 10 min (standardized TTL)
        
        RS-->>Script: Return fresh result
    end
    
    Script-->>User: Display weighted rating
```

## 7. Component Diagram - System Architecture

```mermaid
---
title: System Architecture - Media Review System
---
graph TB
    subgraph CLI["CLI Layer (scripts/)"]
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
    end

    subgraph Factory["Factory Layer (factory/)"]
        direction TB
        SF[ServiceFactory<br/>Singleton Pattern]
        RF[ReportFactory<br/>Singleton Pattern]
    end

    subgraph Services["Service Layer (services/)"]
        direction TB
        US[UserService]
        MS[MediaService]
        RS[ReviewService]
        VS[VoteService]
        NS[NotificationService<br/>Observer Pattern]
        RCS[RecommendationService<br/>3-Tier Caching]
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
        CC[cache_config.py<br/>Centralized TTL: 10 min]
        DBH[database_helpers.py]
        RH[redis_helpers.py]
        IH[input_helpers.py]
        DH[display_helpers.py]
    end

    subgraph Data["Data Layer"]
        direction LR
        PG[(PostgreSQL<br/>Port 5433)]
        RD[(Redis Cache<br/>Port 6379)]
    end

    %% CLI to Factory
    S1 --> SF
    S2 --> SF
    S3 --> SF
    S4 --> SF
    S5 --> SF
    S6 --> SF
    S7 --> SF
    S8 --> SF
    S9 --> SF
    S10 --> RF
    S11 --> SF

    %% Factory to Services
    SF -.creates.-> US
    SF -.creates.-> MS
    SF -.creates.-> RS
    SF -.creates.-> VS
    SF -.creates.-> NS
    SF -.creates.-> RCS
    RF -.creates.-> RPS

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
---
title: Database Schema - Media Review System
---
erDiagram
    users ||--o{ user_subscriptions : has
    users ||--o{ reviews : writes
    users ||--o{ notifications : receives
    users ||--o{ review_votes : casts
    
    movies ||--o{ reviews : "reviewed_in"
    songs ||--o{ reviews : "reviewed_in"
    webshows ||--o{ reviews : "reviewed_in"
    
    reviews ||--o{ review_votes : has
    
    users {
        int id PK "AUTO_INCREMENT"
        citext name UK "Case-insensitive unique"
    }
    
    user_subscriptions {
        int id PK "AUTO_INCREMENT"
        int user_id FK "References users(id)"
        citext genre "Case-insensitive"
    }
    
    movies {
        int id PK "AUTO_INCREMENT"
        citext name UK "Case-insensitive unique"
        citext genre "Case-insensitive"
        citext creator "Director name"
        citext studio "Production studio"
        int release_year
        int seasons "Always 0 for movies"
    }
    
    songs {
        int id PK "AUTO_INCREMENT"
        citext name UK "Case-insensitive unique"
        citext genre "Case-insensitive"
        citext creator "Artist name"
        citext studio "Album name"
        int release_year
        int seasons "Always 0 for songs"
    }
    
    webshows {
        int id PK "AUTO_INCREMENT"
        citext name UK "Case-insensitive unique"
        citext genre "Case-insensitive"
        citext creator "Showrunner/Creator"
        citext studio "Platform/Network"
        int release_year
        int seasons "Number of seasons"
    }
    
    reviews {
        int id PK "AUTO_INCREMENT"
        citext media_name "References media"
        citext user_name "References users"
        numeric rating "1.0 to 5.0"
        text comment
        timestamp created_at "Default: NOW()"
        int upvotes "Default: 0"
        int downvotes "Default: 0"
    }
    
    review_votes {
        int id PK "AUTO_INCREMENT"
        int review_id FK "References reviews(id)"
        citext user_name "Voter username"
        text vote_type "upvote or downvote"
        timestamp voted_at "Default: NOW()"
    }
    
    notifications {
        int id PK "AUTO_INCREMENT"
        int user_id FK "References users(id)"
        text message "Notification text"
        citext media_name "Related media"
        boolean is_read "Default: FALSE"
        timestamp created_at "Default: NOW()"
    }
```

## 9. State Diagram - Review Lifecycle

```mermaid
---
title: Review Lifecycle State Diagram - Media Review System
---
stateDiagram-v2
    [*] --> Submitted : User submits review
    
    Submitted --> Validating : Check constraints
    
    Validating --> Invalid : User/media not found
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
    
    note right of Validating
        Checks:
        - User exists
        - Media exists
    end note
```

## 10. Activity Diagram - Recommendation Algorithm

```mermaid
---
title: Recommendation Algorithm Flow - Media Review System
---
flowchart TD
    Start([User requests recommendations]) --> GetUser[Get User object<br/>from UserService]
    GetUser --> CheckCache{Check Redis Cache<br/>Tier 1: 1-2ms}
    
    CheckCache -->|Cache Hit| ReturnCached[Return cached results<br/>⚡ FAST: 1-2ms]
    CheckCache -->|Cache Miss| CheckSubs{User has<br/>subscriptions?}
    
    CheckSubs -->|Yes| QueryGenre["Query subscribed genres<br/>Tier 2: Materialized View<br/>Limit: 70% of results"]
    CheckSubs -->|No| SkipGenre[Skip to trending]
    
    QueryGenre --> LimitGenre[Limit 5 per genre<br/>Order by rating DESC]
    LimitGenre --> MergeGenre[Collect genre results]
    SkipGenre --> MergeGenre
    
    MergeGenre --> CheckRemaining{Remaining<br/>slots?}
    
    CheckRemaining -->|Yes| QueryTrending["Query global trending<br/>30% of results<br/>Order by review count + rating"]
    CheckRemaining -->|No| CacheResults
    
    QueryTrending --> Deduplicate[Exclude already seen media<br/>Avoid duplicates]
    Deduplicate --> FillSlots[Fill remaining slots<br/>up to n=10]
    FillSlots --> CacheResults[Cache in Redis<br/>TTL: 10 min - standardized]
    
    CacheResults --> Return[Return combined recommendations]
    ReturnCached --> DisplayResults
    Return --> DisplayResults([Display to user])

```

## 10. Activity Diagram - Recommendation Algorithm

```mermaid
flowchart TD
    Start([User requests recommendations]) --> GetUser[Get User object]
    GetUser --> CheckSubs{User has<br/>subscriptions?}
    
    CheckSubs -->|Yes| QueryGenre[Query subscribed genres<br/>70% of results]
    CheckSubs -->|No| Skip[Skip to trending]
    
    QueryGenre --> LimitGenre[Limit 5 per genre]
    LimitGenre --> MergeGenre[Collect genre results]
    Skip --> MergeGenre
    
    MergeGenre --> CheckRemaining{Remaining<br/>slots?}
    
    CheckRemaining -->|Yes| QueryTrending[Query global trending<br/>30% of results]
    CheckRemaining -->|No| Return
    
    QueryTrending --> Deduplicate[Exclude already seen media]
    Deduplicate --> FillSlots[Fill remaining slots]
    FillSlots --> Return[Return combined recommendations]
    Return --> End([Display to user])
```

## 11. Deployment Diagram

```mermaid
graph TB
    subgraph "User Machine (Windows)"
        subgraph "Rancher Desktop / Docker"
            Redis[Redis Container<br/>Port: 6379]
            Postgres[PostgreSQL Container<br/>Port: 5433]
        end
        
        subgraph "Python Virtual Environment (uv)"
            Scripts[CLI Scripts<br/>src/scripts/*.py]
            Services[Service Layer<br/>src/services/*.py]
            Models[Domain Models<br/>src/models/*.py]
        end
    end
    
    Scripts --> Services
    Services --> Models
    Services --> Redis
    Services --> Postgres
```
