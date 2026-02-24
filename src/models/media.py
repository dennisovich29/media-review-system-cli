from __future__ import annotations
from abc import ABC, abstractmethod


# ═══════════════════════════════════════════════════════════════════════
#  Base class  –  atomic columns shared by every media type
#
#   creator      → director (movie) | artist (song) | showrunner (webshow)
#   studio       → production house (movie) | album (song) | platform (webshow)
#   release_year → release / premiere year for all types
#   seasons      → number of seasons (webshow only, 0 for others)
# ═══════════════════════════════════════════════════════════════════════

class Media(ABC):
    """Abstract base for every media type (movie, song, webshow)."""

    # Human-friendly labels per type – overridden in each subclass
    _creator_label: str = "Creator"
    _studio_label: str = "Studio"

    def __init__(
        self,
        name: str,
        genre: str,
        media_type: str,
        creator: str = "",
        studio: str = "",
        release_year: int = 0,
        seasons: int = 0,
    ):
        self.id: int | None = None
        self.name = name
        self.genre = genre.strip().lower()
        self.media_type = media_type.strip().lower()
        self.creator = creator
        self.studio = studio
        self.release_year = release_year
        self.seasons = seasons

    @abstractmethod
    def detail_str(self) -> str:
        """Return a one-line string with type-specific details."""

    def __repr__(self):
        return (
            f"{self.__class__.__name__}(id={self.id}, name='{self.name}', "
            f"genre='{self.genre}', {self.detail_str()})"
        )


# ═══════════════════════════════════════════════════════════════════════
#  Concrete types
# ═══════════════════════════════════════════════════════════════════════

class Movie(Media):
    _creator_label = "Director"
    _studio_label = "Studio"

    def __init__(self, name: str, genre: str, creator: str = "",
                 studio: str = "", release_year: int = 0, **_kw):
        super().__init__(name, genre, "movie", creator, studio, release_year, seasons=0)

    def detail_str(self) -> str:
        parts = []
        if self.creator:
            parts.append(f"director='{self.creator}'")
        if self.studio:
            parts.append(f"studio='{self.studio}'")
        if self.release_year:
            parts.append(f"year={self.release_year}")
        return ", ".join(parts) if parts else ""


class Song(Media):
    _creator_label = "Artist"
    _studio_label = "Album"

    def __init__(self, name: str, genre: str, creator: str = "",
                 studio: str = "", release_year: int = 0, **_kw):
        super().__init__(name, genre, "song", creator, studio, release_year, seasons=0)

    def detail_str(self) -> str:
        parts = []
        if self.creator:
            parts.append(f"artist='{self.creator}'")
        if self.studio:
            parts.append(f"album='{self.studio}'")
        if self.release_year:
            parts.append(f"year={self.release_year}")
        return ", ".join(parts) if parts else ""


class WebShow(Media):
    _creator_label = "Creator"
    _studio_label = "Platform"

    def __init__(self, name: str, genre: str, creator: str = "",
                 studio: str = "", release_year: int = 0,
                 seasons: int = 0, **_kw):
        super().__init__(name, genre, "webshow", creator, studio, release_year, seasons)

    def detail_str(self) -> str:
        parts = []
        if self.creator:
            parts.append(f"creator='{self.creator}'")
        if self.studio:
            parts.append(f"platform='{self.studio}'")
        if self.release_year:
            parts.append(f"year={self.release_year}")
        if self.seasons:
            parts.append(f"seasons={self.seasons}")
        return ", ".join(parts) if parts else ""


# ═══════════════════════════════════════════════════════════════════════
#  Factory
# ═══════════════════════════════════════════════════════════════════════

class MediaFactory:
    """
    Factory Pattern – creates the right Media subclass from a type string.

    All subclasses accept the same atomic kwargs:
        creator, studio, release_year, seasons

    Usage:
        MediaFactory.create("movie",   "Inception",  "scifi",
                            creator="Nolan", studio="Warner Bros", release_year=2010)
        MediaFactory.create("song",    "Blinding Lights", "pop",
                            creator="The Weeknd", studio="After Hours", release_year=2020)
        MediaFactory.create("webshow", "Stranger Things", "scifi",
                            creator="Duffer Brothers", studio="Netflix",
                            release_year=2016, seasons=4)
    """

    _registry: dict[str, type[Media]] = {
        "movie": Movie,
        "song": Song,
        "webshow": WebShow,
    }

    @classmethod
    def supported_types(cls) -> list[str]:
        return list(cls._registry.keys())

    @classmethod
    def create(cls, media_type: str, name: str, genre: str, release_year: int | None = None, **kwargs) -> Media:
        media_type = media_type.strip().lower()
        klass = cls._registry.get(media_type)
        if klass is None:
            supported = ", ".join(cls.supported_types())
            raise ValueError(
                f"Unknown media type '{media_type}'. Supported: {supported}"
            )
        return klass(name, genre, release_year=release_year, **kwargs)
