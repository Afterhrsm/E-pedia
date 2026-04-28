"""
Create all tables on Supabase (PostgreSQL) for the Esport application.
Run this script once to set up your database schema.

Usage:  python create_tables_supabase.py
"""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

db = psycopg2.connect(os.environ["DATABASE_URL"])
cursor = db.cursor()

# ──────────────────────────────────────────────
#  1. users
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id      SERIAL PRIMARY KEY,
        username     VARCHAR(100) NOT NULL UNIQUE,
        password     VARCHAR(255) NOT NULL,
        role         VARCHAR(20)  NOT NULL DEFAULT 'user',
        display_name VARCHAR(150),
        bio          TEXT,
        avatar       BYTEA
    )
""")
print("✓ users")

# ──────────────────────────────────────────────
#  2. game
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS game (
        game_id     SERIAL PRIMARY KEY,
        game_name   VARCHAR(150) NOT NULL,
        description TEXT,
        genre       VARCHAR(50),
        game_logo   BYTEA,
        video_url   VARCHAR(500)
    )
""")
print("✓ game")

# ──────────────────────────────────────────────
#  3. team
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS team (
        team_id      SERIAL PRIMARY KEY,
        team_name    VARCHAR(150) NOT NULL,
        short_name   VARCHAR(20),
        logo         BYTEA,
        description  TEXT,
        founded_year INT,
        brand_color  VARCHAR(20) DEFAULT '#ff3c1e',
        instagram    VARCHAR(255),
        youtube      VARCHAR(255),
        achievements TEXT,
        stat1        SMALLINT NOT NULL DEFAULT 0,
        stat2        SMALLINT NOT NULL DEFAULT 0,
        stat3        SMALLINT NOT NULL DEFAULT 0,
        stat4        SMALLINT NOT NULL DEFAULT 0,
        stat5        SMALLINT NOT NULL DEFAULT 0,
        stat6        SMALLINT NOT NULL DEFAULT 0
    )
""")
print("✓ team")

# ──────────────────────────────────────────────
#  4. tournament
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tournament (
        tournament_id    SERIAL PRIMARY KEY,
        name             VARCHAR(200) NOT NULL,
        game_id          INT REFERENCES game(game_id) ON DELETE SET NULL,
        location         VARCHAR(200),
        date             DATE,
        prize_pool       VARCHAR(100),
        background_image BYTEA
    )
""")
print("✓ tournament")

# ──────────────────────────────────────────────
#  5. player
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS player (
        player_id    SERIAL PRIMARY KEY,
        nickname     VARCHAR(100) NOT NULL,
        role         VARCHAR(80),
        team_id      INT REFERENCES team(team_id) ON DELETE SET NULL,
        game_id      INT REFERENCES game(game_id) ON DELETE SET NULL,
        bio          TEXT,
        image        BYTEA,
        cover_image  BYTEA,
        instagram    VARCHAR(255),
        youtube      VARCHAR(255),
        nationality  VARCHAR(10) NOT NULL DEFAULT 'TH',
        achievements TEXT,
        mouse        VARCHAR(150),
        keyboard     VARCHAR(150),
        headset      VARCHAR(150),
        mousepad     VARCHAR(150),
        monitor      VARCHAR(150),
        mouse_img    BYTEA,
        keyboard_img BYTEA,
        headset_img  BYTEA,
        mousepad_img BYTEA,
        monitor_img  BYTEA,
        stat1        SMALLINT NOT NULL DEFAULT 0,
        stat2        SMALLINT NOT NULL DEFAULT 0,
        stat3        SMALLINT NOT NULL DEFAULT 0,
        stat4        SMALLINT NOT NULL DEFAULT 0,
        stat5        SMALLINT NOT NULL DEFAULT 0,
        stat6        SMALLINT NOT NULL DEFAULT 0
    )
""")
print("✓ player")

# ──────────────────────────────────────────────
#  6. match  (reserved word → quoted)
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS "match" (
        match_id      SERIAL PRIMARY KEY,
        tournament_id INT REFERENCES tournament(tournament_id) ON DELETE SET NULL,
        team1_id      INT REFERENCES team(team_id) ON DELETE SET NULL,
        team2_id      INT REFERENCES team(team_id) ON DELETE SET NULL,
        match_date    DATE,
        match_time    TIME,
        team1_score   INT,
        team2_score   INT,
        highlight_gif VARCHAR(255)
    )
""")
print("✓ match")

# ──────────────────────────────────────────────
#  7. vote
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS vote (
        vote_id  SERIAL PRIMARY KEY,
        match_id INT NOT NULL REFERENCES "match"(match_id) ON DELETE CASCADE,
        user_id  INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        team_id  INT NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
        UNIQUE (match_id, user_id)
    )
""")
print("✓ vote")

# ──────────────────────────────────────────────
#  8. favorite
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorite (
        favorite_id SERIAL PRIMARY KEY,
        user_id     INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        item_type   VARCHAR(20) NOT NULL CHECK (item_type IN ('team','player','game')),
        item_id     INT NOT NULL,
        UNIQUE (user_id, item_type, item_id)
    )
""")
print("✓ favorite")

# ──────────────────────────────────────────────
#  9. team_tournament  (junction)
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS team_tournament (
        id            SERIAL PRIMARY KEY,
        team_id       INT NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
        tournament_id INT NOT NULL REFERENCES tournament(tournament_id) ON DELETE CASCADE,
        UNIQUE (team_id, tournament_id)
    )
""")
print("✓ team_tournament")

# ──────────────────────────────────────────────
# 10. tournament_standing
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tournament_standing (
        standing_id   SERIAL PRIMARY KEY,
        tournament_id INT NOT NULL REFERENCES tournament(tournament_id) ON DELETE CASCADE,
        team_id       INT NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
        placement     INT NOT NULL,
        prize         VARCHAR(100),
        UNIQUE (tournament_id, placement)
    )
""")
print("✓ tournament_standing")

# ──────────────────────────────────────────────
# 11. game_character
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS game_character (
        character_id SERIAL PRIMARY KEY,
        game_id      INT REFERENCES game(game_id) ON DELETE CASCADE,
        name         VARCHAR(150) NOT NULL,
        role         VARCHAR(80),
        skill        VARCHAR(150),
        image        BYTEA,
        video        BYTEA,
        video_url    VARCHAR(500)
    )
""")
print("✓ game_character")

# ──────────────────────────────────────────────
# 12. character_skill
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS character_skill (
        skill_id     SERIAL PRIMARY KEY,
        character_id INT NOT NULL REFERENCES game_character(character_id) ON DELETE CASCADE,
        skill_key    VARCHAR(20),
        name         VARCHAR(150) NOT NULL,
        description  TEXT,
        image        BYTEA
    )
""")
print("✓ character_skill")

# ──────────────────────────────────────────────
# 13. player_character  (junction)
# ──────────────────────────────────────────────
cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_character (
        id           SERIAL PRIMARY KEY,
        player_id    INT NOT NULL REFERENCES player(player_id) ON DELETE CASCADE,
        character_id INT NOT NULL REFERENCES game_character(character_id) ON DELETE CASCADE,
        UNIQUE (player_id, character_id)
    )
""")
print("✓ player_character")

# ──────────────────────────────────────────────
#  Commit & verify
# ──────────────────────────────────────────────
db.commit()
print("\n═══════════════════════════════════════")
print("  All 13 tables created successfully!")
print("═══════════════════════════════════════")

# Quick verification
cursor.execute("""
    SELECT tablename FROM pg_tables 
    WHERE schemaname = 'public' 
    ORDER BY tablename
""")
tables = [r[0] for r in cursor.fetchall()]
print(f"\nTables in database: {', '.join(tables)}")

db.close()
