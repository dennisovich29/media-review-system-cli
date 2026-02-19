import csv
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
        self, media_name: str, user_name: str, rating: float, comment: str
    ) -> Review:
        if not (1 <= rating <= 5):
            raise ValueError("Rating must be between 1 and 5.")

        conn = get_connection()
        conn.execute(
            "INSERT INTO reviews (media_name, user_name, rating, comment) VALUES (?, ?, ?, ?)",
            (media_name, user_name, rating, comment),
        )
        conn.commit()
        review_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = conn.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        conn.close()
        
        review = self._row_to_review(row)
        
        # Trigger observers (Observer Pattern)
        if self._notification_service:
            self._notification_service.notify_new_review(media_name, user_name, rating)
        
        if self._cache_service:
            # Optionally refresh cache immediately on new review
            self._cache_service.ensure_cache_fresh("all")
        
        return review

    def bulk_review_from_file(self, file_path: str, user_name: str) -> list[Review]:
        """Load reviews from a CSV file.  Format: media_name, rating, comment"""
        added: list[Review] = []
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
                review = self.add_review(media_name, user_name, rating, comment)
                added.append(review)
        return added

    def get_reviews_for_media(self, media_name: str) -> list[Review]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM reviews WHERE media_name = ? COLLATE NOCASE ORDER BY created_at DESC",
            (media_name,),
        ).fetchall()
        conn.close()
        return [self._row_to_review(r) for r in rows]

    def get_top_rated(self, n: int = 10) -> list[tuple[str, float]]:
        """
        SQL: average rating per media, ordered descending, limited to n.
        """
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT media_name,
                   ROUND(AVG(rating), 2) AS avg_rating
            FROM   reviews
            GROUP  BY media_name COLLATE NOCASE
            ORDER  BY avg_rating DESC
            LIMIT  ?
            """,
            (n,),
        ).fetchall()
        conn.close()
        return [(r["media_name"], r["avg_rating"]) for r in rows]

    # ── helpers ──────────────────────────────────────────────────

    @staticmethod
    def _row_to_review(row) -> Review:
        review = Review(
            row["media_name"], row["user_name"], row["rating"], row["comment"]
        )
        review.id = row["id"]
        if row["created_at"]:
            review.created_at = datetime.fromisoformat(row["created_at"])
        return review
