from services.database import get_connection, clear_lookup_cache
from models.user import User


class UserService:
    """Manages user creation, lookup via SQLite."""

    # ── public API ───────────────────────────────────────────────

    def create_user(self, name: str, subscriptions: list[str] | None = None) -> User:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (name) VALUES (%s) RETURNING id", (name,))
            user_id = cur.fetchone()["id"]

            if subscriptions:
                for genre in subscriptions:
                    cur.execute(
                        "INSERT INTO user_subscriptions (user_id, genre) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                        (user_id, genre.strip().lower())
                    )

            conn.commit()
            # Clear cache when new user created
            clear_lookup_cache()
        except Exception as e:
            conn.rollback()
            if "unique" in str(e).lower():
                raise ValueError(f"User '{name}' already exists.")
            raise
        finally:
            conn.close()

        return self.get_user_by_name(name)  # type: ignore

    def get_user_by_name(self, name: str) -> User | None:
        conn = get_connection()
        cur = conn.cursor()
        row = cur.execute(
            "SELECT id, name FROM users WHERE name = %s", (name,)
        ).fetchone()
        if not row:
            conn.close()
            return None
        user = self._row_to_user(conn, row)
        conn.close()
        return user

    def get_user_by_id(self, user_id: int) -> User | None:
        conn = get_connection()
        cur = conn.cursor()
        row = cur.execute("SELECT id, name FROM users WHERE id = %s", (user_id,)).fetchone()
        if not row:
            conn.close()
            return None
        user = self._row_to_user(conn, row)
        conn.close()
        return user

    def list_users(self) -> list[User]:
        conn = get_connection()
        cur = conn.cursor()
        rows = cur.execute("SELECT id, name FROM users ORDER BY id").fetchall()
        users = [self._row_to_user(conn, r) for r in rows]
        conn.close()
        return users

    def subscribe_user(self, name: str, genre: str) -> User:
        user = self.get_user_by_name(name)
        if not user:
            raise ValueError(f"User '{name}' not found.")
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO user_subscriptions (user_id, genre) VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (user.id, genre.strip().lower()),
        )
        conn.commit()
        conn.close()
        return self.get_user_by_name(name)  # type: ignore

    # ── helpers ──────────────────────────────────────────────────

    @staticmethod
    def _row_to_user(conn, row) -> User:
        cur = conn.cursor()
        subs = cur.execute(
            "SELECT genre FROM user_subscriptions WHERE user_id = %s", (row["id"],)
        ).fetchall()
        user = User(row["name"], [s["genre"] for s in subs])
        user.id = row["id"]
        return user
