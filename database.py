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
        _migrate(conn)
        conn.commit()
        conn.close()
    except Exception:
        try:
            conn.close()
        except Exception:
            pass


def _migrate(conn):
    cur = conn.cursor()
    def cols(table):
        cur.execute("PRAGMA table_info(" + table + ")")
        return [r[1] for r in cur.fetchall()]
    expected_players = ["id", "player_name", "total_matches", "total_wins", "total_losses", "highest_score"]
    expected_scores = ["id", "player_name", "score", "opponent", "difficulty", "winning_score", "result", "match_date"]
    for col in expected_players:
        if col not in cols("players") and col != "id":
            ctype = "INTEGER" if col in ("total_matches", "total_wins", "total_losses", "highest_score") else "TEXT"
            cur.execute("ALTER TABLE players ADD COLUMN " + col + " " + ctype)
    for col in expected_scores:
        if col not in cols("scores") and col != "id":
            ctype = "INTEGER" if col in ("score", "winning_score") else "TEXT"
            cur.execute("ALTER TABLE scores ADD COLUMN " + col + " " + ctype)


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
            matches = row["total_matches"] or 0
            wins = row["total_wins"] or 0
            pct = (wins / matches * 100.0) if matches > 0 else 0.0
            return {
                "name": row["player_name"],
                "matches": matches,
                "wins": wins,
                "losses": row["total_losses"] or 0,
                "highest": row["highest_score"] or 0,
                "win_pct": pct,
            }
    except Exception:
        pass
    return None

def get_all_player_stats():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM players ORDER BY total_wins DESC, highest_score DESC")
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            matches = r["total_matches"] or 0
            wins = r["total_wins"] or 0
            pct = (wins / matches * 100.0) if matches > 0 else 0.0
            result.append({
                "name": r["player_name"],
                "matches": matches,
                "wins": wins,
                "losses": r["total_losses"] or 0,
                "highest": r["highest_score"] or 0,
                "win_pct": pct,
            })
        return result
    except Exception:
        return []

def get_overview_stats():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM players")
        total_players = cur.fetchone()["c"]
        history = get_match_history(10000)
        total_matches = len(history)
        cur.execute("SELECT COUNT(*) AS c FROM scores WHERE result='Win'")
        total_wins = cur.fetchone()["c"]
        cur.execute("SELECT COALESCE(MAX(score),0) AS m FROM scores")
        highest_score = cur.fetchone()["m"] or 0
        cur.execute("SELECT COALESCE(MAX(highest_score),0) AS m FROM players")
        ph = cur.fetchone()["m"] or 0
        if ph > highest_score:
            highest_score = ph
        recent = history[:5]
        conn.close()
        return {
            "total_players": total_players,
            "total_matches": total_matches,
            "total_wins": total_wins,
            "highest_score": highest_score,
            "recent": recent,
        }
    except Exception:
        return {"total_players": 0, "total_matches": 0, "total_wins": 0, "highest_score": 0, "recent": []}


def get_leaderboard(sort_by="wins", search="", limit=50):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        where = ""
        params = []
        if search:
            where = " WHERE player_name LIKE ?"
            params.append("%" + search + "%")
        if sort_by == "highest":
            order = "highest_score DESC, player_name ASC"
        else:
            order = "total_wins DESC, highest_score DESC"
        cur.execute("SELECT * FROM players" + where + " ORDER BY " + order + " LIMIT ?", params + [limit])
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            matches = r["total_matches"] or 0
            wins = r["total_wins"] or 0
            pct = (wins / matches * 100.0) if matches > 0 else 0.0
            result.append({
                "name": r["player_name"],
                "matches": matches,
                "wins": wins,
                "losses": r["total_losses"] or 0,
                "highest": r["highest_score"] or 0,
                "win_pct": pct,
            })
        if sort_by == "win_pct":
            result.sort(key=lambda x: x["win_pct"], reverse=True)
        return result
    except Exception:
        return []


def get_match_history_filtered(page=1, per_page=10, search="", difficulty="", result_filter=""):
    try:
        initialize_database()
        history = get_match_history(10000)
        filtered = []
        for h in history:
            if search:
                s = search.lower()
                if s not in h["p1_name"].lower() and s not in h["p2_name"].lower() and s not in h["winner"].lower():
                    continue
            if difficulty and h["difficulty"] != difficulty:
                continue
            if result_filter:
                if result_filter == "Win":
                    pass
                elif result_filter not in (h["p1_name"], h["p2_name"], h["winner"]):
                    continue
            filtered.append(h)
        total = len(filtered)
        start = (page - 1) * per_page
        end = start + per_page
        return filtered[start:end], total
    except Exception:
        return [], 0


def get_matches_over_time():
    try:
        history = get_match_history(10000)
        counts = {}
        for h in history:
            d = h["date"][:10]
            counts[d] = counts.get(d, 0) + 1
        labels = sorted(counts.keys())
        data = [counts[l] for l in labels]
        return labels, data
    except Exception:
        return [], []


def get_wins_losses_by_player():
    try:
        stats = get_all_player_stats()
        labels = [s["name"] for s in stats]
        wins = [s["wins"] for s in stats]
        losses = [s["losses"] for s in stats]
        return labels, wins, losses
    except Exception:
        return [], [], []
