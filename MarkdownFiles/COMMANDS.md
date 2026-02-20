# Commands Reference

## Docker Management

### Start Services
```powershell
# Start Redis
docker start redis

# Start PostgreSQL
docker start postgres

# Check running containers
docker ps
```

### Stop Services
```powershell
# Stop Redis
docker stop redis

# Stop PostgreSQL
docker stop postgres
```

## Environment Setup

### Set Environment Variables
```powershell
# Redis URL
$env:REDIS_URL = "redis://localhost:6379/0"

# PostgreSQL URL
$env:DATABASE_URL = "postgresql://reviewuser:yourpassword@localhost:5433/reviewdb"
```

### Initialize Database
```powershell
uv run python -c "from src.services.database import init_db; init_db()"
```

## Application Commands

All commands use the unified CLI interface through `main.py`:

```powershell
# Show all available commands
uv run python src/main.py --help
```

### User Management

```powershell
# Create new user with subscriptions
uv run python src/main.py --create-user

# List all users
uv run python src/main.py --list-users

# View user activity report (reviews, votes, statistics)
uv run python src/main.py --user-activity
```

### Review Operations

```powershell
# Add single review
uv run python src/main.py --add-review

# View reviews for a media item
uv run python src/main.py --view-reviews

# Get credibility-adjusted rating for media
uv run python src/main.py --media-rating
```

### Search & Discovery

```powershell
# Search media by title or genre
uv run python src/main.py --search

# Get personalized recommendations
uv run python src/main.py --recommend

# View top rated media
uv run python src/main.py --top-rated
```

### Notifications

```powershell
# Check user notifications
uv run python src/main.py --notifications
```

### Development/Testing

```powershell
# Generate fake data (50 users, 300 media, 1000 reviews)
uv run python src/scripts/generate_fake_data.py

# Bulk review from CSV (with multithreading)
uv run python src/scripts/bulk_review.py
```

## Database Queries

### Connect to PostgreSQL
```powershell
docker exec -it postgres psql -U reviewuser -d reviewdb
```

### Inside PostgreSQL (psql)
```sql
-- List all tables
\dt

-- Describe table structure
\d users
\d reviews
\d movies

-- View data
SELECT * FROM users LIMIT 10;
SELECT * FROM reviews LIMIT 10;
SELECT * FROM media_all LIMIT 10;

-- Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM reviews;

-- Recent reviews
SELECT * FROM reviews ORDER BY created_at DESC LIMIT 10;

-- Exit
\q
```

### Quick Queries from PowerShell
```powershell
# List tables
docker exec postgres psql -U reviewuser -d reviewdb -c "\dt"

# Count users
docker exec postgres psql -U reviewuser -d reviewdb -c "SELECT COUNT(*) FROM users;"

# Recent reviews
docker exec postgres psql -U reviewuser -d reviewdb -c "SELECT * FROM reviews ORDER BY created_at DESC LIMIT 5;"

# Find user
docker exec postgres psql -U reviewuser -d reviewdb -c "SELECT * FROM users WHERE name='Dennis';"
```

## Redis Management

### Connect to Redis CLI
```powershell
docker exec -it redis redis-cli
```

### Inside Redis CLI
```bash
# Test connection
PING

# View all keys
KEYS *

# Get cached value
GET user_id:dennis

# Monitor real-time operations
MONITOR

# View cache statistics
INFO stats

# Clear all cache
FLUSHALL

# Exit
EXIT
```

### Quick Redis Commands from PowerShell
```powershell
# Test connection
docker exec redis redis-cli PING

# View all keys
docker exec redis redis-cli KEYS "*"

# Get specific value
docker exec redis redis-cli GET "user_id:dennis"

# Clear cache
docker exec redis redis-cli FLUSHALL
```

## Development Commands

### Install Dependencies
```powershell
uv sync
```

### Run Main Application
```powershell
uv run python src/main.py
```

### Check Python Environment
```powershell
uv run python --version
```
