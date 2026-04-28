"""Create the player_character junction table (PostgreSQL version)."""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

db = psycopg2.connect(os.environ["DATABASE_URL"])
cursor = db.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_character (
        id SERIAL PRIMARY KEY,
        player_id INT NOT NULL,
        character_id INT NOT NULL,
        UNIQUE (player_id, character_id),
        FOREIGN KEY (player_id) REFERENCES player(player_id) ON DELETE CASCADE,
        FOREIGN KEY (character_id) REFERENCES game_character(character_id) ON DELETE CASCADE
    )
""")
db.commit()
print("Table player_character created successfully!")
cursor.execute("SELECT tablename FROM pg_tables WHERE tablename = 'player_character'")
print("Verify:", cursor.fetchone())
db.close()
