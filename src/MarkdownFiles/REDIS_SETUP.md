# Redis Hybrid Cache Setup

## Architecture

```
┌─────────────────────────────────────────────────┐
│         Request: get_user_id("Alice")           │
└─────────────────────────────────────────────────┘
                      │
                      ▼
         ┌────────────────────────┐
         │  L1: Python LRU Cache  │  ← 1μs lookup (100 items)
         │  @lru_cache(maxsize=100)│
         └────────────────────────┘
                      │ Cache Miss
                      ▼
         ┌────────────────────────┐
         │   L2: Redis Cache      │  ← 1ms lookup (persistent)
         │   TTL: 1 hour          │
         └────────────────────────┘
                      │ Cache Miss
                      ▼
         ┌────────────────────────┐
         │   L3: PostgreSQL DB    │  ← 10ms query (source of truth)
         └────────────────────────┘
                      │
                      ▼
              Store in L2 & L1
```

## Installation

### 1. Install Redis

**Windows (WSL recommended):**
```powershell
# Option 1: WSL
wsl --install
wsl
sudo apt update
sudo apt install redis-server
redis-server --daemonize yes

# Option 2: Docker
docker run -d -p 6379:6379 redis:alpine

# Option 3: Memurai (Windows native)
# Download from: https://www.memurai.com/
```

**macOS:**
```bash
brew install redis
brew services start redis
```

**Linux:**
```bash
sudo apt install redis-server
sudo systemctl start redis
```

### 2. Install Python Dependencies

```powershell
uv sync
```

### 3. Set Environment Variables (Optional)

```powershell
# Redis URL (default: redis://localhost:6379/0)
$env:REDIS_URL = "redis://localhost:6379/0"

# PostgreSQL URL
$env:DATABASE_URL = "postgresql://reviewuser:yourpassword@localhost:5432/reviewdb"
```

## Configuration

### Redis Connection

Edit `src/services/database.py`:

```python
# Default configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# With password
REDIS_URL = "redis://:mypassword@localhost:6379/0"

# Redis Cloud
REDIS_URL = "redis://default:password@redis-12345.cloud.redislabs.com:12345"
```

### Redis Eviction Policy

In `redis.conf`:

```conf
maxmemory 256mb
maxmemory-policy allkeys-lru
maxmemory-samples 5
```

Or via command line:
```bash
redis-cli CONFIG SET maxmemory 256mb
redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

## Performance Metrics

| Cache Layer | Latency | Hit Rate | Capacity |
|-------------|---------|----------|----------|
| L1 (Python LRU) | ~1μs | 80% | 100 items |
| L2 (Redis) | ~1ms | 95% | Limited by memory |
| L3 (PostgreSQL) | ~10ms | 100% | Unlimited |

### Expected Speedup

| Operation | No Cache | Hybrid Cache | Speedup |
|-----------|----------|--------------|---------|
| User lookup | 10ms | 0.001ms (L1 hit) | **10,000x** |
| Media genre lookup | 10ms | 1ms (L2 hit) | **10x** |
| Bulk reviews (100) | 1000ms | 10ms | **100x** |

## Monitoring

### Redis CLI

```bash
# Check Redis is running
redis-cli ping  # Should return PONG

# Monitor cache hits
redis-cli INFO stats | grep keyspace_hits

# View cached keys
redis-cli KEYS "user_id:*"
redis-cli KEYS "media_genre:*"

# Check specific key
redis-cli GET "user_id:alice"

# Clear all cache
redis-cli FLUSHDB
```

### Python Code

```python
from services.database import get_redis

r = get_redis()
if r:
    info = r.info("stats")
    print(f"Cache hits: {info['keyspace_hits']}")
    print(f"Cache misses: {info['keyspace_misses']}")
    print(f"Hit rate: {info['keyspace_hits'] / (info['keyspace_hits'] + info['keyspace_misses']) * 100:.1f}%")
```

## Graceful Degradation

System automatically falls back if Redis unavailable:

1. **Redis down** → Uses L1 (Python LRU) + PostgreSQL
2. **Both caches miss** → Queries PostgreSQL
3. **PostgreSQL error** → Raises exception (intentional)

No code changes needed - transparent to application logic.

## Cache Invalidation

Cache cleared automatically when data changes:

```python
# In user_service.py
def create_user(self, name: str, ...):
    # ... create user ...
    clear_lookup_cache()  # Clears both L1 and L2
```

## Testing

```python
# Test Redis connection
from services.database import get_redis
r = get_redis()
print("Redis available:", r is not None)

# Test hybrid cache
from services.database import get_user_id_by_name
import time

# First call (database query)
start = time.perf_counter()
user_id = get_user_id_by_name("Alice")
print(f"First call (DB): {(time.perf_counter() - start) * 1000:.2f}ms")

# Second call (L1 cache hit)
start = time.perf_counter()
user_id = get_user_id_by_name("Alice")
print(f"Second call (L1): {(time.perf_counter() - start) * 1000:.2f}ms")
```

Expected output:
```
Redis available: True
First call (DB): 10.23ms
Second call (L1): 0.001ms  ← 10,000x faster!
```

## Production Recommendations

1. **Use Redis Cloud or AWS ElastiCache** for high availability
2. **Set maxmemory-policy to allkeys-lru** (default in code)
3. **Monitor cache hit rates** (target >90%)
4. **Adjust L1 cache size** based on working set
5. **Use Redis Sentinel** for automatic failover

## Troubleshooting

**Redis connection failed:**
- Check Redis is running: `redis-cli ping`
- Verify REDIS_URL: `echo $env:REDIS_URL`
- Check firewall rules

**Low cache hit rate:**
- Increase L1 maxsize: `@lru_cache(maxsize=500)`
- Increase Redis TTL: `r.setex(key, 7200, value)`  # 2 hours
- Check if `clear_lookup_cache()` called too often

**Memory issues:**
- Reduce L1 maxsize
- Set Redis maxmemory limit
- Use allkeys-lru eviction policy
