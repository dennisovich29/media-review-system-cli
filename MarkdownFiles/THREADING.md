# Threading & Concurrency

## Overview

The Review System uses **threading** for parallel processing of bulk review operations, while PostgreSQL's **MVCC (Multi-Version Concurrency Control)** handles concurrent database writes.

## Where Threading is Used

### 1. Bulk Review Processing (`ReviewService`)

**Location:** `src/services/review_service.py`

**Purpose:** Process multiple reviews simultaneously from CSV file

**Implementation:**
```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def bulk_review_from_file(
    self, 
    file_path: str, 
    user_name: str, 
    use_threading: bool = True, 
    max_workers: int = 4
) -> list[Review]:
```

**Thread Configuration:**
- **max_workers = 4**: Maximum 4 concurrent threads
- **ThreadPoolExecutor**: Python's built-in thread pool manager
- **as_completed()**: Yields results as threads finish

**Workflow:**
```
CSV File (100 reviews)
    ↓
Parse all rows into list
    ↓
Create ThreadPoolExecutor(max_workers=4)
    ↓
Submit each review to thread pool
    ├─> Thread 1: Review 1-25
    ├─> Thread 2: Review 26-50
    ├─> Thread 3: Review 51-75
    └─> Thread 4: Review 76-100
    ↓
Each thread executes: add_review()
    ├─> PostgreSQL INSERT (parallel via MVCC)
    ├─> NotificationService (parallel)
    └─> Return Review object
    ↓
as_completed() collects results
    └─> Print progress every 20 reviews
```

**Code Structure:**
```python
def _bulk_review_threaded(
    self, 
    reviews: list[tuple], 
    user_name: str, 
    max_workers: int
) -> list[Review]:
    results = []
    
    # Create thread pool
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = {
            executor.submit(
                self.add_review, 
                media_name, 
                user_name, 
                rating, 
                comment
            ): i
            for i, (media_name, rating, comment) in enumerate(reviews)
        }
        
        # Collect results as they complete
        for future in as_completed(futures):
            try:
                review = future.result()
                results.append(review)
                
                # Progress indicator
                if len(results) % 20 == 0:
                    print(f"  ✔ {len(results)} reviews added...")
            except Exception as e:
                print(f"  ✘ Error: {e}")
    
    return results
```

## Threading Performance Benefits

### Without Threading (Sequential)
```
Review 1:  10ms (DB insert) + 5ms (notification) = 15ms
Review 2:  15ms
Review 3:  15ms
...
Review 100: 15ms
--------------------
Total: 1500ms (1.5 seconds)
```

### With Threading (4 workers)
```
Thread 1: Review 1-25   = 375ms
Thread 2: Review 26-50  = 375ms  } Parallel execution
Thread 3: Review 51-75  = 375ms  }
Thread 4: Review 76-100 = 375ms
--------------------
Total: ~400ms (0.4 seconds) - 3.75x faster
```

## PostgreSQL Concurrency (MVCC)

### How PostgreSQL Handles Concurrent Writes

**MVCC (Multi-Version Concurrency Control):**
- Each transaction sees a **snapshot** of the database
- **No locking** on reads (SELECT)
- **Row-level locking** on writes (INSERT/UPDATE)
- Multiple transactions can write to **different rows** simultaneously

**Example: 4 threads inserting reviews simultaneously**
```
Thread 1: INSERT review (id=1001) → Row lock on id=1001
Thread 2: INSERT review (id=1002) → Row lock on id=1002  } Parallel
Thread 3: INSERT review (id=1003) → Row lock on id=1003  } No blocking
Thread 4: INSERT review (id=1004) → Row lock on id=1004
```

**No conflicts because:**
- Each INSERT creates a **new row** (different row IDs)
- PostgreSQL's SERIAL (auto-increment) handles ID assignment atomically
- MVCC ensures transaction isolation

### Compare with SQLite

**SQLite (Old System):**
```
Thread 1: BEGIN TRANSACTION → LOCKS ENTIRE DATABASE
Thread 2: BEGIN TRANSACTION → WAITS (blocked)
Thread 3: BEGIN TRANSACTION → WAITS (blocked)
Thread 4: BEGIN TRANSACTION → WAITS (blocked)

Result: Sequential execution, no parallelism
```

**PostgreSQL (Current System):**
```
Thread 1: BEGIN TRANSACTION → Row-level lock
Thread 2: BEGIN TRANSACTION → Row-level lock  } Parallel
Thread 3: BEGIN TRANSACTION → Row-level lock  } True concurrency
Thread 4: BEGIN TRANSACTION → Row-level lock
```

## Thread Safety Considerations

### Safe Operations (Thread-Safe)

1. **PostgreSQL Connections:**
   - Each thread gets its own connection via `get_connection()`
   - psycopg3 uses connection pooling internally
   - No shared connection state between threads

2. **Redis Caching:**
   - Redis client is thread-safe (singleton pattern)
   - Atomic operations (GET, SET, DELETE)
   - No race conditions on cache lookups

3. **Review Insertions:**
   - PostgreSQL SERIAL handles auto-increment atomically
   - RETURNING id clause ensures correct ID retrieval
   - No collision risk

### Operations Requiring Synchronization

**None in current implementation!** Each thread:
- Creates its own DB connection
- Inserts into different rows (no conflicts)
- Uses atomic Redis operations
- Executes independent notification inserts

## Threading Configuration

### Optimal Worker Count

**Formula:** `max_workers = CPU_cores * 2` (for I/O-bound tasks)

**For Review System:**
- **Default: 4 workers**
- I/O-bound (waiting for DB/Redis)
- Not CPU-intensive

**Adjustable via parameter:**
```python
# Use 8 workers for faster processing
review_service.bulk_review_from_file(
    "reviews.csv", 
    "username", 
    use_threading=True, 
    max_workers=8  # ← Configurable
)
```

### When to Disable Threading

**Set `use_threading=False` if:**
- Debugging issues (easier to trace)
- Very small datasets (< 10 reviews) - overhead not worth it
- Single-core system
- Database connection limits reached

**Sequential mode:**
```python
review_service.bulk_review_from_file(
    "reviews.csv", 
    "username", 
    use_threading=False  # ← Sequential processing
)
```

## Lock-Free Design

**Why no explicit locks needed:**

1. **Database-level isolation:**
   - PostgreSQL MVCC handles concurrency
   - Row-level locking automatic

2. **No shared mutable state:**
   - Each thread operates on different data
   - No global variables modified

3. **Atomic operations:**
   - Redis GET/SET are atomic
   - PostgreSQL SERIAL is atomic
   - Python ThreadPoolExecutor handles synchronization

## Notification Service Concurrency

**When multiple threads trigger notifications:**

```python
Thread 1: add_review() → notify_new_review()
           ├─> Find subscribed users (SELECT)
           └─> Insert notifications (INSERT)

Thread 2: add_review() → notify_new_review()
           ├─> Find subscribed users (SELECT)
           └─> Insert notifications (INSERT)
```

**Safe because:**
- SELECT queries don't lock
- INSERT operations target different rows
- PostgreSQL handles concurrent inserts

## Performance Monitoring

### Check Thread Performance

**Time bulk review operations:**
```python
import time

start = time.time()
reviews = review_service.bulk_review_from_file(
    "reviews.csv", 
    "username", 
    use_threading=True, 
    max_workers=4
)
elapsed = time.time() - start

print(f"Processed {len(reviews)} reviews in {elapsed:.2f}s")
print(f"Average: {elapsed/len(reviews)*1000:.2f}ms per review")
```

### Compare Threading vs Sequential

**Test both modes:**
```python
# Sequential
start = time.time()
sequential_reviews = review_service.bulk_review_from_file(
    "reviews.csv", 
    "username", 
    use_threading=False
)
sequential_time = time.time() - start

# Threaded
start = time.time()
threaded_reviews = review_service.bulk_review_from_file(
    "reviews.csv", 
    "username", 
    use_threading=True, 
    max_workers=4
)
threaded_time = time.time() - start

speedup = sequential_time / threaded_time
print(f"Speedup: {speedup:.2f}x faster with threading")
```

## Summary

| Aspect | Implementation | Benefit |
|--------|---------------|---------|
| **Thread Pool** | ThreadPoolExecutor (max_workers=4) | 3-4x speedup |
| **Database** | PostgreSQL MVCC | True parallel writes |
| **Connections** | One per thread | No shared state |
| **Cache** | Redis (thread-safe client) | No race conditions |
| **Locking** | None required | Lock-free design |
| **Use Case** | Bulk review processing | Fast CSV imports |

**Key Takeaway:** Threading + PostgreSQL MVCC = True concurrent processing without manual synchronization complexity.
