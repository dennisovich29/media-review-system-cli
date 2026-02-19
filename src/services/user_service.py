from services.database import get_connection
from models.user import User


class UserService:
    """Manages user creation, lookup via SQLite."""

    # ── public API ───────────────────────────────────────────────

    def create_user(self, name: str, subscriptions: list[str] | None = None) -> User:
        conn = get_connection()
        try:
            conn.execute("INSERT INTO users (name) VALUES (?)", (name,))
            user_id = conn.execute(
                "SELECT id FROM users WHERE name = ? COLLATE NOCASE", (name,)
            ).fetchone()["id"]

            if subscriptions:
                conn.executemany(
                    "INSERT OR IGNORE INTO user_subscriptions (user_id, genre) VALUES (?, ?)",
                    [(user_id, g.strip().lower()) for g in subscriptions],
                )

            conn.commit()
        except Exception as e:
            conn.rollback()
            if "UNIQUE constraint" in str(e):
                raise ValueError(f"User '{name}' already exists.")
            raise
        finally:
            conn.close()

        return self.get_user_by_name(name)  # type: ignore

    def get_user_by_name(self, name: str) -> User | None:
        conn = get_connection()
        row = conn.execute(
            "SELECT id, name FROM users WHERE name = ? COLLATE NOCASE", (name,)
        ).fetchone()
        if not row:
            conn.close()
            return None
        user = self._row_to_user(conn, row)
        conn.close()
        return user

    def get_user_by_id(self, user_id: int) -> User | None:
        conn = get_connection()
        row = conn.execute("SELECT id, name FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            conn.close()
            return None
        user = self._row_to_user(conn, row)
        conn.close()
        return user

    def list_users(self) -> list[User]:
        conn = get_connection()
        rows = conn.execute("SELECT id, name FROM users ORDER BY id").fetchall()
        users = [self._row_to_user(conn, r) for r in rows]
        conn.close()
        return users

    def subscribe_user(self, name: str, genre: str) -> User:
        user = self.get_user_by_name(name)
        if not user:
            raise ValueError(f"User '{name}' not found.")
        conn = get_connection()
        conn.execute(
            "INSERT OR IGNORE INTO user_subscriptions (user_id, genre) VALUES (?, ?)",
            (user.id, genre.strip().lower()),
        )
        conn.commit()
        conn.close()
        return self.get_user_by_name(name)  # type: ignore

    # ── helpers ──────────────────────────────────────────────────

    @staticmethod
    def _row_to_user(conn, row) -> User:
        subs = conn.execute(
            "SELECT genre FROM user_subscriptions WHERE user_id = ?", (row["id"],)
        ).fetchall()
        user = User(row["name"], [s["genre"] for s in subs])
        user.id = row["id"]
        return user
