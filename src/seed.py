"""Seed the SQLite DB with sample movies, songs, and web shows.

Atomic columns: name, genre, media_type, creator, studio, release_year, seasons
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from services.database import get_connection

conn = get_connection()

#  (name, genre, media_type, creator, studio, release_year, seasons)

movies = [
    ("Inception",                "scifi",     "movie", "Christopher Nolan",    "Warner Bros",       2010, 0),
    ("The Dark Knight",          "action",    "movie", "Christopher Nolan",    "Warner Bros",       2008, 0),
    ("Interstellar",             "scifi",     "movie", "Christopher Nolan",    "Paramount",         2014, 0),
    ("Parasite",                 "thriller",  "movie", "Bong Joon-ho",         "CJ Entertainment",  2019, 0),
    ("The Godfather",            "drama",     "movie", "Francis Ford Coppola", "Paramount",         1972, 0),
    ("Avengers Endgame",         "action",    "movie", "Russo Brothers",       "Marvel Studios",    2019, 0),
    ("Spirited Away",            "animation", "movie", "Hayao Miyazaki",       "Studio Ghibli",     2001, 0),
    ("The Shawshank Redemption", "drama",     "movie", "Frank Darabont",       "Castle Rock",       1994, 0),
    ("Pulp Fiction",             "thriller",  "movie", "Quentin Tarantino",    "Miramax",           1994, 0),
    ("Your Name",                "animation", "movie", "Makoto Shinkai",       "CoMix Wave Films",  2016, 0),
]

songs = [
    ("Bohemian Rhapsody",            "rock",   "song", "Queen",        "A Night at the Opera", 1975, 0),
    ("Blinding Lights",              "pop",    "song", "The Weeknd",   "After Hours",          2020, 0),
    ("Stairway to Heaven",           "rock",   "song", "Led Zeppelin", "Led Zeppelin IV",      1971, 0),
    ("Shape of You",                 "pop",    "song", "Ed Sheeran",   "Divide",               2017, 0),
    ("Lose Yourself",                "hiphop", "song", "Eminem",       "8 Mile Soundtrack",    2002, 0),
    ("Hotel California",             "rock",   "song", "Eagles",       "Hotel California",     1977, 0),
    ("Rolling in the Deep",          "pop",    "song", "Adele",        "21",                   2010, 0),
    ("Nuvvostanante Nenoddantana",   "melody", "song", "DSP",          "Varsham",              2004, 0),
]

webshows = [
    ("Stranger Things",  "scifi",    "webshow", "Duffer Brothers",  "Netflix",     2016, 4),
    ("Breaking Bad",     "drama",    "webshow", "Vince Gilligan",   "AMC",         2008, 5),
    ("Money Heist",      "thriller", "webshow", "Alex Pina",        "Netflix",     2017, 5),
    ("The Boys",         "action",   "webshow", "Eric Kripke",      "Prime Video", 2019, 4),
    ("Squid Game",       "thriller", "webshow", "Hwang Dong-hyuk",  "Netflix",     2021, 2),
    ("Wednesday",        "comedy",   "webshow", "Tim Burton",       "Netflix",     2022, 1),
    ("The Mandalorian",  "scifi",    "webshow", "Jon Favreau",      "Disney+",     2019, 3),
    ("Panchayat",        "comedy",   "webshow", "TVF",              "Prime Video", 2020, 3),
]

all_items = movies + songs + webshows

conn.executemany(
    """INSERT OR IGNORE INTO media
       (name, genre, media_type, creator, studio, release_year, seasons)
       VALUES (?, ?, ?, ?, ?, ?, ?)""",
    all_items,
)
conn.commit()

counts = conn.execute(
    "SELECT media_type, COUNT(*) AS cnt FROM media GROUP BY media_type"
).fetchall()
for r in counts:
    print(f"  {r['media_type']:<10} → {r['cnt']} items")
print(f"✔ Seeded {sum(r['cnt'] for r in counts)} total media items.")
conn.close()
