"""
Tests for domain models (User, Media, Review).
"""

import pytest
from models.user import User
from models.media import Movie, Song, WebShow, MediaFactory
from models.review import Review


class TestUser:
    """Test User model."""
    
    def test_user_creation(self):
        """Test creating a user with subscriptions."""
        user = User(name="alice", subscriptions=["action", "comedy"])
        assert user.name == "alice"
        assert "action" in user.subscriptions
        assert "comedy" in user.subscriptions
    
    def test_user_subscribe(self):
        """Test subscribing to a genre."""
        user = User(name="bob", subscriptions=["drama"])
        user.subscribe("scifi")
        assert "scifi" in user.subscriptions
        assert len(user.subscriptions) == 2
    
    def test_user_unsubscribe(self):
        """Test unsubscribing from a genre."""
        user = User(name="charlie", subscriptions=["action", "comedy", "drama"])
        user.unsubscribe("comedy")
        assert "comedy" not in user.subscriptions
        assert len(user.subscriptions) == 2
    
    def test_user_repr(self):
        """Test user string representation."""
        user = User(name="dave", subscriptions=["horror"])
        assert "dave" in repr(user)


class TestMedia:
    """Test Media models (Movie, Song, WebShow)."""
    
    def test_movie_creation(self):
        """Test creating a movie."""
        movie = Movie(
            name="Inception",
            genre="scifi",
            creator="Nolan",
            studio="Warner Bros",
            release_year=2010
        )
        assert movie.name == "Inception"
        assert movie.genre == "scifi"
        assert movie.media_type == "movie"
        assert movie._creator_label == "Director"
        assert movie._studio_label == "Studio"
    
    def test_song_creation(self):
        """Test creating a song."""
        song = Song(
            name="Bohemian Rhapsody",
            genre="rock",
            creator="Queen",
            studio="A Night at the Opera",
            release_year=1975
        )
        assert song.name == "Bohemian Rhapsody"
        assert song.media_type == "song"
        assert song._creator_label == "Artist"
        assert song._studio_label == "Album"
    
    def test_webshow_creation(self):
        """Test creating a web show."""
        show = WebShow(
            name="Breaking Bad",
            genre="crime",
            creator="Vince Gilligan",
            studio="AMC",
            release_year=2008,
            seasons=5
        )
        assert show.name == "Breaking Bad"
        assert show.media_type == "webshow"
        assert show.seasons == 5
        assert show._creator_label == "Creator"
        assert show._studio_label == "Platform"
    
    def test_movie_detail_str(self):
        """Test movie detail string formatting."""
        movie = Movie(
            name="Inception",
            genre="scifi",
            creator="Nolan",
            studio="Warner Bros",
            release_year=2010
        )
        detail = movie.detail_str()
        assert "Nolan" in detail
        assert "Warner Bros" in detail
        assert "2010" in str(detail)
    
    def test_song_detail_str(self):
        """Test song detail string formatting."""
        song = Song(
            name="Bohemian Rhapsody",
            genre="rock",
            creator="Queen",
            studio="A Night at the Opera",
            release_year=1975
        )
        detail = song.detail_str()
        assert "Queen" in detail
        assert "A Night at the Opera" in detail
        assert "1975" in str(detail)
    
    def test_webshow_detail_str(self):
        """Test webshow detail string formatting."""
        show = WebShow(
            name="Breaking Bad",
            genre="drama",
            creator="Vince Gilligan",
            studio="AMC",
            release_year=2008,
            seasons=5
        )
        detail = show.detail_str()
        assert "Vince Gilligan" in detail
        assert "AMC" in detail
        assert "2008" in str(detail)
        assert "5" in str(detail)
    
    def test_media_repr(self):
        """Test media string representation."""
        movie = Movie(
            name="Inception",
            genre="scifi",
            creator="Nolan",
            studio="Warner Bros",
            release_year=2010
        )
        assert "Inception" in repr(movie)
        assert "Movie" in repr(movie)


class TestMediaFactory:
    """Test MediaFactory pattern."""
    
    def test_factory_create_movie(self):
        """Test factory creates movie correctly."""
        media = MediaFactory.create(
            media_type="movie",
            name="Inception",
            genre="scifi",
            creator="Nolan",
            studio="Warner Bros",
            release_year=2010
        )
        assert isinstance(media, Movie)
        assert media.name == "Inception"
    
    def test_factory_create_song(self):
        """Test factory creates song correctly."""
        media = MediaFactory.create(
            media_type="song",
            name="Bohemian Rhapsody",
            genre="rock",
            creator="Queen",
            studio="A Night at the Opera",
            release_year=1975
        )
        assert isinstance(media, Song)
        assert media.name == "Bohemian Rhapsody"
    
    def test_factory_create_webshow(self):
        """Test factory creates webshow correctly."""
        media = MediaFactory.create(
            media_type="webshow",
            name="Breaking Bad",
            genre="crime",
            creator="Vince Gilligan",
            studio="AMC",
            release_year=2008,
            seasons=5
        )
        assert isinstance(media, WebShow)
        assert media.seasons == 5
    
    def test_factory_supported_types(self):
        """Test factory returns supported types."""
        types = MediaFactory.supported_types()
        assert "movie" in types
        assert "song" in types
        assert "webshow" in types
    
    def test_factory_invalid_type(self):
        """Test factory raises error for invalid type."""
        with pytest.raises(ValueError):
            MediaFactory.create(
                media_type="invalid",
                name="Test",
                genre="test",
                creator="test",
                studio="test",
                release_year=2020
            )


class TestReview:
    """Test Review model."""
    
    def test_review_creation(self):
        """Test creating a review."""
        review = Review(
            media_name="The Matrix",
            user_name="alice",
            rating=4.5,
            comment="Excellent movie!"
        )
        assert review.media_name == "The Matrix"
        assert review.user_name == "alice"
        assert review.rating == 4.5
        assert review.comment == "Excellent movie!"
        assert review.upvotes == 0
        assert review.downvotes == 0
    
    def test_review_net_score(self):
        """Test calculating net score."""
        review = Review(
            media_name="The Matrix",
            user_name="alice",
            rating=4.5,
            comment="Great!"
        )
        review.upvotes = 10
        review.downvotes = 3
        assert review.net_score == 7
    
    def test_review_net_score_negative(self):
        """Test net score can be negative."""
        review = Review(
            media_name="Bad Movie",
            user_name="bob",
            rating=1.0,
            comment="Terrible"
        )
        review.upvotes = 2
        review.downvotes = 8
        assert review.net_score == -6
    
    def test_review_repr(self):
        """Test review string representation."""
        review = Review(
            media_name="The Matrix",
            user_name="alice",
            rating=4.5,
            comment="Great!"
        )
        review.upvotes = 5
        review.downvotes = 1
        repr_str = repr(review)
        assert "The Matrix" in repr_str
        assert "alice" in repr_str
        assert "4.5" in repr_str
