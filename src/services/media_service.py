from services.database import get_connection
from models.media import Media, MediaFactory


class MediaService:
    """Manages media items via PostgreSQL – uses MediaFactory for reconstruction."""

    _TABLE_BY_TYPE = {
        "movie": "movies",
        "song": "songs",
        "webshow": "webshows",
    }

    # ── public API ───────────────────────────────────────────────

    def add_media(
        self,
        media_type: str,
        name: str,
        genre: str,
        release_year: int | None = None,
        **kwargs,
    ) -> Media:
        """
        Create a media item through the factory and persist it.
        Atomic kwargs: creator, studio, release_year, seasons.
        """
        # Validate through factory first (raises on bad type)
        media = MediaFactory.create(media_type, name, genre, release_year, **kwargs)

        table = self._TABLE_BY_TYPE.get(media.media_type.lower())
        if not table:
            raise ValueError(f"Unknown media type: {media.media_type}")

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                f"""INSERT INTO {table}
                   (name, genre, creator, studio, release_year, seasons)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    media.name,
                    media.genre,
                    media.creator,
                    media.studio,
                    media.release_year,
                    media.seasons,
                ),
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            if "unique" in str(e).lower():
                raise ValueError(f"{media.media_type.title()} '{name}' already exists.")
            raise
        finally:
            conn.close()

        return self.get_media_by_name(name)  # type: ignore

    def get_media_by_name(self, name: str) -> Media | None:
        conn = get_connection()
        cur = conn.cursor()
        row = cur.execute(
            "SELECT * FROM media_all WHERE name = %s ORDER BY media_type LIMIT 1",
            (name,),
        ).fetchone()
        conn.close()
        if not row:
            return None
        return self._row_to_media(row)

    def list_media(self, media_type: str | None = None) -> list[Media]:
        conn = get_connection()
        cur = conn.cursor()
        if media_type:
            rows = cur.execute(
                "SELECT * FROM media_all WHERE media_type = %s ORDER BY id",
                (media_type,),
            ).fetchall()
        else:
            rows = cur.execute("SELECT * FROM media_all ORDER BY media_type, id").fetchall()
        conn.close()
        return [self._row_to_media(r) for r in rows]

    def search_by_title(self, title: str, use_fulltext: bool = True) -> list[Media]:
        """
        Search media by title.
        
        Args:
            title: Search term
            use_fulltext: Use PostgreSQL full-text search (faster) or ILIKE (slower but simpler)
        """
        conn = get_connection()
        cur = conn.cursor()
        
        if use_fulltext:
            # Full-text search: 100x faster for large datasets
            # Supports fuzzy matching, relevance ranking
            rows = cur.execute("""
                SELECT *, ts_rank(to_tsvector('english', name), plainto_tsquery('english', %s)) as rank
                FROM media_all 
                WHERE to_tsvector('english', name) @@ plainto_tsquery('english', %s)
                ORDER BY rank DESC, name
            """, (title, title)).fetchall()
        else:
            # Fallback: ILIKE with leading wildcard (slow for large tables)
            rows = cur.execute(
                "SELECT * FROM media_all WHERE name ILIKE %s ORDER BY name",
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
