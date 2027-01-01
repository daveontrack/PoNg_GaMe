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
                highest_score INTEGER NOT NULL DEFAULT 0,
                ai_wins INTEGER NOT NULL DEFAULT 0,
                current_streak INTEGER NOT NULL DEFAULT 0,
                longest_streak INTEGER NOT NULL DEFAULT 0,
                powerups_collected INTEGER NOT NULL DEFAULT 0
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tournaments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                size INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                champion TEXT,
                created_date TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tournament_players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id INTEGER NOT NULL,
                player_name TEXT NOT NULL,
                seed INTEGER NOT NULL,
                FOREIGN KEY (tournament_id) REFERENCES tournaments(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tournament_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id INTEGER NOT NULL,
                round INTEGER NOT NULL,
                match_number INTEGER NOT NULL,
                player1 TEXT,
                player2 TEXT,
                winner TEXT,
                score1 INTEGER,
                score2 INTEGER,
                played_date TEXT,
                FOREIGN KEY (tournament_id) REFERENCES tournaments(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                achievement_key TEXT NOT NULL,
                unlocked_date TEXT NOT NULL,
                UNIQUE(player_name, achievement_key)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS replays (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player1 TEXT NOT NULL,
                player2 TEXT NOT NULL,
                score1 INTEGER NOT NULL,
                score2 INTEGER NOT NULL,
                winner TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                match_date TEXT NOT NULL,
                frames TEXT NOT NULL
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
    expected_players = ["id", "player_name", "total_matches", "total_wins", "total_losses", "highest_score", "ai_wins", "current_streak", "longest_streak", "powerups_collected"]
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
                "ai_wins": row["ai_wins"] or 0,
                "current_streak": row["current_streak"] or 0,
                "longest_streak": row["longest_streak"] or 0,
                "powerups_collected": row["powerups_collected"] or 0,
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
                "ai_wins": r["ai_wins"] or 0,
                "current_streak": r["current_streak"] or 0,
                "longest_streak": r["longest_streak"] or 0,
                "powerups_collected": r["powerups_collected"] or 0,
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
                "ai_wins": r["ai_wins"] or 0,
                "current_streak": r["current_streak"] or 0,
                "longest_streak": r["longest_streak"] or 0,
                "powerups_collected": r["powerups_collected"] or 0,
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


def create_tournament(name, size):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        import datetime as _dt
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("INSERT INTO tournaments (name, size, status, created_date) VALUES (?, ?, 'active', ?)", (name, size, now))
        tid = cur.lastrowid
        conn.commit()
        conn.close()
        return tid
    except Exception:
        return None


def add_tournament_player(tournament_id, player_name, seed):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("INSERT INTO tournament_players (tournament_id, player_name, seed) VALUES (?, ?, ?)", (tournament_id, player_name, seed))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_tournaments():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tournaments ORDER BY created_date DESC")
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            result.append({
                "id": r["id"],
                "name": r["name"],
                "size": r["size"],
                "status": r["status"],
                "champion": r["champion"],
                "date": r["created_date"],
            })
        return result
    except Exception:
        return []


def get_tournament(tournament_id):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tournaments WHERE id = ?", (tournament_id,))
        r = cur.fetchone()
        conn.close()
        if r:
            return {"id": r["id"], "name": r["name"], "size": r["size"], "status": r["status"], "champion": r["champion"], "date": r["created_date"]}
    except Exception:
        pass
    return None


def get_tournament_players(tournament_id):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tournament_players WHERE tournament_id = ? ORDER BY seed", (tournament_id,))
        rows = cur.fetchall()
        conn.close()
        return [{"name": r["player_name"], "seed": r["seed"]} for r in rows]
    except Exception:
        return []


def create_tournament_matches(tournament_id, pairs, round_num=1):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        for i, (p1, p2) in enumerate(pairs, start=1):
            cur.execute("INSERT INTO tournament_matches (tournament_id, round, match_number, player1, player2) VALUES (?, ?, ?, ?, ?)", (tournament_id, round_num, i, p1, p2))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_tournament_matches(tournament_id, round_num=None):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        if round_num is None:
            cur.execute("SELECT * FROM tournament_matches WHERE tournament_id = ? ORDER BY round, match_number", (tournament_id,))
        else:
            cur.execute("SELECT * FROM tournament_matches WHERE tournament_id = ? AND round = ? ORDER BY match_number", (tournament_id, round_num))
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            result.append({
                "id": r["id"],
                "round": r["round"],
                "match_number": r["match_number"],
                "player1": r["player1"],
                "player2": r["player2"],
                "winner": r["winner"],
                "score1": r["score1"],
                "score2": r["score2"],
                "played_date": r["played_date"],
            })
        return result
    except Exception:
        return []


def record_tournament_match(match_id, winner, score1, score2):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        import datetime as _dt
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("UPDATE tournament_matches SET winner = ?, score1 = ?, score2 = ?, played_date = ? WHERE id = ?", (winner, score1, score2, now, match_id))
        conn.commit()
        conn.close()
    except Exception:
        pass


def update_tournament_status(tournament_id, status, champion=None):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("UPDATE tournaments SET status = ?, champion = ? WHERE id = ?", (status, champion, tournament_id))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_active_tournament_count():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM tournaments WHERE status='active'")
        c = cur.fetchone()["c"]
        conn.close()
        return c
    except Exception:
        return 0


def unlock_achievement(player_name, achievement_key):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        import datetime as _dt
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("INSERT OR IGNORE INTO achievements (player_name, achievement_key, unlocked_date) VALUES (?, ?, ?)", (player_name, achievement_key, now))
        conn.commit()
        conn.close()
        return cur.rowcount > 0
    except Exception:
        return False


def get_player_achievements(player_name):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT achievement_key, unlocked_date FROM achievements WHERE player_name = ?", (player_name,))
        rows = cur.fetchall()
        conn.close()
        return [{"key": r["achievement_key"], "date": r["unlocked_date"]} for r in rows]
    except Exception:
        return []


def get_all_achievements():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT player_name, achievement_key, unlocked_date FROM achievements ORDER BY unlocked_date DESC")
        rows = cur.fetchall()
        conn.close()
        return [{"player": r["player_name"], "key": r["achievement_key"], "date": r["unlocked_date"]} for r in rows]
    except Exception:
        return []


def update_player_progress(player_name, won, vs_ai=False):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM players WHERE player_name = ?", (player_name,))
        row = cur.fetchone()
        if row is None:
            conn.close()
            return
        current = row["current_streak"] or 0
        longest = row["longest_streak"] or 0
        ai_wins = row["ai_wins"] or 0
        if won:
            current += 1
            if current > longest:
                longest = current
            if vs_ai:
                ai_wins += 1
        else:
            current = 0
        cur.execute("UPDATE players SET current_streak=?, longest_streak=?, ai_wins=? WHERE player_name=?", (current, longest, ai_wins, player_name))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_achievement_count(player_name):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM achievements WHERE player_name = ?", (player_name,))
        c = cur.fetchone()["c"]
        conn.close()
        return c
    except Exception:
        return 0


def save_replay(player1, player2, score1, score2, winner, difficulty, frames):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        import datetime as _dt
        import json as _json
        now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("INSERT INTO replays (player1, player2, score1, score2, winner, difficulty, match_date, frames) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (player1, player2, score1, score2, winner, difficulty, now, _json.dumps(frames)))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_replays(limit=50):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT id, player1, player2, score1, score2, winner, difficulty, match_date FROM replays ORDER BY match_date DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        conn.close()
        return [{"id": r["id"], "player1": r["player1"], "player2": r["player2"], "score1": r["score1"], "score2": r["score2"], "winner": r["winner"], "difficulty": r["difficulty"], "date": r["match_date"]} for r in rows]
    except Exception:
        return []


def get_replay(replay_id):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM replays WHERE id = ?", (replay_id,))
        r = cur.fetchone()
        conn.close()
        if r:
            import json as _json
            return {"id": r["id"], "player1": r["player1"], "player2": r["player2"], "score1": r["score1"], "score2": r["score2"], "winner": r["winner"], "difficulty": r["difficulty"], "date": r["match_date"], "frames": _json.loads(r["frames"])}
    except Exception:
        pass
    return None


def increment_powerups_collected(player_name):
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("UPDATE players SET powerups_collected = powerups_collected + 1 WHERE player_name = ?", (player_name,))
        if cur.rowcount == 0:
            create_player(player_name)
            cur.execute("UPDATE players SET powerups_collected = powerups_collected + 1 WHERE player_name = ?", (player_name,))
        conn.commit()
        conn.close()
    except Exception:
        pass
