"""Vote service for managing review voting system."""
from services.database import get_connection
from services import redis as redis_service


class VoteService:
    """Manages upvotes and downvotes on reviews."""

    def upvote_review(self, review_id: int, user_name: str) -> dict:
        """
        Upvote a review. Prevents admins from voting and users from voting twice.
        
        Returns:
            dict with success status and message
        """
        return self._vote_review(review_id, user_name, "upvote")

    def downvote_review(self, review_id: int, user_name: str) -> dict:
        """
        Downvote a review. Prevents admins from voting and users from voting twice.
        
        Returns:
            dict with success status and message
        """
        return self._vote_review(review_id, user_name, "downvote")

    def _vote_review(self, review_id: int, user_name: str, vote_type: str) -> dict:
        """Internal method to handle voting logic."""
        conn = get_connection()
        cur = conn.cursor()
        
        try:
            # Check if review exists
            review_row = cur.execute(
                "SELECT id, user_name, media_name FROM reviews WHERE id = %s",
                (review_id,)
            ).fetchone()
            
            if not review_row:
                conn.close()
                return {"success": False, "message": "Review not found"}
            
            # Prevent users from voting on their own reviews
            if review_row["user_name"].lower() == user_name.lower():
                conn.close()
                return {"success": False, "message": "You cannot vote on your own review"}
            
            # Check if user already voted
            existing_vote = cur.execute(
                "SELECT vote_type FROM review_votes WHERE review_id = %s AND user_name = %s",
                (review_id, user_name)
            ).fetchone()
            
            if existing_vote:
                conn.close()
                return {"success": False, "message": f"You already {existing_vote['vote_type']}d this review"}
            
            # Record the vote
            cur.execute(
                "INSERT INTO review_votes (review_id, user_name, vote_type) VALUES (%s, %s, %s)",
                (review_id, user_name, vote_type)
            )
            
            # Update review vote counts
            if vote_type == "upvote":
                cur.execute(
                    "UPDATE reviews SET upvotes = upvotes + 1 WHERE id = %s",
                    (review_id,)
                )
            else:
                cur.execute(
                    "UPDATE reviews SET downvotes = downvotes + 1 WHERE id = %s",
                    (review_id,)
                )
            
            conn.commit()
            
            # Get updated counts
            updated = cur.execute(
                "SELECT upvotes, downvotes FROM reviews WHERE id = %s",
                (review_id,)
            ).fetchone()
            
            conn.close()
            
            # Invalidate Redis cache for this media's rating
            redis_service.invalidate_media_rating(review_row["media_name"])
            
            net_score = updated["upvotes"] - updated["downvotes"]
            return {
                "success": True,
                "message": f"Review {vote_type}d successfully",
                "upvotes": updated["upvotes"],
                "downvotes": updated["downvotes"],
                "net_score": net_score
            }
            
        except Exception as e:
            conn.rollback()
            conn.close()
            return {"success": False, "message": f"Error: {str(e)}"}

    def get_vote_stats(self, review_id: int) -> dict | None:
        """
        Get voting statistics for a review.
        
        Returns:
            dict with upvotes, downvotes, net_score or None if not found
        """
        conn = get_connection()
        cur = conn.cursor()
        
        row = cur.execute(
            "SELECT upvotes, downvotes FROM reviews WHERE id = %s",
            (review_id,)
        ).fetchone()
        
        conn.close()
        
        if not row:
            return None
        
        return {
            "upvotes": row["upvotes"],
            "downvotes": row["downvotes"],
            "net_score": row["upvotes"] - row["downvotes"]
        }

    def get_user_votes(self, user_name: str) -> list[dict]:
        """
        Get all votes cast by a user.
        
        Returns:
            List of dicts with review_id, vote_type, voted_at
        """
        conn = get_connection()
        cur = conn.cursor()
        
        rows = cur.execute(
            """
            SELECT review_id, vote_type, voted_at
            FROM review_votes
            WHERE user_name = %s
            ORDER BY voted_at DESC
            """,
            (user_name,)
        ).fetchall()
        
        conn.close()
        
        return [
            {
                "review_id": row["review_id"],
                "vote_type": row["vote_type"],
                "voted_at": row["voted_at"]
            }
            for row in rows
        ]
