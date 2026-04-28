CREATE TABLE IF NOT EXISTS game_character (
    character_id INT AUTO_INCREMENT PRIMARY KEY,
    game_id      INT NOT NULL,
    name         VARCHAR(100) NOT NULL,
    role         VARCHAR(50),
    skill        TEXT,
    image        LONGBLOB,
    FOREIGN KEY (game_id) REFERENCES game(game_id) ON DELETE CASCADE
);
