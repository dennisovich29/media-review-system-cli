from database.database_op import get_connection
from models.media import Media, MediaFactory


class MediaService:
    """Manages media items via SQLite – uses MediaFactory for reconstruction."""

    _TABLE_BY_TYPE = {
        "movie": "movies",
        "song": "songs",
        "webshow": "webshows",
    }

    #  public API 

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
                   VALUES (?, ?, ?, ?, ?, ?)""",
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
        row = cur.execute("""
            SELECT id, name, genre, 'movie' AS media_type, creator, studio, release_year, seasons
            FROM movies WHERE name = ? COLLATE NOCASE
            UNION ALL
            SELECT id, name, genre, 'song' AS media_type, creator, studio, release_year, seasons
            FROM songs WHERE name = ? COLLATE NOCASE
            UNION ALL
            SELECT id, name, genre, 'webshow' AS media_type, creator, studio, release_year, seasons
            FROM webshows WHERE name = ? COLLATE NOCASE
            LIMIT 1
        """, (name, name, name)).fetchone()
        conn.close()
        if not row:
            return None
        return self._row_to_media(row)

    def list_media(self, media_type: str | None = None) -> list[Media]:
        conn = get_connection()
        cur = conn.cursor()
        if media_type:
            table = self._TABLE_BY_TYPE.get(media_type.lower())
            if not table:
                conn.close()
                raise ValueError(f"Unknown media type: {media_type}")
            rows = cur.execute(
                f"SELECT id, name, genre, '{media_type}' AS media_type, creator, studio, release_year, seasons"
                f" FROM {table} ORDER BY id"
            ).fetchall()
        else:
            rows = cur.execute("""
                SELECT id, name, genre, 'movie' AS media_type, creator, studio, release_year, seasons
                FROM movies
                UNION ALL
                SELECT id, name, genre, 'song' AS media_type, creator, studio, release_year, seasons
                FROM songs
                UNION ALL
                SELECT id, name, genre, 'webshow' AS media_type, creator, studio, release_year, seasons
                FROM webshows
                ORDER BY media_type, id
            """).fetchall()
        conn.close()
        return [self._row_to_media(r) for r in rows]

    def search_by_title(self, title: str, use_fulltext: bool = True) -> list[Media]:
        """
        Search media by title using case-insensitive LIKE matching.

        Args:
            title: Search term
            use_fulltext: Ignored (kept for API compatibility; SQLite uses LIKE)
        """
        conn = get_connection()
        cur = conn.cursor()
        pattern = f"%{title}%"
        rows = cur.execute("""
            SELECT id, name, genre, 'movie' AS media_type, creator, studio, release_year, seasons
            FROM movies WHERE LOWER(name) LIKE LOWER(?)
            UNION ALL
            SELECT id, name, genre, 'song' AS media_type, creator, studio, release_year, seasons
            FROM songs WHERE LOWER(name) LIKE LOWER(?)
            UNION ALL
            SELECT id, name, genre, 'webshow' AS media_type, creator, studio, release_year, seasons
            FROM webshows WHERE LOWER(name) LIKE LOWER(?)
            ORDER BY name
        """, (pattern, pattern, pattern)).fetchall()
        conn.close()
        return [self._row_to_media(r) for r in rows]

    #  helpers 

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
