import os
import sqlite3
from flask import Flask, request, render_template_string

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "pong_game.db")

app = Flask(__name__)

SCORES_COLS = ["id", "player_name", "score", "opponent", "difficulty", "winning_score", "result", "match_date"]
PLAYERS_COLS = ["id", "player_name", "total_matches", "total_wins", "total_losses", "highest_score"]

HTML = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Pong Game DB Viewer</title>
<style>
 body { font-family: Arial, sans-serif; margin: 20px; background:#111; color:#eee; }
 h1 { color:#0ff; }
 h2 { color:#0f0; margin-top:24px; }
 table { border-collapse: collapse; width:100%; margin:10px 0; }
 th, td { border:1px solid #444; padding:6px 8px; text-align:left; }
 th { background:#222; }
 tr:nth-child(even){ background:#1a1a1a; }
 .controls { margin:10px 0; }
 input, select, button { padding:6px; margin-right:6px; }
 a { color:#0ff; }
 .card { background:#1a1a1a; padding:12px; border-radius:8px; margin:10px 0; }
</style>
</head>
<body>
<h1>Pong Game Database Viewer</h1>
<p>Read-only view of pong_game.db</p>
<div class="controls">
  <form method="get" action="/">
    <input type="text" name="search" value="{{ search }}" placeholder="Search player/opponent/difficulty/result">
    <select name="table">
      <option value="scores" {% if table=='scores' %}selected{% endif %}>scores</option>
      <option value="players" {% if table=='players' %}selected{% endif %}>players</option>
    </select>
    <select name="sort">
      {% for c in cols %}
      <option value="{{ c }}" {% if sort==c %}selected{% endif %}>{{ c }}</option>
      {% endfor %}
    </select>
    <select name="order">
      <option value="desc" {% if order=='desc' %}selected{% endif %}>desc</option>
      <option value="asc" {% if order=='asc' %}selected{% endif %}>asc</option>
    </select>
    <button type="submit">Apply</button>
    <a href="/"><button type="button">Refresh</button></a>
  </form>
</div>

<div class="card">
<h2>Table: {{ table }}</h2>
<table>
<tr>
{% for c in cols %}
<th><a href="/?table={{table}}&search={{search}}&sort={{c}}&order={% if sort==c and order=='asc' %}desc{% else %}asc{% endif %}">{{ c }}</a></th>
{% endfor %}
</tr>
{% for row in rows %}
<tr>
{% for c in cols %}
<td>{{ row[c] }}</td>
{% endfor %}
</tr>
{% endfor %}
</table>
<p>Total: {{ rows|length }}</p>
</div>

<div class="card">
<h2>Top 10 Leaderboard</h2>
<table>
<tr><th>Rank</th><th>Player</th><th>Highest Score</th><th>Difficulty</th></tr>
{% for r in leaderboard %}
<tr><td>{{ loop.index }}</td><td>{{ r['player_name'] }}</td><td>{{ r['highest_score'] }}</td><td>{{ r['difficulty'] }}</td></tr>
{% endfor %}
</table>
</div>

<div class="card">
<h2>Player Statistics</h2>
<table>
<tr><th>Player</th><th>Matches</th><th>Wins</th><th>Losses</th><th>Win %</th><th>High Score</th></tr>
{% for r in player_stats %}
<tr><td>{{ r['name'] }}</td><td>{{ r['matches'] }}</td><td>{{ r['wins'] }}</td><td>{{ r['losses'] }}</td><td>{{ "%.1f"|format(r['win_pct']) }}</td><td>{{ r['highest'] }}</td></tr>
{% endfor %}
</table>
</div>

<div class="card">
<h2>Match History (latest first)</h2>
<table>
<tr><th>Date</th><th>Player</th><th>Score</th><th>Opponent</th><th>Result</th><th>Difficulty</th></tr>
{% for r in history %}
<tr><td>{{ r['match_date'] }}</td><td>{{ r['player_name'] }}</td><td>{{ r['score'] }}</td><td>{{ r['opponent'] }}</td><td>{{ r['result'] }}</td><td>{{ r['difficulty'] }}</td></tr>
{% endfor %}
</table>
</div>
</body>
</html>
"""


def get_conn():
    uri = "file:{}?mode=ro".format(DATABASE_PATH.replace("\\", "/"))
    return sqlite3.connect(uri, uri=True)


def fetch_table(table, search, sort, order):
    if table == "players":
        cols = PLAYERS_COLS
        base = "SELECT * FROM players"
        where = ""
        params = []
        if search:
            where = " WHERE player_name LIKE ?"
            params.append("%" + search + "%")
    else:
        table = "scores"
        cols = SCORES_COLS
        base = "SELECT * FROM scores"
        where = ""
        params = []
        if search:
            where = " WHERE player_name LIKE ? OR opponent LIKE ? OR difficulty LIKE ? OR result LIKE ?"
            params = ["%" + search + "%"] * 4
    if sort not in cols:
        sort = cols[0]
    if order not in ("asc", "desc"):
        order = "desc"
    sql = "{}{} ORDER BY {} {}".format(base, where, sort, order)
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        rows = [dict(r) for r in cur.fetchall()]
    except Exception:
        rows = []
    conn.close()
    return cols, rows


def fetch_leaderboard():
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT p.player_name, p.highest_score,
                (SELECT s.difficulty FROM scores s WHERE s.player_name=p.player_name
                 ORDER BY s.score DESC, s.match_date DESC LIMIT 1) AS difficulty
            FROM players p ORDER BY p.highest_score DESC LIMIT 10
        """)
        rows = [dict(r) for r in cur.fetchall()]
    except Exception:
        rows = []
    conn.close()
    for r in rows:
        if not r.get("difficulty"):
            r["difficulty"] = "Medium"
    return rows


def fetch_player_stats():
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute("SELECT player_name, total_matches, total_wins, total_losses, highest_score FROM players ORDER BY total_wins DESC, highest_score DESC")
        rows = []
        for r in cur.fetchall():
            m = r["total_matches"] or 0
            w = r["total_wins"] or 0
            pct = (w / m * 100.0) if m > 0 else 0.0
            rows.append({
                "name": r["player_name"],
                "matches": m,
                "wins": w,
                "losses": r["total_losses"] or 0,
                "highest": r["highest_score"] or 0,
                "win_pct": pct,
            })
    except Exception:
        rows = []
    conn.close()
    return rows

def fetch_history():
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM scores ORDER BY match_date DESC LIMIT 200")
        rows = [dict(r) for r in cur.fetchall()]
    except Exception:
        rows = []
    conn.close()
    return rows


@app.route("/")
def index():
    table = request.args.get("table", "scores")
    search = request.args.get("search", "")
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "desc")
    cols, rows = fetch_table(table, search, sort, order)
    leaderboard = fetch_leaderboard()
    history = fetch_history()
    player_stats = fetch_player_stats()
    return render_template_string(HTML, table=table, search=search, sort=sort, order=order,
                                 cols=cols, rows=rows, leaderboard=leaderboard, history=history,
                                 player_stats=player_stats)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)