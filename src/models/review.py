from datetime import datetime


class Review:
    """Represents a user review for a media item."""

    _next_id = 1

    def __init__(self, media_name: str, user_name: str, rating: float, comment: str):
        self.id = Review._next_id
        Review._next_id += 1
        self.media_name = media_name
        self.user_name = user_name
        self.rating = rating
        self.comment = comment
        self.created_at = datetime.now()
        self.upvotes = 0
        self.downvotes = 0

    @property
    def net_score(self) -> int:
        """Calculate net score (upvotes - downvotes)."""
        return self.upvotes - self.downvotes

    def __repr__(self):
        return (
            f"Review(id={self.id}, media='{self.media_name}', "
            f"user='{self.user_name}', rating={self.rating}, "
            f"comment='{self.comment}')"
        )
