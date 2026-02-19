"""
NotificationService: Observer Pattern implementation for review notifications.

When a review is added, this service notifies subscribed users who follow
the media's genre.
"""

from typing import Optional
from services.database import get_connection


class NotificationService:
    """
    Observer that sends notifications to users subscribed to a media's genre.
    Implements the Observer Pattern for decoupled notification delivery.
    """

    def notify_new_review(self, media_name: str, reviewer_name: str, rating: float) -> int:
        """
        Notify all users subscribed to the media's genre about a new review.
        
        Args:
            media_name: Name of the reviewed media
            reviewer_name: User who wrote the review
            rating: Rating given (1-5)
            
        Returns:
            Number of notifications created
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Get media genre
        media_row = cur.execute(
            "SELECT genre FROM media WHERE name = ? COLLATE NOCASE",
            (media_name,)
        ).fetchone()
        
        if not media_row:
            conn.close()
            return 0
        
        genre = media_row["genre"]
        
        # Find users subscribed to this genre (exclude the reviewer)
        subscribers = cur.execute("""
            SELECT DISTINCT u.id, u.name
            FROM users u
            JOIN user_subscriptions us ON u.id = us.user_id
            WHERE LOWER(us.genre) = LOWER(?)
              AND LOWER(u.name) != LOWER(?)
        """, (genre, reviewer_name)).fetchall()
        
        # Create notifications
        count = 0
        message = f"{reviewer_name} rated '{media_name}' {rating}★"
        
        for sub in subscribers:
            cur.execute("""
                INSERT INTO notifications (user_id, message, media_name, is_read)
                VALUES (?, ?, ?, 0)
            """, (sub["id"], message, media_name))
            count += 1
        
        conn.commit()
        conn.close()
        return count

    def get_user_notifications(self, user_name: str, unread_only: bool = False) -> list[dict]:
        """
        Get notifications for a specific user.
        
        Args:
            user_name: User to get notifications for
            unread_only: If True, only return unread notifications
            
        Returns:
            List of notification dicts with id, message, media_name, is_read, created_at
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Get user_id
        user_row = cur.execute(
            "SELECT id FROM users WHERE name = ? COLLATE NOCASE",
            (user_name,)
        ).fetchone()
        
        if not user_row:
            conn.close()
            raise ValueError(f"User '{user_name}' not found.")
        
        query = """
            SELECT id, message, media_name, is_read, created_at
            FROM notifications
            WHERE user_id = ?
        """
        
        if unread_only:
            query += " AND is_read = 0"
        
        query += " ORDER BY created_at DESC"
        
        rows = cur.execute(query, (user_row["id"],)).fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

    def mark_as_read(self, user_name: str, notification_id: Optional[int] = None) -> int:
        """
        Mark notification(s) as read.
        
        Args:
            user_name: User whose notifications to mark
            notification_id: Specific notification to mark, or None to mark all
            
        Returns:
            Number of notifications marked as read
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Get user_id
        user_row = cur.execute(
            "SELECT id FROM users WHERE name = ? COLLATE NOCASE",
            (user_name,)
        ).fetchone()
        
        if not user_row:
            conn.close()
            raise ValueError(f"User '{user_name}' not found.")
        
        if notification_id:
            cur.execute("""
                UPDATE notifications
                SET is_read = 1
                WHERE id = ? AND user_id = ?
            """, (notification_id, user_row["id"]))
        else:
            cur.execute("""
                UPDATE notifications
                SET is_read = 1
                WHERE user_id = ? AND is_read = 0
            """, (user_row["id"],))
        
        count = cur.rowcount
        conn.commit()
        conn.close()
        return count
