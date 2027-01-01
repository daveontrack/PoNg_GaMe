import os
import sqlite3
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "pong_game.db")


def _connect():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                opponent TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                winning_score INTEGER NOT NULL,
                result TEXT NOT NULL,
                match_date TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT UNIQUE NOT NULL,
                total_matches INTEGER NOT NULL DEFAULT 0,
                total_wins INTEGER NOT NULL DEFAULT 0,
                total_losses INTEGER NOT NULL DEFAULT 0,
                highest_score INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()
    except Exception:
        try:
            conn.close()
        except Exception:
            pass


def save_score(player_name, score, opponent, difficulty, winning_score, result):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            "INSERT INTO scores (player_name, score, opponent, difficulty, winning_score, result, match_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (player_name, int(score), opponent, difficulty, int(winning_score), result, now),
        )
        # upsert player
        cur.execute("SELECT * FROM players WHERE player_name = ?", (player_name,))
        row = cur.fetchone()
        if row is None:
            cur.execute(
                "INSERT INTO players (player_name, total_matches, total_wins, total_losses, highest_score) VALUES (?, ?, ?, ?, ?)",
                (player_name, 1, 1 if result == "Win" else 0, 0 if result == "Win" else 1, int(score)),
            )
        else:
            total_matches = row["total_matches"] + 1
            total_wins = row["total_wins"] + (1 if result == "Win" else 0)
            total_losses = row["total_losses"] + (0 if result == "Win" else 1)
            highest = max(row["highest_score"], int(score))
            cur.execute(
                "UPDATE players SET total_matches=?, total_wins=?, total_losses=?, highest_score=? WHERE player_name=?",
                (total_matches, total_wins, total_losses, highest, player_name),
            )
        conn.commit()
        conn.close()
    except Exception:
        try:
            conn.close()
        except Exception:
            pass


def get_high_score():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT MAX(highest_score) AS hs FROM players")
        row = cur.fetchone()
        conn.close()
        if row and row["hs"] is not None:
            return int(row["hs"])
    except Exception:
        pass
    return 0


def get_top_scores(limit=10):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT p.player_name, p.highest_score,
                (SELECT s.difficulty FROM scores s
                 WHERE s.player_name = p.player_name
                 ORDER BY s.score DESC, s.match_date DESC LIMIT 1) AS difficulty
            FROM players p
            ORDER BY p.highest_score DESC, p.player_name ASC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            result.append({
                "name": r["player_name"],
                "score": int(r["highest_score"]),
                "difficulty": r["difficulty"] or "Medium",
            })
        return result
    except Exception:
        return []


def get_match_history(limit=50):
    # Group two rows per match by match_date to show both scores.
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT player_name, score, opponent, difficulty, result, match_date
            FROM scores
            ORDER BY match_date DESC
            LIMIT ?
        """, (limit * 2,))
        rows = cur.fetchall()
        conn.close()
        # Group by match_date
        groups = {}
        order = []
        for r in rows:
            d = r["match_date"]
            if d not in groups:
                groups[d] = []
                order.append(d)
            groups[d].append(r)
        history = []
        for d in order:
            items = groups[d]
            if len(items) >= 2:
                a, b = items[0], items[1]
                # determine winner
                if a["result"] == "Win":
                    winner = a["player_name"]
                else:
                    winner = b["player_name"]
                history.append({
                    "p1_name": a["player_name"],
                    "p1_score": int(a["score"]),
                    "p2_name": a["opponent"],
                    "p2_score": int(b["score"]) if b["player_name"] == a["opponent"] else int(items[1]["score"]),
                    "winner": winner,
                    "difficulty": a["difficulty"],
                    "date": d,
                })
            else:
                r = items[0]
                history.append({
                    "p1_name": r["player_name"],
                    "p1_score": int(r["score"]),
                    "p2_name": r["opponent"],
                    "p2_score": 0,
                    "winner": r["player_name"] if r["result"] == "Win" else r["opponent"],
                    "difficulty": r["difficulty"],
                    "date": d,
                })
            if len(history) >= limit:
                break
        return history
    except Exception:
        return []


def get_player_statistics(player_name):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM players WHERE player_name = ?", (player_name,))
        row = cur.fetchone()
        conn.close()
        if row:
            return {
                "name": row["player_name"],
                "matches": row["total_matches"],
                "wins": row["total_wins"],
                "losses": row["total_losses"],
                "highest": row["highest_score"],
            }
    except Exception:
        pass
    return None