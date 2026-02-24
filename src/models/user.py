class User:
    """Represents a user with a name and genre subscriptions."""

    _next_id = 1

    def __init__(self, name: str, subscriptions: list[str] | None = None):
        self.id = User._next_id
        User._next_id += 1
        self.name = name
        self.subscriptions: list[str] = subscriptions or []

    def subscribe(self, genre: str):
        genre = genre.strip().lower()
        if genre not in self.subscriptions:
            self.subscriptions.append(genre)

    def unsubscribe(self, genre: str):
        genre = genre.strip().lower()
        if genre in self.subscriptions:
            self.subscriptions.remove(genre)

    def __repr__(self):
        return (
            f"User(id={self.id}, name='{self.name}', "
            f"subscriptions={self.subscriptions})"
        )
