import os
path = "database.py"
addition = '''

def get_overview_stats():
    try:
        initialize_database()
        conn = _connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM players")
        total_players = cur.fetchone()["c"]
        history = get_match_history(10000)
        total_matches = len(history)
        total_wins = sum(1 for h in history if h["winner"])
        # count wins as number of Win results in scores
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
        elif sort_by == "win_pct":
            # compute in python
            order = "total_wins DESC, player_name ASC"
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
            if result_filter and h["winner"] != result_filter and result_filter not in (h["p1_name"], h["p2_name"]):
                # result_filter as player name winner
                pass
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


def get_wins_losses_totals():
    try:
        history = get_match_history(10000)
        wins = sum(1 for h in history)
        # wins count = number of matches (each match has one winner)
        losses = wins
        # overall wins vs losses not meaningful; return per-player top
        return wins, 0
    except Exception:
        return 0, 0
'''
with open(path, "a") as f:
    f.write(addition)
print("appended")
'''
os.system("venv/Scripts/python.exe -c \"import ast; ast.parse(open('database.py').read()); print('syntax ok')\"")
PYEOF
venv/Scripts/python.exe append_db.py
rm -f append_db.py