# Review Voting System

## Overview
The voting system allows users to upvote or downvote reviews to help identify fake or spam submissions and promote helpful reviews.

## Features

### Vote Types
- **Upvote (↑)**: Mark a review as helpful or genuine
- **Downvote (↓)**: Flag a review as fake, spam, or unhelpful

### Scoring Formula
**Individual Review Score = Upvotes - Downvotes**

Simple subtraction provides a clear credibility metric:
- Positive score: More users find the review helpful
- Negative score: More users suspect the review is fake/spam
- Zero score: Equal votes or no votes yet

### Media Rating Calculation (Credibility-Weighted Average)

**Formula:**
```
weighted_avg = Σ(rating × credibility_weight) / Σ(credibility_weight)

where credibility_weight = max(1, 1 + net_score)
```

**How it works:**
- Each review's rating is **multiplied by a weight** based on its net_score (public opinion)
- Reviews with **higher net scores** (more upvotes) have **more influence** on the average
- Reviews with **negative net scores** (more downvotes) have **less influence** but still count
- **Minimum weight is 1** - even downvoted reviews contribute, just less

**Examples:**
- Review with net_score = +10 → weight = 11 (strong influence)
- Review with net_score = 0 → weight = 1 (baseline influence)  
- Review with net_score = -3 → weight = 1 (minimum influence)

**Benefits:**
1. Public opinion shapes the final rating
2. Community-trusted reviews matter more
3. Fake reviews are downweighted, not eliminated
4. Transparent and mathematically sound

### Rules & Restrictions

1. **Users cannot vote on their own reviews**
   - Prevents self-promotion or manipulation

2. **One vote per user per review**
   - Users cannot change their vote once submitted
   - Prevents vote spamming

3. **Admins cannot vote**
   - Admin accounts are restricted from voting
   - Maintains neutrality in moderation

4. **All votes are permanent**
   - Once cast, votes cannot be changed or removed
   - Ensures vote integrity

## Database Schema

### Reviews Table
```sql
CREATE TABLE reviews (
    id         SERIAL PRIMARY KEY,
    media_name CITEXT NOT NULL,
    user_name  CITEXT NOT NULL,
    rating     NUMERIC(3,1) NOT NULL,
    comment    TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    upvotes    INTEGER NOT NULL DEFAULT 0,
    downvotes  INTEGER NOT NULL DEFAULT 0
);
```

### Review Votes Table
```sql
CREATE TABLE review_votes (
    id         SERIAL PRIMARY KEY,
    review_id  INTEGER NOT NULL,
    user_name  CITEXT NOT NULL,
    vote_type  TEXT NOT NULL CHECK (vote_type IN ('upvote', 'downvote')),
    voted_at   TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE,
    UNIQUE (review_id, user_name)
);
```

## Usage

### View Reviews with Vote Counts
```bash
uv run python src/main.py --view-reviews
```
Displays all reviews for a media item with vote information:
```
[Review #123] by john_doe
Rating: ⭐⭐⭐⭐⭐ (5/5)
Comment: Amazing movie!
Votes: ↑ 15  ↓ 3  │  Net Score: +12
Posted: 2026-02-19 14:30
```

### View Credibility-Adjusted Rating
```bash
uv run python src/main.py --media-rating
```
Shows credibility-weighted average rating for a media item:
```
============================================================
Rating Analysis for: The Matrix
============================================================

Total Reviews: 25
  ├─ Trusted by community (net_score > 0): 18
  ├─ Suspected fake/spam (net_score < 0): 4
  └─ Neutral (net_score = 0): 3

Total Votes:
  ├─ Upvotes: ↑ 245
  └─ Downvotes: ↓ 67

────────────────────────────────────────────────────────────
Simple Average (unweighted): 4.20/5.0 ⭐
Weighted Average (by credibility): 4.45/5.0 ⭐
────────────────────────────────────────────────────────────

Credibility Impact: +0.25 rating points
└─ Community trust boosted the rating by 0.25 points
============================================================

ℹ️  Formula: weighted_avg = Σ(rating × weight) / Σ(weight)
   where weight = max(1, 1 + net_score)
   Reviews with higher net_score have more influence.
```

### Vote on a Review
```bash
**Note**: Voting functionality is implemented but not yet exposed in the CLI. Currently available through direct script:
cd src/scripts
uv run python vote_review.py
```

**Workflow:**
1. Enter your username
2. Enter the review ID (shown in view_reviews.py or add_review.py)
3. Choose to upvote [u] or downvote [d] the review
4. System displays updated vote counts

**Example:**
```
Enter your username: alice
Enter review ID to vote on: 123

============================================================
Review ID: 123
Media: The Matrix
User: john_doe
Rating: ⭐⭐⭐⭐⭐ (5/5)
Comment: Amazing movie!
Votes: ↑ 15  ↓ 3  (Net: +12)
============================================================

Vote options:
  [u] Upvote (helpful/genuine review)
  [d] Downvote (fake/spam review)
  [c] Cancel

Your choice: u

✔ Review upvoted successfully
Updated votes: ↑ 16  ↓ 3  (Net: +13)
```

## Error Messages

| Error | Meaning |
|-------|---------|
| `Review not found` | Invalid review ID |
| `You cannot vote on your own review` | User tried to vote on their own review |
| `You already upvoted this review` | User already voted |
| `Admins cannot vote on reviews` | Admin account attempted to vote |

## API Methods

### VoteService

#### `upvote_review(review_id: int, user_name: str) -> dict`
Upvote a review.

**Returns:**
```python
{
    "success": True,
    "message": "Review upvoted successfully",
    "upvotes": 16,
    "downvotes": 3,
    "net_score": 13
}
```

#### `downvote_review(review_id: int, user_name: str) -> dict`
Downvote a review.

**Returns:**
```python
{
    "success": True,
    "message": "Review downvoted successfully",
    "upvotes": 15,
    "downvotes": 4,
    "net_score": 11
}
```

#### `get_vote_stats(review_id: int) -> dict | None`
Get voting statistics for a review.

**Returns:**
```python
{
    "upvotes": 15,
    "downvotes": 3,
    "net_score": 12
}
```

#### `get_user_votes(user_name: str) -> list[dict]`
Get all votes cast by a user.

**Returns:**
```python
[
    {
        "review_id": 123,
        "vote_type": "upvote",
        "voted_at": "2026-02-19 14:30:00"
    },
    ...
]
```

### ReviewService

#### `get_review_by_id(review_id: int) -> Review | None`
Retrieve a single review with vote counts.

#### `get_credibility_adjusted_rating(media_name: str) -> dict`
Get rating analysis with credibility weighting.

**Returns:**
```python
{
    "media_name": "The Matrix",
    "simple_avg": 4.20,         # Simple average (unweighted)
    "weighted_avg": 4.45,       # Credibility-weighted average
    "total_reviews": 25,        # Total number of reviews
    "total_upvotes": 245,       # Total upvotes across all reviews
    "total_downvotes": 67,      # Total downvotes across all reviews
    "positive_reviews": 18,     # Reviews with net_score > 0
    "negative_reviews": 4,      # Reviews with net_score < 0
    "neutral_reviews": 3        # Reviews with net_score = 0
}
```

#### `get_top_rated(n: int = 10, media_type: str | None = None) -> list[tuple[str, float]]`
Get top-rated media using credibility-weighted average.

**Formula:** Each media's rating = Σ(rating × weight) / Σ(weight) where weight = max(1, 1 + net_score)

**Note:** This method uses weighted average where reviews with higher net_score (public trust) have more influence on the final rating.

### Review Model

```python
class Review:
    id: int
    media_name: str
    user_name: str
    rating: float
    comment: str
    created_at: datetime
    upvotes: int
    downvotes: int
    
    @property
    def net_score(self) -> int:
        """Calculate net vote score (upvotes - downvotes)."""
        return self.upvotes - self.downvotes
```

## Future Enhancements (Not Implemented)

Possible additions:
- **Auto-hide reviews** below a threshold score (e.g., -5)
- **Review reporting** separate from downvoting
- **Vote weight by user reputation**
- **Trending reviews** based on recent vote activity
- **Suspicious review detection** using vote patterns
- **Admin review dashboard** to investigate flagged reviews

## Impact on System Features

The credibility-weighted average is used throughout the system:

1. **Top Rated Media** ([top_rated.py](../scripts/top_rated.py))
   - Rankings based on weighted average
   - Community-trusted reviews drive the list

2. **Recommendations** ([recommend.py](../scripts/recommend.py))
   - Genre-based recommendations use weighted avg
   - Trending recommendations use weighted avg
   - Ensures users get recommendations based on credible reviews

3. **Media Ratings** ([media_rating.py](../scripts/media_rating.py))
   - Shows both simple and weighted averages
   - Visualizes the impact of public opinion

All media rankings and recommendations now incorporate public opinion through vote weighting!
