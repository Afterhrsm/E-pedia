from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
import base64
import io
import os
import uuid
import random
import json
from datetime import date

import os
app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.secret_key = "secret123"


# ================= DATABASE =================

def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASS", ""),
        database=os.environ.get("DB_NAME", "esport_db")
    )


# ================= IMAGE =================

def compress_image(file_bytes, max_size=(800, 800), quality=75):
    """Resize and compress image to keep it small for DB storage."""
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(file_bytes))
        img = img.convert("RGB")
        img.thumbnail(max_size, Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        return buf.getvalue()
    except Exception:
        return file_bytes  # fallback: use original if PIL fails


def blob_to_base64(data):
    if not data:
        return None
    if isinstance(data, (bytes, bytearray)):
        return base64.b64encode(data).decode("utf-8")
    if isinstance(data, str):
        return data
    return None


# ================= CONTEXT PROCESSOR =================

@app.context_processor
def inject_user_avatar():
    if "user" in session:
        try:
            db = get_db()
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT avatar FROM users WHERE username=%s", (session["user"],))
            user_row = cursor.fetchone()
            db.close()
            user_avatar = blob_to_base64(user_row.get("avatar")) if user_row else None
            return dict(user_avatar=user_avatar)
        except Exception:
            pass
    return dict()


# ================= HELPERS =================

def get_stat_labels(genre, type="player"):
    if type == "player":
        if genre == "FPS":
            return ['Aim', 'Game Sense', 'Teamwork', 'Clutch', 'Mechanics', 'Utility']
        elif genre in ("MOBA", "Action RPG"):
            return ['Farming', 'Teamfight', 'Objectives', 'Laning', 'Vision', 'Mechanics']
        elif genre == "Battle Royale":
            return ['Survival', 'Aim', 'Positioning', 'Rotation', 'Teamwork', 'Looting']
    else:  # team
        if genre == "FPS":
            return ['Offense', 'Defense', 'Teamwork', 'Strategy', 'Consistency', 'Clutch']
        elif genre in ("MOBA", "Action RPG"):
            return ['Drafting', 'Early Game', 'Late Game', 'Teamfight', 'Macro', 'Execution']
        elif genre == "Battle Royale":
            return ['Placement', 'Kills', 'Rotation', 'Adaptability', 'Consistency', 'Aggression']
            
    return ['Stat 1', 'Stat 2', 'Stat 3', 'Stat 4', 'Stat 5', 'Stat 6']

def get_user_id(cursor, username):
    cursor.execute("SELECT user_id FROM users WHERE username=%s", (username,))
    u = cursor.fetchone()
    return u["user_id"] if u else None


def get_user_favorites(cursor, user_id):
    cursor.execute("SELECT item_type, item_id FROM favorite WHERE user_id=%s", (user_id,))
    favs = {"team": set(), "player": set(), "game": set()}
    for f in cursor.fetchall():
        if f["item_type"] in favs:
            favs[f["item_type"]].add(f["item_id"])
    return favs


# ================= LOGIN =================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        db.close()
        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect("/admin" if user["role"] == "admin" else "/")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ================= HOME =================

@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM game")
    games = cursor.fetchall()

    cursor.execute("SELECT * FROM team")
    teams_data = cursor.fetchall()

    cursor.execute("""
        SELECT tournament.*, game.game_name
        FROM tournament
        JOIN game ON tournament.game_id = game.game_id
    """)
    tournaments = cursor.fetchall()

    cursor.execute("""
        SELECT player.*, team.team_name, game.game_name
        FROM player
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN game ON player.game_id = game.game_id
    """)
    players_all = cursor.fetchall()

    for g in games:
        g["logo"] = g.get("game_logo")

    for t in teams_data:
        t["logo"] = blob_to_base64(t.get("logo"))

    for trn in tournaments:
        trn["bg_image"] = blob_to_base64(trn.get("background_image"))

    for p in players_all:
        p["image"] = blob_to_base64(p.get("image"))

    # ── Highlight Matches: ดึง 5 แมตช์ใกล้ที่สุด (วันนี้ + อนาคต) ──
    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, t1.logo AS team1_logo, t1.brand_color AS team1_color,
               t2.team_name AS team2_name, t2.logo AS team2_logo, t2.brand_color AS team2_color,
               trn.name AS tournament_name
        FROM `match` m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament trn ON m.tournament_id = trn.tournament_id
        WHERE m.match_date >= CURDATE()
        ORDER BY m.match_date ASC, m.match_time ASC
        LIMIT 5
    """)
    matches = cursor.fetchall()

    # Fallback: ถ้าไม่มีแมตช์อนาคตเลย ดึง 5 แมตช์ล่าสุด
    if not matches:
        cursor.execute("""
            SELECT m.*,
                   t1.team_name AS team1_name, t1.logo AS team1_logo, t1.brand_color AS team1_color,
                   t2.team_name AS team2_name, t2.logo AS team2_logo, t2.brand_color AS team2_color,
                   trn.name AS tournament_name
            FROM `match` m
            LEFT JOIN team t1 ON m.team1_id = t1.team_id
            LEFT JOIN team t2 ON m.team2_id = t2.team_id
            LEFT JOIN tournament trn ON m.tournament_id = trn.tournament_id
            WHERE m.match_date < CURDATE()
            ORDER BY m.match_date DESC, m.match_time DESC
            LIMIT 5
        """)
        matches = cursor.fetchall()

    for m in matches:
        m["team1_logo"] = blob_to_base64(m.get("team1_logo"))
        m["team2_logo"] = blob_to_base64(m.get("team2_logo"))
        m["highlight_gif"] = m.get("highlight_gif")  # filename in /static/
        t = m.get("match_time")
        if t is not None and hasattr(t, "total_seconds"):
            secs = int(t.total_seconds())
            m["match_time"] = f"{secs // 3600:02d}:{(secs % 3600) // 60:02d}"


    user_id = get_user_id(cursor, session["user"])
    favs = get_user_favorites(cursor, user_id) if user_id else {"team": set(), "player": set(), "game": set()}

    cursor.execute("SELECT avatar FROM users WHERE username=%s", (session["user"],))
    user_row = cursor.fetchone()
    user_avatar = blob_to_base64(user_row.get("avatar")) if user_row else None

    db.close()

    return render_template("index.html",
        games=games,
        teams=teams_data,
        tournaments=tournaments,
        players_all=players_all,
        matches=matches,
        favs=favs,
        user_avatar=user_avatar,
    )


# ================= GAMES LIST =================

@app.route("/games")
def games_list():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch all games
    cursor.execute("SELECT * FROM game")
    games = cursor.fetchall()
    
    for g in games:
        g["logo"] = g.get("game_logo")

    user_id = get_user_id(cursor, session["user"])
    favs = get_user_favorites(cursor, user_id) if user_id else {"team": set(), "player": set(), "game": set()}

    db.close()

    return render_template("games.html", games=games, favs=favs)


# ================= GAME DETAIL =================

@app.route("/game/<int:id>")
def game_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM game WHERE game_id=%s", (id,))
    game = cursor.fetchone()

    if not game:
        db.close()
        return "Game not found"

    game["logo"] = game.get("game_logo")

    cursor.execute("SELECT * FROM tournament WHERE game_id=%s ORDER BY date DESC", (id,))
    game_tournaments = cursor.fetchall()

    cursor.execute("""
        SELECT team.*, tt.tournament_id, tr.name AS tournament_name,
               COUNT(DISTINCT player.player_id) as player_count
        FROM team
        JOIN team_tournament tt ON tt.team_id = team.team_id
        JOIN tournament tr ON tr.tournament_id = tt.tournament_id
        JOIN player ON player.team_id = team.team_id AND player.game_id = %s
        WHERE tr.game_id = %s
        GROUP BY team.team_id, tt.tournament_id
        ORDER BY tr.name, team.team_name
    """, (id, id))
    game_teams = cursor.fetchall()
    for t in game_teams:
        t["logo"] = blob_to_base64(t.get("logo"))

    cursor.execute("""
        SELECT player.*, team.team_name, tt.tournament_id
        FROM player
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN team_tournament tt ON tt.team_id = team.team_id
        WHERE player.game_id = %s
    """, (id,))
    game_players = cursor.fetchall()
    for p in game_players:
        p["image"] = blob_to_base64(p.get("image"))

    cursor.execute("""
        SELECT m.*, t1.team_name AS team1_name, t2.team_name AS team2_name,
               tr.name AS tournament_name
        FROM `match` m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        WHERE tr.game_id = %s
        ORDER BY m.match_date DESC, m.match_time DESC
        LIMIT 10
    """, (id,))
    game_matches = cursor.fetchall()

    # ---- Daily Spotlight: 1 player per role, rotate every day ----
    excluded_roles = {'coach', 'analyst', 'manager', 'caster', 'host', 'observer'}
    cursor.execute("""
        SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
        FROM player p
        LEFT JOIN team t ON p.team_id = t.team_id
        WHERE p.game_id = %s AND p.role IS NOT NULL AND p.role != ''
    """, (id,))
    all_role_players = cursor.fetchall()

    # group by role, exclude non-player roles
    from collections import defaultdict
    role_map = defaultdict(list)
    for pl in all_role_players:
        role_lower = (pl.get('role') or '').strip().lower()
        if role_lower not in excluded_roles:
            role_map[pl['role']].append(pl)

    daily_seed = int(date.today().strftime("%Y%m%d")) + id
    rng = random.Random(daily_seed)

    top_players = []
    for role, players in role_map.items():
        chosen = rng.choice(players)
        chosen["image"] = blob_to_base64(chosen.get("image"))
        top_players.append(chosen)
    # sort by role name for consistent display order
    top_players.sort(key=lambda x: x.get("role") or "")

    total_prize = 0

    user_id = get_user_id(cursor, session["user"])
    is_fav = False
    if user_id:
        cursor.execute("SELECT 1 FROM favorite WHERE user_id=%s AND item_type='game' AND item_id=%s", (user_id, id))
        is_fav = cursor.fetchone() is not None
    db.close()

    return render_template("game_detail.html",
        game=game,
        is_fav=is_fav,
        game_tournaments=game_tournaments,
        game_teams=game_teams,
        game_players=game_players,
        game_matches=game_matches,
        total_prize=total_prize,
        top_players=top_players,
    )


# ================= TEAMS =================

@app.route("/teams")
def teams():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM team")
    teams_data = cursor.fetchall()
    db.close()

    for t in teams_data:
        t["logo"] = blob_to_base64(t.get("logo"))

    # สลับ featured team ทุกวัน โดยใช้วันที่เป็น seed
    if teams_data:
        daily_index = int(date.today().strftime("%Y%m%d")) % len(teams_data)
        featured = teams_data[daily_index]
        others = [t for t in teams_data if t["team_id"] != featured["team_id"]]
        teams_ordered = [featured] + others
    else:
        teams_ordered = teams_data

    return render_template("teams.html", teams=teams_ordered)


# ================= TEAM DETAIL =================

@app.route("/team/<int:id>")
def team_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM team WHERE team_id=%s", (id,))
    team = cursor.fetchone()

    if not team:
        db.close()
        return "Team not found", 404

    cursor.execute("""
        SELECT player.*, game.game_name 
        FROM player 
        LEFT JOIN game ON player.game_id = game.game_id 
        WHERE player.team_id=%s
    """, (id,))
    players = cursor.fetchall()

    cursor.execute("""
        SELECT DISTINCT game.game_id, game.game_name, game.game_logo, game.genre 
        FROM player 
        JOIN game ON player.game_id = game.game_id 
        WHERE player.team_id=%s
    """, (id,))
    team_games = cursor.fetchall()

    # ดึง tournaments ที่ทีมนี้เข้าร่วม (ผ่าน team_tournament)
    cursor.execute("""
        SELECT tr.tournament_id, tr.name, tr.location, tr.date,
               tr.prize_pool, g.game_name, g.game_logo
        FROM team_tournament tt
        JOIN tournament tr ON tr.tournament_id = tt.tournament_id
        LEFT JOIN game g ON tr.game_id = g.game_id
        WHERE tt.team_id = %s
        ORDER BY tr.date DESC
    """, (id,))
    tournaments = cursor.fetchall()

    team["logo"] = blob_to_base64(team.get("logo"))
    for p in players:
        p["image"] = blob_to_base64(p.get("image"))
    for g in team_games:
        g["logo"] = g.get("game_logo")

    user_id = get_user_id(cursor, session["user"])
    is_fav_team = False
    fav_players = set()
    if user_id:
        cursor.execute("SELECT 1 FROM favorite WHERE user_id=%s AND item_type='team' AND item_id=%s", (user_id, id))
        is_fav_team = cursor.fetchone() is not None
        cursor.execute("SELECT item_id FROM favorite WHERE user_id=%s AND item_type='player'", (user_id,))
        fav_players = {r["item_id"] for r in cursor.fetchall()}
    db.close()

    genre = team_games[0].get("genre") if team_games else None
    stat_labels = json.dumps(get_stat_labels(genre, "team"))

    return render_template("team_detail.html",
                           team=team,
                           players=players,
                           games=team_games,
                           tournaments=tournaments,
                           is_fav_team=is_fav_team,
                           fav_players=fav_players,
                           stat_labels=stat_labels)


# ================= PLAYER DETAIL =================

@app.route("/player/<int:id>")
def player_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT player.*, team.team_name, game.game_name, game.genre 
        FROM player 
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN game ON player.game_id = game.game_id
        WHERE player.player_id=%s
    """, (id,))
    player = cursor.fetchone()

    if not player:
        db.close()
        return "Player not found", 404

    player["image"] = blob_to_base64(player.get("image"))
    raw_cover = player.get("cover_image")
    if isinstance(raw_cover, str):
        player["cover"] = raw_cover  # URL เก่า ส่งตรงๆ
    else:
        player["cover"] = blob_to_base64(raw_cover)  # blob ใหม่ แปลง base64
    player["mouse_img"] = blob_to_base64(player.get("mouse_img"))
    player["keyboard_img"] = blob_to_base64(player.get("keyboard_img"))
    player["headset_img"] = blob_to_base64(player.get("headset_img"))
    player["mousepad_img"] = blob_to_base64(player.get("mousepad_img"))
    player["monitor_img"] = blob_to_base64(player.get("monitor_img"))

    user_id = get_user_id(cursor, session["user"])
    is_fav = False
    if user_id:
        cursor.execute("SELECT 1 FROM favorite WHERE user_id=%s AND item_type='player' AND item_id=%s", (user_id, id))
        is_fav = cursor.fetchone() is not None

    # prev / next (เฉพาะทีมเดียวกัน + เกมเดียวกัน)
    team_id = player.get("team_id")
    game_id = player.get("game_id")
    if team_id and game_id:
        cursor.execute("""
            SELECT player_id FROM player
            WHERE team_id = %s AND game_id = %s AND player_id < %s
            ORDER BY player_id DESC LIMIT 1
        """, (team_id, game_id, id))
        prev_row = cursor.fetchone()
        cursor.execute("""
            SELECT player_id FROM player
            WHERE team_id = %s AND game_id = %s AND player_id > %s
            ORDER BY player_id ASC LIMIT 1
        """, (team_id, game_id, id))
        next_row = cursor.fetchone()
    else:
        prev_row = None
        next_row = None
    prev_id = prev_row["player_id"] if prev_row else None
    next_id = next_row["player_id"] if next_row else None

    db.close()

    genre = player.get("genre")
    stat_labels = json.dumps(get_stat_labels(genre, "player"))

    return render_template("player_detail.html", player=player, is_fav=is_fav, stat_labels=stat_labels,
                           prev_id=prev_id, next_id=next_id)


# ================= TOURNAMENTS =================

@app.route("/tournaments")
def tournaments():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT tournament.*, game.game_name 
        FROM tournament 
        LEFT JOIN game ON tournament.game_id = game.game_id
    """)
    tournaments_data = cursor.fetchall()
    db.close()

    return render_template("tournaments.html", tournaments=tournaments_data)


# ================= TOURNAMENT DETAIL =================

@app.route("/tournament/<int:id>")
def tournament_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT tournament.*, game.game_name
        FROM tournament
        LEFT JOIN game ON tournament.game_id = game.game_id
        WHERE tournament.tournament_id=%s
    """, (id,))
    tournament = cursor.fetchone()

    if not tournament:
        db.close()
        return "Tournament not found", 404
        
    tournament["bg_image"] = blob_to_base64(tournament.get("background_image"))

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, t1.logo AS team1_logo,
               t2.team_name AS team2_name, t2.logo AS team2_logo
        FROM `match` m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        WHERE m.tournament_id = %s
        ORDER BY m.match_date, m.match_time
    """, (id,))
    matches = cursor.fetchall()

    user_id = get_user_id(cursor, session["user"])
    user_votes = {}
    vote_counts = {}

    if user_id:
        cursor.execute("SELECT match_id, team_id FROM vote WHERE user_id=%s", (user_id,))
        for v in cursor.fetchall():
            user_votes[v["match_id"]] = v["team_id"]

    cursor.execute("SELECT match_id, team_id, COUNT(*) as cnt FROM vote GROUP BY match_id, team_id")
    for v in cursor.fetchall():
        if v["match_id"] not in vote_counts:
            vote_counts[v["match_id"]] = {}
        vote_counts[v["match_id"]][v["team_id"]] = v["cnt"]

    for m in matches:
        m["team1_logo"] = blob_to_base64(m.get("team1_logo"))
        m["team2_logo"] = blob_to_base64(m.get("team2_logo"))

    # ---- Daily Spotlight ----
    from collections import defaultdict
    excluded_roles = {'analyst', 'manager', 'caster', 'host', 'observer', 'streamer'}
    cursor.execute("""
        SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
        FROM player p
        LEFT JOIN team t ON p.team_id = t.team_id
        JOIN team_tournament tt ON tt.team_id = t.team_id AND tt.tournament_id = %s
        WHERE p.game_id = %s AND p.role IS NOT NULL AND p.role != ''
    """, (id, tournament["game_id"]))
    all_role_players = cursor.fetchall()

    role_map = defaultdict(list)
    for pl in all_role_players:
        if (pl.get('role') or '').strip().lower() not in excluded_roles:
            role_map[pl['role']].append(pl)

    daily_seed = int(date.today().strftime("%Y%m%d")) + id
    rng = random.Random(daily_seed)
    top_players = []
    for role, players in role_map.items():
        chosen = rng.choice(players)
        chosen["image"] = blob_to_base64(chosen.get("image"))
        top_players.append(chosen)
    top_players.sort(key=lambda x: x.get("role") or "")

    db.close()

    return render_template("tournament_detail.html",
        tournament=tournament,
        matches=matches,
        user_votes=user_votes,
        vote_counts=vote_counts,
        user_id=user_id,
        top_players=top_players,
    )


# ================= MATCH DETAIL =================

@app.route("/match/<int:id>")
def match_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, t1.logo AS team1_logo, t1.brand_color AS team1_color,
               t2.team_name AS team2_name, t2.logo AS team2_logo, t2.brand_color AS team2_color,
               tr.name AS tournament_name, tr.game_id, 
               g.game_name
        FROM `match` m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        LEFT JOIN game g ON tr.game_id = g.game_id
        WHERE m.match_id = %s
    """, (id,))
    match = cursor.fetchone()

    if not match:
        db.close()
        return "Match not found", 404

    match["team1_logo"] = blob_to_base64(match.get("team1_logo"))
    match["team2_logo"] = blob_to_base64(match.get("team2_logo"))

    user_id = get_user_id(cursor, session["user"])
    user_votes = {}
    vote_counts = {}

    if user_id:
        cursor.execute("SELECT team_id FROM vote WHERE match_id=%s AND user_id=%s", (id, user_id))
        v = cursor.fetchone()
        if v:
            user_votes[id] = v["team_id"]

    cursor.execute("SELECT team_id, COUNT(*) as cnt FROM vote WHERE match_id=%s GROUP BY team_id", (id,))
    for v in cursor.fetchall():
        if id not in vote_counts:
            vote_counts[id] = {}
        vote_counts[id][v["team_id"]] = v["cnt"]

    db.close()

    return render_template("match_detail.html", match=match, user_votes=user_votes, vote_counts=vote_counts)



# ================= VOTE =================

@app.route("/vote/<int:match_id>/<int:team_id>", methods=["POST"])
def vote(match_id, team_id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    user_id = get_user_id(cursor, session["user"])

    if not user_id:
        db.close()
        return redirect("/")

    cursor.execute("SELECT tournament_id FROM `match` WHERE match_id=%s", (match_id,))
    match = cursor.fetchone()
    tournament_id = match["tournament_id"] if match else 1

    try:
        cursor.execute("""
            INSERT INTO vote (match_id, user_id, team_id)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE team_id=%s
        """, (match_id, user_id, team_id, team_id))
        db.commit()
    except:
        db.rollback()

    db.close()
    return redirect(f"/tournament/{tournament_id}")


# ================= FAVORITES =================

@app.route("/favorite/<item_type>/<int:item_id>", methods=["POST"])
def toggle_favorite(item_type, item_id):
    if "user" not in session:
        return redirect("/login")
    if item_type not in ("team", "player", "game"):
        return redirect("/")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    user_id = get_user_id(cursor, session["user"])

    if user_id:
        cursor.execute(
            "SELECT favorite_id FROM favorite WHERE user_id=%s AND item_type=%s AND item_id=%s",
            (user_id, item_type, item_id)
        )
        existing = cursor.fetchone()
        if existing:
            cursor.execute("DELETE FROM favorite WHERE favorite_id=%s", (existing["favorite_id"],))
        else:
            cursor.execute(
                "INSERT INTO favorite (user_id, item_type, item_id) VALUES (%s, %s, %s)",
                (user_id, item_type, item_id)
            )
        db.commit()
    db.close()

    next_url = request.form.get("next", "/")
    return redirect(next_url)


# ================= PROFILE =================

@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE username=%s", (session["user"],))
    user = cursor.fetchone()
    user_id = user["user_id"] if user else None
    if user:
        user["avatar"] = blob_to_base64(user.get("avatar"))

    fav_teams, fav_players, fav_games = [], [], []

    if user_id:
        cursor.execute("""
            SELECT t.team_id, t.team_name, t.logo
            FROM favorite f JOIN team t ON f.item_id = t.team_id
            WHERE f.user_id=%s AND f.item_type='team'
        """, (user_id,))
        fav_teams = cursor.fetchall()
        for t in fav_teams:
            t["logo"] = blob_to_base64(t.get("logo"))

        cursor.execute("""
            SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
            FROM favorite f
            JOIN player p ON f.item_id = p.player_id
            LEFT JOIN team t ON p.team_id = t.team_id
            WHERE f.user_id=%s AND f.item_type='player'
        """, (user_id,))
        fav_players = cursor.fetchall()
        for p in fav_players:
            p["image"] = blob_to_base64(p.get("image"))

        cursor.execute("""
            SELECT g.game_id, g.game_name, g.game_logo
            FROM favorite f JOIN game g ON f.item_id = g.game_id
            WHERE f.user_id=%s AND f.item_type='game'
        """, (user_id,))
        fav_games = cursor.fetchall()

    db.close()

    return render_template("profile.html",
        user=user,
        fav_teams=fav_teams,
        fav_players=fav_players,
        fav_games=fav_games
    )


@app.route("/profile/upload_avatar", methods=["POST"])
def upload_avatar():
    if "user" not in session:
        return redirect("/login")
    file = request.files.get("avatar")
    if not file or file.filename == "":
        flash("กรุณาเลือกรูปภาพ", "error")
        return redirect("/profile")
    img_data = file.read()
    if len(img_data) > 5 * 1024 * 1024:
        flash("รูปภาพใหญ่เกินไป (สูงสุด 5MB)", "error")
        return redirect("/profile")
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE users SET avatar=%s WHERE username=%s", (img_data, session["user"]))
    db.commit()
    db.close()
    flash("เปลี่ยนรูปโปรไฟล์สำเร็จ ✓", "success")
    return redirect("/profile")


@app.route("/profile/edit", methods=["POST"])
def edit_profile():
    if "user" not in session:
        return redirect("/login")
    display_name = request.form.get("display_name", "").strip()
    bio          = request.form.get("bio", "").strip()
    new_password = request.form.get("new_password", "").strip()

    avatar_data = None
    avatar_file = request.files.get("avatar")
    if avatar_file and avatar_file.filename:
        avatar_data = compress_image(avatar_file.read())

    db = get_db()
    cursor = db.cursor()

    if avatar_data and new_password:
        cursor.execute("UPDATE users SET display_name=%s, bio=%s, password=%s, avatar=%s WHERE username=%s",
                       (display_name or None, bio or None, new_password, avatar_data, session["user"]))
    elif avatar_data:
        cursor.execute("UPDATE users SET display_name=%s, bio=%s, avatar=%s WHERE username=%s",
                       (display_name or None, bio or None, avatar_data, session["user"]))
    elif new_password:
        cursor.execute("UPDATE users SET display_name=%s, bio=%s, password=%s WHERE username=%s",
                       (display_name or None, bio or None, new_password, session["user"]))
    else:
        cursor.execute("UPDATE users SET display_name=%s, bio=%s WHERE username=%s",
                       (display_name or None, bio or None, session["user"]))
    db.commit()
    db.close()
    flash("อัปเดตโปรไฟล์สำเร็จ ✓", "success")
    return redirect("/profile")


@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return "Access Denied"

    tab = request.args.get("tab", "dashboard")
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) as total FROM users")
    users_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM game")
    games_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM team")
    teams_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM player")
    players_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM tournament")
    tournaments_count = cursor.fetchone()["total"]

    cursor.execute("SELECT * FROM users")
    users_list = cursor.fetchall()
    cursor.execute("SELECT * FROM game")
    games_list = cursor.fetchall()
    cursor.execute("SELECT * FROM team")
    teams_list = cursor.fetchall()
    cursor.execute("SELECT team_id, GROUP_CONCAT(tournament_id) as tournament_ids FROM team_tournament GROUP BY team_id")
    tt_map = {r["team_id"]: (r["tournament_ids"] or "") for r in cursor.fetchall()}
    for t in teams_list:
        t["tournament_ids"] = tt_map.get(t["team_id"], "")
    cursor.execute("""
        SELECT player.*, team.team_name, game.game_name
        FROM player 
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN game ON player.game_id = game.game_id
    """)
    players_list = cursor.fetchall()
    cursor.execute("""
        SELECT tournament.*, game.game_name
        FROM tournament LEFT JOIN game ON tournament.game_id = game.game_id
    """)
    tournaments_list = cursor.fetchall()

    cursor.execute("""
        SELECT m.*, t1.team_name AS team1_name, t2.team_name AS team2_name,
               tr.name AS tournament_name
        FROM `match` m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        ORDER BY m.match_date DESC, m.match_time DESC
    """)
    matches_list = cursor.fetchall()
    db.close()

    data = {
        "users": users_count, "games": games_count,
        "teams": teams_count, "players": players_count,
        "tournaments": tournaments_count,
        "users_list": users_list, "games_list": games_list,
        "teams_list": teams_list, "players_list": players_list,
        "tournaments_list": tournaments_list,
        "matches_list": matches_list
    }

    return render_template("admin.html", tab=tab, data=data)


# ================= ADD =================

@app.route("/admin/add_game", methods=["POST"])
def add_game():
    db = get_db()
    cursor = db.cursor()
    name  = request.form["name"]
    desc  = request.form.get("desc")
    genre = request.form.get("genre")
    cursor.execute("INSERT INTO game (game_name, description, genre) VALUES (%s,%s,%s)", (name, desc, genre))
    db.commit()
    db.close()
    return redirect("/admin?tab=games")


@app.route("/admin/add_team", methods=["POST"])
def add_team():
    db = get_db()
    cursor = db.cursor()
    name          = request.form["name"]
    short_name    = request.form.get("short_name")
    description   = request.form.get("description")
    founded_year  = request.form.get("founded_year") or None
    tournament_ids = request.form.getlist("tournament_id")
    brand_color   = request.form.get("brand_color") or "#ff3c1e"
    instagram     = request.form.get("instagram") or None
    youtube       = request.form.get("youtube") or None
    achievements  = request.form.get("achievements") or None

    stat1 = request.form.get("stat1") or 0
    stat2 = request.form.get("stat2") or 0
    stat3 = request.form.get("stat3") or 0
    stat4 = request.form.get("stat4") or 0
    stat5 = request.form.get("stat5") or 0
    stat6 = request.form.get("stat6") or 0

    logo = None
    if "logo" in request.files:
        f = request.files["logo"]
        if f.filename:
            logo = compress_image(f.read())

    cursor.execute(
        "INSERT INTO team (team_name, short_name, logo, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (name, short_name, logo, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6)
    )
    team_id = cursor.lastrowid
    for tid in tournament_ids:
        if tid:
            cursor.execute("INSERT IGNORE INTO team_tournament (team_id, tournament_id) VALUES (%s,%s)", (team_id, tid))
    db.commit()
    db.close()
    return redirect("/admin?tab=teams")


@app.route("/admin/add_player", methods=["POST"])
def add_player():
    db = get_db()
    cursor = db.cursor()
    nickname    = request.form["nickname"]
    role        = request.form.get("role")
    team_id     = request.form.get("team_id") or None
    game_id     = request.form.get("game_id") or None
    bio         = request.form.get("bio")
    instagram   = request.form.get("instagram")
    youtube     = request.form.get("youtube")
    nationality = request.form.get("nationality") or "TH"
    achievements= request.form.get("achievements")
    mouse       = request.form.get("mouse") or None
    keyboard    = request.form.get("keyboard") or None
    headset     = request.form.get("headset") or None
    mousepad    = request.form.get("mousepad") or None
    monitor     = request.form.get("monitor") or None

    def get_img(field_name, max_size=(800,800), quality=75):
        if field_name in request.files and request.files[field_name].filename:
            return compress_image(request.files[field_name].read(), max_size=max_size, quality=quality)
        return None

    image        = get_img("image")
    cover_image  = get_img("cover_image", max_size=(1920,1080), quality=85)
    mouse_img    = get_img("mouse_img")
    keyboard_img = get_img("keyboard_img")
    headset_img  = get_img("headset_img")
    mousepad_img = get_img("mousepad_img")
    monitor_img  = get_img("monitor_img")

    stat1 = request.form.get("stat1") or 0
    stat2 = request.form.get("stat2") or 0
    stat3 = request.form.get("stat3") or 0
    stat4 = request.form.get("stat4") or 0
    stat5 = request.form.get("stat5") or 0
    stat6 = request.form.get("stat6") or 0

    cursor.execute(
        "INSERT INTO player (nickname, role, team_id, game_id, bio, image, instagram, youtube, cover_image, nationality, achievements, mouse, keyboard, headset, mousepad, monitor, mouse_img, keyboard_img, headset_img, mousepad_img, monitor_img, stat1, stat2, stat3, stat4, stat5, stat6) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (nickname, role, team_id, game_id, bio, image, instagram, youtube, cover_image, nationality, achievements, mouse, keyboard, headset, mousepad, monitor, mouse_img, keyboard_img, headset_img, mousepad_img, monitor_img, stat1, stat2, stat3, stat4, stat5, stat6)
    )
    db.commit()
    db.close()
    return redirect("/admin?tab=players")


@app.route("/admin/add_tournament", methods=["POST"])
def add_tournament():
    db = get_db()
    cursor = db.cursor()
    name     = request.form["name"]
    game_id  = request.form.get("game_id") or None
    location = request.form.get("location")
    date     = request.form.get("date") or None
    
    background_image = None
    if "background_image" in request.files:
        f = request.files["background_image"]
        if f.filename:
            # Compress to standard hero size
            background_image = compress_image(f.read(), max_size=(1920, 1080), quality=80)

    cursor.execute(
        "INSERT INTO tournament (name, game_id, location, date, background_image) VALUES (%s,%s,%s,%s,%s)",
        (name, game_id, location, date, background_image)
    )
    db.commit()
    db.close()
    return redirect("/admin?tab=tournaments")


@app.route("/admin/edit_tournament", methods=["POST"])
def edit_tournament_post():
    if session.get("role") != "admin":
        return "Access Denied", 403

    db = get_db()
    cursor = db.cursor()
    
    t_id     = request.form.get("tournament_id")
    name     = request.form.get("name")
    game_id  = request.form.get("game_id") or None
    location = request.form.get("location")
    date     = request.form.get("date") or None

    if not t_id:
        db.close()
        return "Missing tournament ID", 400

    background_image_update = ""
    params = [name, game_id, location, date]

    if "background_image" in request.files:
        f = request.files["background_image"]
        if f.filename:
            # Compress to standard hero size
            bg_data = compress_image(f.read(), max_size=(1920, 1080), quality=80)
            background_image_update = ", background_image=%s"
            params.append(bg_data)

    params.append(t_id)

    query = f"""
        UPDATE tournament 
        SET name=%s, game_id=%s, location=%s, date=%s {background_image_update}
        WHERE tournament_id=%s
    """
    
    cursor.execute(query, tuple(params))
    db.commit()
    db.close()
    return redirect("/admin?tab=tournaments")


@app.route("/admin/add_match", methods=["POST"])
def add_match():
    db = get_db()
    cursor = db.cursor()
    tournament_id = request.form.get("tournament_id") or None
    team1_id      = request.form.get("team1_id") or None
    team2_id      = request.form.get("team2_id") or None
    match_date    = request.form.get("match_date") or None
    match_time    = request.form.get("match_time") or None

    highlight_gif = None
    if "highlight_gif" in request.files:
        f = request.files["highlight_gif"]
        if f and f.filename:
            ext = f.filename.rsplit(".", 1)[-1].lower()
            if ext not in ("gif", "png", "jpg", "jpeg", "webp"):
                ext = "gif"
            filename = f"match_{str(uuid.uuid4())[:8]}.{ext}"
            save_path = os.path.join(app.root_path, "static", filename)
            f.save(save_path)
            highlight_gif = filename  # เก็บแค่ชื่อไฟล์

    cursor.execute("""
        INSERT INTO `match` (tournament_id, team1_id, team2_id, match_date, match_time, highlight_gif)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (tournament_id, team1_id, team2_id, match_date, match_time, highlight_gif))
    db.commit()
    db.close()
    return redirect("/admin?tab=tournaments")


@app.route("/admin/update_score/<int:match_id>", methods=["POST"])
def update_score(match_id):
    if request.is_json:
        data = request.get_json()
        team1_score = data.get("team1_score")
        team2_score = data.get("team2_score")
    else:
        team1_score = request.form.get("team1_score")
        team2_score = request.form.get("team2_score")
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE `match` SET team1_score=%s, team2_score=%s WHERE match_id=%s",
        (team1_score, team2_score, match_id)
    )
    db.commit()
    db.close()
    return {"success": True}, 200


# ================= DELETE =================

@app.route("/admin/delete_user/<int:id>", methods=["POST"])
def delete_user(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE user_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=users")

@app.route("/admin/delete_game/<int:id>", methods=["POST"])
def delete_game(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM game WHERE game_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=games")

@app.route("/admin/edit_game/<int:id>", methods=["POST"])
def edit_game(id):
    db = get_db()
    name = request.form.get("name")
    genre = request.form.get("genre")
    desc = request.form.get("description")
    
    if name:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE game 
            SET game_name=%s, genre=%s, description=%s 
            WHERE game_id=%s
        """, (name, genre, desc, id))
        db.commit()
    
    db.close()
    return redirect("/admin?tab=games")


# ================= EDIT =================

@app.route("/admin/edit_team/<int:id>", methods=["POST"])
def edit_team(id):
    db = get_db()
    cursor = db.cursor()
    name          = request.form["name"]
    short_name    = request.form.get("short_name")
    description   = request.form.get("description")
    founded_year  = request.form.get("founded_year") or None
    tournament_ids = request.form.getlist("tournament_id")
    brand_color   = request.form.get("brand_color") or "#ff3c1e"
    instagram     = request.form.get("instagram") or None
    youtube       = request.form.get("youtube") or None
    achievements  = request.form.get("achievements") or None

    stat1 = request.form.get("stat1") or 0
    stat2 = request.form.get("stat2") or 0
    stat3 = request.form.get("stat3") or 0
    stat4 = request.form.get("stat4") or 0
    stat5 = request.form.get("stat5") or 0
    stat6 = request.form.get("stat6") or 0

    logo = None
    if "logo" in request.files:
        f = request.files["logo"]
        if f.filename:
            logo = compress_image(f.read())

    if logo:
        cursor.execute(
            "UPDATE team SET team_name=%s, short_name=%s, logo=%s, description=%s, founded_year=%s, brand_color=%s, instagram=%s, youtube=%s, achievements=%s, stat1=%s, stat2=%s, stat3=%s, stat4=%s, stat5=%s, stat6=%s WHERE team_id=%s",
            (name, short_name, logo, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6, id)
        )
    else:
        cursor.execute(
            "UPDATE team SET team_name=%s, short_name=%s, description=%s, founded_year=%s, brand_color=%s, instagram=%s, youtube=%s, achievements=%s, stat1=%s, stat2=%s, stat3=%s, stat4=%s, stat5=%s, stat6=%s WHERE team_id=%s",
            (name, short_name, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6, id)
        )
    cursor.execute("DELETE FROM team_tournament WHERE team_id=%s", (id,))
    for tid in tournament_ids:
        if tid:
            cursor.execute("INSERT IGNORE INTO team_tournament (team_id, tournament_id) VALUES (%s,%s)", (id, tid))
    db.commit()
    db.close()
    return redirect("/admin?tab=teams")


@app.route("/admin/edit_player/<int:id>", methods=["POST"])
def edit_player(id):
    db = get_db()
    cursor = db.cursor()
    nickname    = request.form["nickname"]
    role        = request.form.get("role")
    team_id     = request.form.get("team_id") or None
    game_id     = request.form.get("game_id") or None
    bio         = request.form.get("bio")
    instagram   = request.form.get("instagram")
    youtube     = request.form.get("youtube")
    nationality = request.form.get("nationality") or "TH"
    achievements= request.form.get("achievements")
    mouse       = request.form.get("mouse") or None
    keyboard    = request.form.get("keyboard") or None
    headset     = request.form.get("headset") or None
    mousepad    = request.form.get("mousepad") or None
    monitor     = request.form.get("monitor") or None

    stat1 = request.form.get("stat1") or 0
    stat2 = request.form.get("stat2") or 0
    stat3 = request.form.get("stat3") or 0
    stat4 = request.form.get("stat4") or 0
    stat5 = request.form.get("stat5") or 0
    stat6 = request.form.get("stat6") or 0

    fields = [
        "nickname=%s", "role=%s", "team_id=%s", "game_id=%s", "bio=%s",
        "instagram=%s", "youtube=%s", "nationality=%s",
        "achievements=%s", "mouse=%s", "keyboard=%s", "headset=%s",
        "mousepad=%s", "monitor=%s",
        "stat1=%s", "stat2=%s", "stat3=%s", "stat4=%s", "stat5=%s", "stat6=%s"
    ]
    values = [
        nickname, role, team_id, game_id, bio, instagram, youtube,
        nationality, achievements, mouse, keyboard,
        headset, mousepad, monitor,
        stat1, stat2, stat3, stat4, stat5, stat6
    ]

    def add_img_field(field_name, max_size=(800,800), quality=75):
        if field_name in request.files and request.files[field_name].filename:
            fields.append(f"{field_name}=%s")
            values.append(compress_image(request.files[field_name].read(), max_size=max_size, quality=quality))

    add_img_field("image")
    add_img_field("cover_image", max_size=(1920,1080), quality=85)
    add_img_field("mouse_img")
    add_img_field("keyboard_img")
    add_img_field("headset_img")
    add_img_field("mousepad_img")
    add_img_field("monitor_img")

    values.append(id)
    query = "UPDATE player SET " + ", ".join(fields) + " WHERE player_id=%s"
    cursor.execute(query, tuple(values))
    db.commit()
    db.close()
    return redirect("/admin?tab=players")


@app.route("/admin/delete_team/<int:id>", methods=["POST"])
def delete_team(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM team WHERE team_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=teams")

@app.route("/admin/delete_player/<int:id>", methods=["POST"])
def delete_player(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM player WHERE player_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=players")

@app.route("/admin/delete_tournament/<int:id>", methods=["POST"])
def delete_tournament(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tournament WHERE tournament_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=tournaments")

@app.route("/admin/edit_tournament/<int:id>", methods=["POST"])
def edit_tournament(id):
    db = get_db()
    name = request.form.get("name")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")
    status = request.form.get("status")
    game_id = request.form.get("game_id")
    logo = request.files.get("logo")
    
    if name:
        cursor = db.cursor()
        if logo and logo.filename:
            logo_data = logo.read()
            cursor.execute("""
                UPDATE tournament 
                SET name=%s, start_date=%s, end_date=%s, status=%s, game_id=%s, logo=%s 
                WHERE tournament_id=%s
            """, (name, start_date or None, end_date or None, status, game_id or None, logo_data, id))
        else:
            cursor.execute("""
                UPDATE tournament 
                SET name=%s, start_date=%s, end_date=%s, status=%s, game_id=%s 
                WHERE tournament_id=%s
            """, (name, start_date or None, end_date or None, status, game_id or None, id))
        db.commit()
    
    db.close()
    return redirect("/admin?tab=tournaments")

@app.route("/admin/edit_match/<int:id>", methods=["POST"])
def edit_match(id):
    db = get_db()
    tourney_id = request.form.get("tournament_id")
    team1_id = request.form.get("team1_id")
    team2_id = request.form.get("team2_id")
    match_date = request.form.get("match_date")
    match_time = request.form.get("match_time")
    highlight_gif = request.form.get("highlight_gif") or request.form.get("highlight") or None

    if team1_id and team2_id:
        cursor = db.cursor()
        cursor.execute("""
            UPDATE `match`
            SET tournament_id=%s, team1_id=%s, team2_id=%s, match_date=%s, match_time=%s, highlight_gif=%s
            WHERE match_id=%s
        """, (tourney_id or None, team1_id, team2_id, match_date or None, match_time or None, highlight_gif, id))
        db.commit()
    
    db.close()
    return redirect("/admin?tab=scores")

@app.route("/admin/delete_match/<int:id>", methods=["POST"])
def delete_match(id):
    db = get_db()
    cursor = db.cursor()
    # Delete votes first to maintain referential integrity
    cursor.execute("DELETE FROM vote WHERE match_id=%s", (id,))
    cursor.execute("DELETE FROM `match` WHERE match_id=%s", (id,))
    db.commit()
    db.close()
    return redirect("/admin?tab=scores")


# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True) 