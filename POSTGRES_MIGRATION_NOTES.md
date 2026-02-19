"""
PostgreSQL-compatible patches for review_service.py

Key changes from SQLite:
1. last_insert_rowid() → RETURNING id
2. ? → %s for placeholders
3. COLLATE NOCASE removed (using CITEXT)
"""

# In add_review() method, change:

# OLD (SQLite):
conn.execute(
    "INSERT INTO reviews (media_name, user_name, rating, comment) VALUES (?, ?, ?, ?)",
    (media_name, user_name, rating, comment),
)
conn.commit()
review_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
row = conn.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()

# NEW (PostgreSQL):
cur = conn.cursor()
cur.execute(
    "INSERT INTO reviews (media_name, user_name, rating, comment) VALUES (%s, %s, %s, %s) RETURNING id",
    (media_name, user_name, rating, comment),
)
review_id = cur.fetchone()["id"]
conn.commit()
row = cur.execute("SELECT * FROM reviews WHERE id = %s", (review_id,)).fetchone()


# In get_reviews_for_media() method, change:

# OLD (SQLite):
rows = conn.execute(
    "SELECT * FROM reviews WHERE media_name = ? COLLATE NOCASE ORDER BY created_at DESC",
    (media_name,),
).fetchall()

# NEW (PostgreSQL):
cur = conn.cursor()
rows = cur.execute(
    "SELECT * FROM reviews WHERE media_name = %s ORDER BY created_at DESC",
    (media_name,),
).fetchall()


# In get_top_rated() method, change:

# OLD (SQLite):
rows = conn.execute(
    """
    SELECT r.media_name,
           ROUND(AVG(r.rating), 2) AS avg_rating
    FROM   reviews r
    JOIN   media_all m ON r.media_name = m.name COLLATE NOCASE
    WHERE  LOWER(m.media_type) = LOWER(?)
    GROUP  BY r.media_name COLLATE NOCASE
    ORDER  BY avg_rating DESC
    LIMIT  ?
    """,
    (media_type, n),
).fetchall()

# NEW (PostgreSQL):
cur = conn.cursor()
rows = cur.execute(
    """
    SELECT r.media_name,
           ROUND(AVG(r.rating)::numeric, 2) AS avg_rating
    FROM   reviews r
    JOIN   media_all m ON r.media_name = m.name
    WHERE  m.media_type = %s
    GROUP  BY r.media_name
    ORDER  BY avg_rating DESC
    LIMIT  %s
    """,
    (media_type, n),
).fetchall()
