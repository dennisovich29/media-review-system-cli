import csv
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from services.database import get_connection
from models.review import Review


class ReviewService:
    """Manages reviews via SQLite with SQL-based analytics."""

    def __init__(self, notification_service=None, cache_service=None):
        """
        Initialize with optional observers.
        
        Args:
            notification_service: Observer to notify when reviews are added
            cache_service: Service to invalidate caches on review updates
        """
        self._notification_service = notification_service
        self._cache_service = cache_service

    # ── public API ───────────────────────────────────────────────

    def add_review(
        self, media_name: str, user_name: str, rating: float, comment: str, verify_user: bool = False
    ) -> Review:
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO reviews (media_name, user_name, rating, comment) VALUES (%s, %s, %s, %s) RETURNING id",
            (media_name, user_name, rating, comment),
        )
        review_id = cur.fetchone()["id"]
        conn.commit()
        row = cur.execute("SELECT * FROM reviews WHERE id = %s", (review_id,)).fetchone()
        conn.close()
        
        review = self._row_to_review(row)
        
        # Trigger observers (Observer Pattern)
        if self._notification_service:
            self._notification_service.notify_new_review(media_name, user_name, rating)
        
        return review

    def bulk_review_from_file(self, file_path: str, user_name: str, max_workers: int = 4) -> list[Review]:
        """Load reviews from a CSV file.  Format: media_name, rating, comment
        
        Args:
            file_path: Path to CSV file
            user_name: User adding reviews
            use_threading: If True, process reviews concurrently using thread pool
            max_workers: Max number of threads (default: 4)
        
        Returns:
            List of added Review objects
        """
        # Parse CSV into list of tuples
        rows_to_process = []
        with open(file_path, "r", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) < 3:
                    continue
                media_name = row[0].strip()
                try:
                    rating = float(row[1].strip())
                except ValueError:
                    continue
                comment = row[2].strip()
                rows_to_process.append((media_name, rating, comment))
        
        if not rows_to_process:
            return []
        
        return self._bulk_review_threaded(user_name, rows_to_process, max_workers)
    
    def _bulk_review_threaded(self, user_name: str, rows: list, max_workers: int = 4) -> list[Review]:
        """Process reviews concurrently using ThreadPoolExecutor."""
        added: list[Review] = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_row = {
                executor.submit(self.add_review, media_name, user_name, rating, comment): (media_name, rating, comment)
                for media_name, rating, comment in rows
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_row):
                try:
                    review = future.result()
                    added.append(review)
                except Exception as e:
                    row = future_to_row[future]
                    print(f"  ✘ Error processing {row[0]}: {e}")
        
        return added

    def get_review_by_id(self, review_id: int) -> Review | None:
        conn = get_connection()
        cur = conn.cursor()
        row = cur.execute("SELECT * FROM reviews WHERE id = %s", (review_id,)).fetchone()
        conn.close()
        if not row:
            return None
        return self._row_to_review(row)
    
    def get_reviews_for_media(self, media_name: str) -> list[Review]:
        conn = get_connection()
        cur = conn.cursor()
        rows = cur.execute(
            "SELECT * FROM reviews WHERE media_name = %s ORDER BY created_at DESC",
            (media_name,),
        ).fetchall()
        conn.close()
        return [self._row_to_review(r) for r in rows]

    def get_top_rated(self, n: int = 10, media_type: str | None = None) -> list[tuple[str, float]]:
        """
        SQL: average rating per media, ordered descending, limited to n.
        Optionally filter by media type.
        """
        conn = get_connection()
        cur = conn.cursor()
        if media_type:
            rows = cur.execute(
                """
                SELECT r.media_name,
                       ROUND(AVG(r.rating)::numeric, 2) AS avg_rating
                FROM   reviews r
                JOIN   media_all m ON r.media_name = m.name
                WHERE  m.media_type = %s
                GROUP  BY r.media_name
                ORDER  BY avg_rating DESC
                LIMIT  %s
                """,
                (media_type, n),
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT media_name,
                       ROUND(AVG(rating)::numeric, 2) AS avg_rating
                FROM   reviews
                GROUP  BY media_name
                ORDER  BY avg_rating DESC
                LIMIT  %s
                """,
                (n,),
            ).fetchall()
        conn.close()
        return [(r["media_name"], r["avg_rating"]) for r in rows]

    def get_credibility_adjusted_rating(self, media_name: str) -> dict:
        """
        Get rating analysis with credibility weighting.
        
        Returns:
            Dictionary with simple_avg, weighted_avg, and statistics
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Get all statistics in one query
        cur.execute("""
            SELECT 
                COUNT(*) as total_reviews,
                ROUND(AVG(rating)::numeric, 2) as simple_avg,
                SUM(upvotes) as total_upvotes,
                SUM(downvotes) as total_downvotes,
                SUM(CASE WHEN (upvotes - downvotes) > 0 THEN 1 ELSE 0 END) as positive_reviews,
                SUM(CASE WHEN (upvotes - downvotes) < 0 THEN 1 ELSE 0 END) as negative_reviews,
                SUM(CASE WHEN (upvotes - downvotes) = 0 THEN 1 ELSE 0 END) as neutral_reviews,
                SUM(rating * GREATEST(1, 1 + (upvotes - downvotes))) / 
                    NULLIF(SUM(GREATEST(1, 1 + (upvotes - downvotes))), 0) as weighted_avg
            FROM reviews
            WHERE LOWER(media_name) = LOWER(%s)
        """, (media_name,))
        
        row = cur.fetchone()
        conn.close()
        
        if not row or row['total_reviews'] == 0:
            return {
                "media_name": media_name,
                "simple_avg": 0.0,
                "weighted_avg": 0.0,
                "total_reviews": 0,
                "total_upvotes": 0,
                "total_downvotes": 0,
                "positive_reviews": 0,
                "negative_reviews": 0,
                "neutral_reviews": 0
            }
        
        return {
            "media_name": media_name,
            "simple_avg": float(row['simple_avg']) if row['simple_avg'] else 0.0,
            "weighted_avg": round(float(row['weighted_avg']), 2) if row['weighted_avg'] else 0.0,
            "total_reviews": row['total_reviews'],
            "total_upvotes": row['total_upvotes'] or 0,
            "total_downvotes": row['total_downvotes'] or 0,
            "positive_reviews": row['positive_reviews'] or 0,
            "negative_reviews": row['negative_reviews'] or 0,
            "neutral_reviews": row['neutral_reviews'] or 0
        }

    # ── helpers ──────────────────────────────────────────────────

    @staticmethod
    def _row_to_review(row) -> Review:
        review = Review(
            row["media_name"], row["user_name"], row["rating"], row["comment"]
        )
        review.id = row["id"]
        review.upvotes = row.get("upvotes", 0)
        review.downvotes = row.get("downvotes", 0)
        if row["created_at"]:
            # PostgreSQL returns datetime objects, SQLite returns strings
            if isinstance(row["created_at"], str):
                review.created_at = datetime.fromisoformat(row["created_at"])
            else:
                review.created_at = row["created_at"]
        return review
