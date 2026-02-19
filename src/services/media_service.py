from services.database import get_connection
from models.media import Media, MediaFactory


class MediaService:
    """Manages media items via SQLite – uses MediaFactory for reconstruction."""

    # ── public API ───────────────────────────────────────────────

    def add_media(
        self,
        media_type: str,
        name: str,
        genre: str,
        **kwargs,
    ) -> Media:
        """
        Create a media item through the factory and persist it.
        Atomic kwargs: creator, studio, release_year, seasons.
        """
        # Validate through factory first (raises on bad type)
        media = MediaFactory.create(media_type, name, genre, **kwargs)

        conn = get_connection()
        try:
            conn.execute(
                """INSERT INTO media
                   (name, genre, media_type, creator, studio, release_year, seasons)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    media.name,
                    media.genre,
                    media.media_type,
                    media.creator,
                    media.studio,
                    media.release_year,
                    media.seasons,
                ),
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            if "UNIQUE constraint" in str(e):
                raise ValueError(f"Media '{name}' already exists.")
            raise
        finally:
            conn.close()

        return self.get_media_by_name(name)  # type: ignore

    def get_media_by_name(self, name: str) -> Media | None:
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM media WHERE name = ? COLLATE NOCASE", (name,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        return self._row_to_media(row)

    def list_media(self, media_type: str | None = None) -> list[Media]:
        conn = get_connection()
        if media_type:
            rows = conn.execute(
                "SELECT * FROM media WHERE media_type = ? COLLATE NOCASE ORDER BY id",
                (media_type,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM media ORDER BY id").fetchall()
        conn.close()
        return [self._row_to_media(r) for r in rows]

    def search_by_title(self, title: str) -> list[Media]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM media WHERE name LIKE ? ORDER BY name",
            (f"%{title}%",),
        ).fetchall()
        conn.close()
        return [self._row_to_media(r) for r in rows]

    # ── helpers ──────────────────────────────────────────────────

    @staticmethod
    def _row_to_media(row) -> Media:
        """Reconstruct the correct subclass via the factory from atomic columns."""
        media = MediaFactory.create(
            row["media_type"],
            row["name"],
            row["genre"],
            creator=row["creator"],
            studio=row["studio"],
            release_year=row["release_year"],
            seasons=row["seasons"],
        )
        media.id = row["id"]
        return media
