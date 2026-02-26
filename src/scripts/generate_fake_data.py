"""Generate fake data using Models and Services."""
import sys
import os
from faker import Faker
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.database_op import get_connection
from registry.service_registry import ServiceRegistry
from models.media import Movie, Song, WebShow
from models.review import Review

fake = Faker()

# Realistic data - extend lists for 100+ items
MOVIE_NAMES = [
    "Inception", "The Dark Knight", "Interstellar", "Parasite", "The Godfather",
    "Avengers Endgame", "Spirited Away", "The Shawshank Redemption", "Pulp Fiction",
    "Your Name", "Avatar", "Titanic", "The Matrix", "Gladiator", "Jurassic Park",
    "The Avengers", "Guardians of the Galaxy", "Iron Man", "Captain America", "Thor",
    "Black Panther", "Wonder Woman", "Aquaman", "Dune", "Oppenheimer", "Barbie",
    "Killers of the Flower Moon", "Napoleon", "The Brutalist", "Oppenheimer",
    "Top Gun Maverick", "The Last Jedi", "Guardians Vol 3", "Eternals", "Black Widow",
    "Doctor Strange", "Ant-Man", "Shang Chi", "Captain Marvel", "Spider-Man",
    "X-Men", "Wolverine", "Blade", "Ghost Rider", "Fantastic Four",
    "The Hunger Games", "Divergent", "Maze Runner", "Ready Player One", "Alita",
    "John Wick", "Mission Impossible", "James Bond", "Die Hard", "Speed",
    "Terminator", "Robocop", "Total Recall", "Running Man", "Demolition Man",
    "Aliens", "Predator", "The Sixth Sense", "The Others", "Insidious",
    "The Ring", "Sinister", "Conjuring", "Hereditary", "Midsommar",
    "Get Out", "Us", "Nope", "Candyman", "A Quiet Place",
    "Everything Everywhere All at Once", "Multiverse of Madness", "Ant-Man Quantumania",
    "Guardians Holiday Special", "Thor Love and Thunder", "Black Panther Wakanda",
    "The Flash", "Aquaman Lost Kingdom", "Shazam Fury of Gods", "Blue Beetle",
    "The Suicide Squad", "Peacemaker", "The Batman", "The Penguin", "Joker",
    "Venom Let There Be Carnage", "Morbius", "Madame Web", "Kraven", "Silver Sable",
    "Daredevil", "Luke Cage", "Jessica Jones", "Iron Fist", "The Defenders",
    "Punisher", "Elektra", "Foggy Nelson", "Karen Page", "Stick",
    "Walrus Operator", "Silk Spectre", "Doctor Manhattan", "The Comedian", "Night Owl"
]

SONG_NAMES = [
    "Bohemian Rhapsody", "Blinding Lights", "Stairway to Heaven", "Shape of You",
    "Lose Yourself", "Hotel California", "Rolling in the Deep", "Yesterday",
    "Imagine", "Like a Rolling Stone", "Born to Be Wild", "Sweet Home Chicago",
    "Smells Like Teen Spirit", "Billie Jean", "Thriller", "Paint It Black",
    "Let It Be", "Hey Jude", "Hallelujah", "Perfect", "Someone Like You",
    "Uptown Funk", "Wake Me Up", "Lean On", "One Dance", "God's Plan",
    "Hotline Bling", "Fake Love", "Dynamite", "Butter", "Permission to Dance",
    "Anti-Hero", "As It Was", "Running Up That Hill", "Heat Waves", "Levitating",
    "Drivers License", "Good 4 U", "Happier Than Ever", "Stay", "Bad Habit",
    "About You", "Starboy", "The Weeknd", "Earned It", "Reminder",
    "Die For You", "Save Your Tears", "Blinding Lights Extended", "Heartless", "In Your Eyes",
    "After Hours", "Escape Plan", "Faith", "Hardest To Love", "Dangerous",
    "What You Know", "Earned It Remix", "Kiss Land", "House of Balloons", "Thursday",
    "Album Title", "Album Cover", "New Playlist", "Greatest Hits", "Classics",
    "Timeless Tracks", "Forever Classics", "All Time Greats", "Chart Toppers", "Radio Hits"
]

WEBSHOW_NAMES = [
    "Stranger Things", "Breaking Bad", "Money Heist", "The Boys", "Squid Game",
    "Wednesday", "The Mandalorian", "Panchayat", "The Crown", "Dexter",
    "Game of Thrones", "The Office", "Friends", "The Sopranos", "The Wire",
    "Ozark", "Dark", "La Casa de Papel", "Castlevania", "Witcher",
    "House of Dragon", "The Rings of Power", "The Last of Us", "The Last Kingdom", "Vikings",
    "Peaky Blinders", "Mindhunter", "Godless", "Godless Season 2", "Godless Season 3",
    "Godless Season 4", "The Diplomat", "Grimdark", "The Chosen", "Yellowstone",
    "1883", "1923", "Succession", "The White Lotus", "Industry",
    "Severance", "Slow Horses", "The Bureau", "Spiral", "Engrenages",
    "Lupin", "Orphan Black", "Fleabag", "Chewing Gum", "People Just Do Nothing",
    "This Is England", "This Country", "Dagenham", "Grift Kings", "The Responder",
    "Vigil", "The Traitors", "Love is Blind", "The Circle", "Too Hot to Handle",
    "Never Have I Ever", "Ginny & Georgia", "Wednesday Addams", "Jenna Ortega", "Addams Family",
    "Outer Banks", "Teens Beach Movie", "Summer I Turned Pretty", "The Summer I Turned Pretty",
    "Sweet Magnolias", "Virgin River", "Manifest", "The OA", "Godless"
]

MOVIE_DIRECTORS = ["Christopher Nolan", "Steven Spielberg", "Quentin Tarantino", "Martin Scorsese", 
                   "Francis Ford Coppola", "James Cameron", "Peter Jackson", "Denis Villeneuve"]

SONG_ARTISTS = ["The Weeknd", "Taylor Swift", "Ed Sheeran", "Eminem", "Drake", 
                "Queen", "The Beatles", "Led Zeppelin", "Pink Floyd", "AC/DC"]

STUDIOS = ["Warner Bros", "Universal", "Netflix", "Amazon Prime", "Disney+", 
          "HBO Max", "Hulu", "Sony Pictures", "20th Century Fox", "Paramount"]

# Genres for media
GENRES = ["action", "scifi", "drama", "comedy", "thriller", "animation", "romance", "horror", "rock", "pop", "hiphop", "melody"]

COMMENTS = [
    "Amazing! Loved every minute of it.",
    "Brilliant cinematography and great storyline.",
    "One of the best I've seen in years.",
    "Not bad, but could have been better.",
    "Decent film, worth watching.",
    "Masterpiece! Highly recommended.",
    "Good entertainment, kept me engaged.",
    "Absolutely brilliant performance.",
    "A must-watch for everyone.",
    "Exceptional work by the creators.",
    "Mind-bending and thought-provoking.",
    "Pure entertainment at its finest.",
    "A timeless classic.",
    "Spectacular visuals and great music.",
    "Couldn't take my eyes off it."
]


def clear_all_data():
    """Clear all tables, disabling FK checks temporarily for SQLite."""
    conn = get_connection()
    cur = conn.cursor()

    # Disable FK constraints temporarily so we can delete in any order
    cur.execute("PRAGMA foreign_keys=OFF")
    cur.execute("DELETE FROM review_votes")
    cur.execute("DELETE FROM notifications")
    cur.execute("DELETE FROM reviews")
    cur.execute("DELETE FROM user_subscriptions")
    cur.execute("DELETE FROM users")
    cur.execute("DELETE FROM movies")
    cur.execute("DELETE FROM songs")
    cur.execute("DELETE FROM webshows")
    cur.execute("PRAGMA foreign_keys=ON")

    conn.commit()
    conn.close()
    print("✔ Cleared all existing data\n")


def generate_users_from_model(count: int = 15) -> list:
    """Generate User model instances and persist via UserService."""
    user_service = ServiceRegistry.get_user_service()
    users = []

    print("👥 Generating Users using User Model...")
    for i in range(count):
        # Create User model instance
        name = f"User_{fake.user_name()}_{i}"
        subscriptions = random.sample(GENRES, k=random.randint(1, 4))

        # Use UserService to persist
        try:
            user = user_service.create_user(name, subscriptions)
            users.append(user)
            print(f"  ✔ {user.name} (ID={user.id}) - Subscriptions: {', '.join(user.subscriptions)}")
        except ValueError as e:
            print(f"  ✘ Error: {e}")

    return users


def generate_media_from_model(movies_count: int = 100, songs_count: int = 100, webshows_count: int = 100) -> list:
    """Generate Media model instances (Movie, Song, WebShow) and persist via MediaService."""
    media_service = ServiceRegistry.get_media_service()
    media_list = []

    # Movies using Movie model
    print("\n📽️ Generating 100 Movies using Movie Model...")
    for i in range(movies_count):
        # Use from predefined list or generate variations
        if i < len(MOVIE_NAMES):
            name = MOVIE_NAMES[i]
        else:
            name = f"{fake.catch_phrase()} {i}"

        genre = random.choice(["action", "scifi", "drama", "comedy", "thriller", "animation"])
        creator = random.choice(MOVIE_DIRECTORS)
        studio = random.choice(STUDIOS)
        release_year = random.randint(1980, 2025)

        # Create Movie model instance
        movie = Movie(
            name=name,
            genre=genre,
            creator=creator,
            studio=studio,
            release_year=release_year
        )

        # Persist via MediaService
        try:
            saved_media = media_service.add_media(
                "movie", movie.name, movie.genre,
                creator=movie.creator, studio=movie.studio, release_year=movie.release_year
            )
            media_list.append(saved_media)
            if (i + 1) % 20 == 0:
                print(f"  ✔ {i + 1} movies created...")
        except ValueError:
            pass

    # Songs using Song model
    print("\n🎵 Generating 100 Songs using Song Model...")
    for i in range(songs_count):
        # Use from predefined list or generate variations
        if i < len(SONG_NAMES):
            name = SONG_NAMES[i]
        else:
            name = f"{fake.word()} {fake.word()} {i}"

        genre = random.choice(["rock", "pop", "hiphop", "melody"])
        creator = random.choice(SONG_ARTISTS)
        studio = random.choice(STUDIOS)
        release_year = random.randint(1990, 2025)

        # Create Song model instance
        song = Song(
            name=name,
            genre=genre,
            creator=creator,
            studio=studio,
            release_year=release_year
        )

        # Persist via MediaService
        try:
            saved_media = media_service.add_media(
                "song", song.name, song.genre,
                creator=song.creator, studio=song.studio, release_year=song.release_year
            )
            media_list.append(saved_media)
            if (i + 1) % 20 == 0:
                print(f"  ✔ {i + 1} songs created...")
        except ValueError:
            pass

    # WebShows using WebShow model
    print("\n📺 Generating 100 WebShows using WebShow Model...")
    for i in range(webshows_count):
        # Use from predefined list or generate variations
        if i < len(WEBSHOW_NAMES):
            name = WEBSHOW_NAMES[i]
        else:
            name = f"{fake.catch_phrase()} Season {random.randint(1, 5)}"

        genre = random.choice(["scifi", "drama", "comedy", "thriller", "action"])
        creator = fake.name()
        studio = random.choice(STUDIOS)
        release_year = random.randint(2015, 2025)
        seasons = random.randint(1, 5)

        # Create WebShow model instance
        webshow = WebShow(
            name=name,
            genre=genre,
            creator=creator,
            studio=studio,
            release_year=release_year,
            seasons=seasons
        )

        # Persist via MediaService
        try:
            saved_media = media_service.add_media(
                "webshow", webshow.name, webshow.genre,
                creator=webshow.creator, studio=webshow.studio, 
                release_year=webshow.release_year, seasons=webshow.seasons
            )
            media_list.append(saved_media)
            if (i + 1) % 20 == 0:
                print(f"  ✔ {i + 1} webshows created...")
        except ValueError:
            pass

    return media_list


def generate_reviews_from_model(users_list: list, media_list: list, reviews_per_user: int = 4) -> int:
    """Generate Review model instances and persist via ReviewService."""
    review_service = ServiceRegistry.get_review_service()
    review_count = 0

    print(f"\n⭐ Generating Reviews using Review Model ({reviews_per_user} per user)...")

    for user in users_list:
        # Each user reviews random media
        media_to_review = random.sample(media_list, k=min(reviews_per_user, len(media_list)))

        for media in media_to_review:
            rating = round(random.uniform(3.0, 5.0), 1)
            comment = random.choice(COMMENTS)

            # Create Review model instance
            review = Review(
                media_name=media.name,
                user_name=user.name,
                rating=rating,
                comment=comment
            )

            # Persist via ReviewService
            try:
                saved_review = review_service.add_review(
                    review.media_name,
                    review.user_name,
                    review.rating,
                    review.comment
                )
                review_count += 1
                print(f"  ✔ {review.user_name} rated {review.media_name} {review.rating}★")
            except ValueError as e:
                print(f"  ✘ Error: {e}")

    return review_count


def main():
    print("="*80)
    print("🚀 Generating Fake Data Using Models and Services")
    print("="*80)
    print()

    # Ensure all tables exist before clearing/inserting
    from database.database_op import init_db
    init_db()

    # Clear existing data
    clear_all_data()

    # Generate Users using User model
    users = generate_users_from_model(count=50)
    print(f"\n✔ Generated {len(users)} users\n")

    # Generate Media using Media models (Movie, Song, WebShow)
    media = generate_media_from_model(movies_count=100, songs_count=100, webshows_count=100)
    print(f"\n✔ Generated {len(media)} media items\n")

    # Generate Reviews using Review model
    review_count = generate_reviews_from_model(users, media, reviews_per_user=20)
    print(f"\n✔ Generated {review_count} reviews\n")

    print("="*80)
    print("✅ Data generation complete!")
    print("="*80)


if __name__ == "__main__":
    main()
