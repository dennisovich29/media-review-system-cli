# UML Diagrams

## 1. Class Diagram - Core Domain Models

```mermaid
classDiagram
    class User {
        +int id
        +string name
        +list~string~ subscriptions
        +__init__(name, subscriptions)
    }

    class Media {
        <<abstract>>
        +int id
        +string name
        +string genre
        +string creator
        +string studio
        +int release_year
        +int seasons
        +get_type() string
    }

    class Movie {
        +string director
        +get_type() string
    }

    class Song {
        +string artist
        +string album
        +get_type() string
    }

    class WebShow {
        +string director
        +int seasons
        +get_type() string
    }

    class Review {
        +int id
        +string media_name
        +string user_name
        +float rating
        +string comment
        +datetime created_at
        +__init__(media_name, user_name, rating, comment)
    }

    class MediaFactory {
        <<factory>>
        +create_media(type, data) Media
    }

    Media <|-- Movie
    Media <|-- Song
    Media <|-- WebShow
    MediaFactory ..> Media : creates
<!-- [MermaidChart: 32bc5a64-5682-4467-be40-ff0a9f9b2a51] -->
```

## 2. Class Diagram - Service Layer

```mermaid
---
id: 6c2c8cea-2a3d-4c98-a2e4-ad7e8637c45f
---
classDiagram
    class UserService {
        +create_user(name, subscriptions) User
        +get_user_by_name(name) User
        +get_user_by_id(id) User
        +subscribe_user(user_name, genre)
        +unsubscribe_user(user_name, genre)
        +list_all_users() list~User~
    }

    class MediaService {
        +add_media(media) Media
        +search_by_title(title, use_fulltext) list~Media~
        +search_by_genre(genre) list~Media~
        +list_media(media_type) list~Media~
        +get_media_by_name(name) Media
    }

    class ReviewService {
        -NotificationService _notification_service
        -CacheService _cache_service
        +add_review(media, user, rating, comment) Review
        +bulk_review_from_file(path, user, threading) list~Review~
        +get_reviews_for_media(media_name) list~Review~
        +get_reviews_by_user(user_name) list~Review~
        +get_top_rated(n, media_type) list~tuple~
        -_bulk_review_threaded(reviews, user, workers) list~Review~
    }

    class NotificationService {
        +notify_new_review(media, user, rating)
        +get_user_notifications(user_name, unread_only) list~dict~
        +mark_as_read(notification_ids)
    }

    class RecommendationService {
        -UserService user_service
        +get_recommendations(user_name, n, media_type) list~dict~
        -_get_genre_recommendations(genres, limit, type) list~dict~
        -_get_trending(limit, media_type) list~dict~
    }

    class RedisService {
        +get_redis() Redis
        +get_user_id_by_name(name, db_query) int
        +get_media_genre(name, db_query) string
        +clear_lookup_cache()
    }

    ReviewService --> NotificationService : notifies
    RecommendationService --> UserService : uses
    UserService ..> RedisService : caches
    MediaService ..> RedisService : caches
    NotificationService ..> RedisService : caches
```

## 3. Sequence Diagram - Add Review with Notifications

```mermaid
---
id: ce4d1ec8-864c-4e3f-9263-642bc76696c8
---
sequenceDiagram
    actor User
    participant Script as add_review.py
    participant RS as ReviewService
    participant DB as PostgreSQL
    participant NS as NotificationService
    participant Redis as Redis Cache

    User->>Script: Enter username
    Script->>DB: Get user by name
    DB-->>Script: User object
    
    User->>Script: Enter media name
    Script->>DB: Search media
    DB-->>Script: Media object
    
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

## 5. Sequence Diagram - Recommendation Generation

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
    US->>Redis: GET user_id:{username}
    alt Cache Hit
        Redis-->>US: user_id
    else Cache Miss
        US->>DB: SELECT id FROM users
        DB-->>US: user_id
        US->>Redis: SETEX user_id:{username}
    end
    US-->>RecS: User object with subscriptions
    
    RecS->>DB: Query subscribed genres (70%)
    Note over RecS,DB: SELECT AVG(rating)<br/>WHERE genre IN (subscriptions)<br/>GROUP BY name, genre<br/>ORDER BY rating DESC
    DB-->>RecS: Top rated in subscribed genres
    
    RecS->>DB: Query trending (30%)
    Note over RecS,DB: SELECT AVG(rating)<br/>GROUP BY name, genre<br/>HAVING COUNT >= 3<br/>ORDER BY rating DESC
    DB-->>RecS: Global trending media
    
    RecS->>RecS: Combine & deduplicate
    RecS-->>Script: List of recommendations
    Script-->>User: Display recommendations
```

## 6. Sequence Diagram - Redis Cache Flow

```mermaid
sequenceDiagram
    actor Service
    participant Redis as redis.py
    participant RedisDB as Redis Server
    participant DB as PostgreSQL

    Service->>Redis: get_user_id_by_name("Dennis", db_query)
    Redis->>RedisDB: GET user_id:dennis
    
    alt Cache Hit
        RedisDB-->>Redis: user_id (101)
        Redis-->>Service: 101 (1ms)
    else Cache Miss
        RedisDB-->>Redis: None
        Redis->>DB: db_query("Dennis")
        DB-->>Redis: user_id (101)
        Redis->>RedisDB: SETEX user_id:dennis 3600 101
        Redis-->>Service: 101 (10ms)
    end
```

## 7. Component Diagram - System Architecture

```mermaid
graph TB
    subgraph "CLI Scripts"
        A[create_user.py]
        B[add_review.py]
        C[bulk_review.py]
        D[search.py]
        E[recommend.py]
        F[notifications.py]
    end
    
    subgraph "Service Layer"
        G[UserService]
        H[MediaService]
        I[ReviewService]
        J[NotificationService]
        K[RecommendationService]
        L[RedisService]
    end
    
    subgraph "Data Layer"
        M[(PostgreSQL)]
        N[(Redis Cache)]
    end
    
    A --> G
    B --> I
    B --> H
    B --> G
    C --> I
    D --> H
    E --> K
    F --> J
    
    G --> L
    H --> L
    I --> J
    I --> L
    J --> L
    K --> G
    
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> N
    L --> M
    
    style M fill:#326CE5
    style N fill:#DC382D
```

## 8. Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ user_subscriptions : has
    users ||--o{ reviews : writes
    users ||--o{ notifications : receives
    
    movies ||--o{ reviews : reviewed_in
    songs ||--o{ reviews : reviewed_in
    webshows ||--o{ reviews : reviewed_in
    
    users {
        int id PK
        citext name UK
    }
    
    user_subscriptions {
        int user_id FK
        citext genre
    }
    
    movies {
        int id PK
        citext name UK
        citext genre
        citext creator
        citext studio
        int release_year
        int seasons
    }
    
    songs {
        int id PK
        citext name UK
        citext genre
        citext creator
        citext studio
        int release_year
        int seasons
    }
    
    webshows {
        int id PK
        citext name UK
        citext genre
        citext creator
        citext studio
        int release_year
        int seasons
    }
    
    reviews {
        int id PK
        citext media_name
        citext user_name
        numeric rating
        text comment
        timestamp created_at
    }
    
    notifications {
        int id PK
        int user_id FK
        text message
        citext media_name
        boolean is_read
        timestamp created_at
    }
```

## 9. State Diagram - Review Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Submitted: User submits review
    Submitted --> Validating: Check user & media exist
    Validating --> Invalid: User/media not found
    Validating --> Persisting: Validation passed
    
    Invalid --> [*]: Error returned
    
    Persisting --> Persisted: INSERT INTO reviews
    Persisted --> Notifying: Trigger notification service
    
    Notifying --> CheckingSubscribers: Find subscribed users
    CheckingSubscribers --> NoSubscribers: No matches
    CheckingSubscribers --> CreatingNotifications: Users found
    
    NoSubscribers --> Complete
    CreatingNotifications --> Complete: Notifications inserted
    Complete --> [*]: Review added successfully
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
    
    style Start fill:#90EE90
    style End fill:#FFB6C1
    style QueryGenre fill:#87CEEB
    style QueryTrending fill:#FFD700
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
    
    style Redis fill:#DC382D
    style Postgres fill:#326CE5
    style Scripts fill:#90EE90
    style Services fill:#FFD700
    style Models fill:#87CEEB
```
