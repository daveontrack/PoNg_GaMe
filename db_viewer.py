import os
import sqlite3
import json
from flask import Flask, request, render_template_string

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "pong_game.db")

app = Flask(__name__)

CSS = """
<style>
:root { --bg:#0a0e1a; --panel:#12182b; --card:#1a2240; --accent:#00e5ff; --accent2:#ff4081; --text:#e8ecf4; --muted:#8a93a8; --border:#2a3355; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Segoe UI',Roboto,Arial,sans-serif; background:var(--bg); color:var(--text); }
.layout { display:flex; min-height:100vh; }
.sidebar { width:240px; background:var(--panel); border-right:1px solid var(--border); padding:20px; position:sticky; top:0; height:100vh; }
.sidebar h1 { color:var(--accent); font-size:20px; margin:0 0 20px; }
.sidebar a { display:block; padding:10px 12px; color:var(--muted); text-decoration:none; border-radius:8px; margin-bottom:6px; }
.sidebar a:hover, .sidebar a.active { background:var(--card); color:var(--accent); }
.main { flex:1; padding:24px; }
.header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; }
.header h2 { margin:0; color:var(--accent); }
.cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin-bottom:24px; }
.card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:18px; }
.card .label { color:var(--muted); font-size:13px; }
.card .value { font-size:28px; font-weight:700; color:var(--accent); margin-top:6px; }
.section { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:18px; margin-bottom:20px; }
.section h3 { margin:0 0 12px; color:var(--accent2); }
table { width:100%; border-collapse:collapse; }
th, td { padding:10px 8px; border-bottom:1px solid var(--border); text-align:left; font-size:14px; }
th { color:var(--accent); }
tr:hover { background:rgba(0,229,255,0.05); }
.controls { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:12px; }
.controls input, .controls select, .controls button { padding:8px 10px; border-radius:8px; border:1px solid var(--border); background:var(--panel); color:var(--text); }
.controls button { background:var(--accent); color:#000; font-weight:600; cursor:pointer; }
.pagination { display:flex; gap:8px; margin-top:12px; flex-wrap:wrap; }
.pagination a { padding:6px 10px; background:var(--panel); border-radius:6px; text-decoration:none; color:var(--text); }
.chart { height:320px; }
@media(max-width:768px){ .sidebar { width:100%; height:auto; position:relative; } .layout { flex-direction:column; } }
</style>
"""

SIDEBAR = """
<div class="sidebar">
  <h1>Pong Dashboard</h1>
  <a href="/" class="{active_overview}">Overview</a>
  <a href="/leaderboard" class="{active_leaderboard}">Leaderboard</a>
  <a href="/history" class="{active_history}">Match History</a>
  <a href="/players" class="{active_players}">Player Stats</a>
  <a href="/tournaments" class="{active_tournaments}">Tournaments</a>
  <a href="/achievements" class="{active_achievements}">Achievements</a>
</div>
"""

def get_conn():
    uri = "file:{}?mode=ro".format(DATABASE_PATH.replace("\\", "/"))
    return sqlite3.connect(uri, uri=True)

def layout(page, title, body):
    sb = SIDEBAR.format(
        active_overview="active" if page=="overview" else "",
        active_leaderboard="active" if page=="leaderboard" else "",
        active_history="active" if page=="history" else "",
        active_players="active" if page=="players" else "",
        active_tournaments="active" if page=="tournaments" else "",
        active_achievements="active" if page=="achievements" else "",
    )
    return render_template_string("""
<!doctype html><html><head><meta charset="utf-8"><title>""" + title + """</title>
""" + CSS + """
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head><body><div class="layout">""" + sb + """
<div class="main"><div class="header"><h2>""" + title + """</h2></div>
""" + body + """</div></div></body></html>
""", page=page)

@app.route("/")
def overview():
    import database
    database.initialize_database()
    stats = database.get_overview_stats()
    tournaments = database.get_tournaments()
    total_t = len(tournaments)
    active_t = sum(1 for t in tournaments if t["status"] == "active")
    completed_t = sum(1 for t in tournaments if t["status"] == "completed")
    labels, data = database.get_matches_over_time()
    plabels, pwins, plosses = database.get_wins_losses_by_player()
    cards = (
        '<div class="cards">'
        '<div class="card"><div class="label">Total Players</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Total Matches</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Total Wins</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Highest Score</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Total Tournaments</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Active Tournaments</div><div class="value">%d</div></div>'
        '<div class="card"><div class="label">Completed Tournaments</div><div class="value">%d</div></div>'
        '</div>'
    ) % (stats["total_players"], stats["total_matches"], stats["total_wins"], stats["highest_score"], total_t, active_t, completed_t)
    recent_rows = ""
    for r in stats["recent"]:
        recent_rows += "<tr><td>%s</td><td>%d</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>" % (
            r["p1_name"], r["p1_score"], r["p2_name"], r["p2_score"], r["winner"], r["date"][:16])
    recent_tbl = (
        '<div class="section"><h3>Recent Matches</h3>'
        '<table><tr><th>P1</th><th>Score</th><th>P2</th><th>Score</th><th>Winner</th><th>Date</th></tr>'
        '%s</table></div>'
    ) % recent_rows
    charts = (
        '<div class="section"><h3>Matches Over Time</h3><div class="chart"><canvas id="c1"></canvas></div></div>'
        '<div class="section"><h3>Wins vs Losses by Player</h3><div class="chart"><canvas id="c2"></canvas></div></div>'
        '<script>'
        'const ctx1 = document.getElementById("c1").getContext("2d");'
        'new Chart(ctx1, { type:"line", data:{ labels:%s, datasets:[{ label:"Matches", data:%s, borderColor:"#00e5ff", backgroundColor:"rgba(0,229,255,0.2)", fill:true }] }, options:{ responsive:true, maintainAspectRatio:false } });'
        'const ctx2 = document.getElementById("c2").getContext("2d");'
        'new Chart(ctx2, { type:"bar", data:{ labels:%s, datasets:[{ label:"Wins", data:%s, backgroundColor:"#00e5ff" }, { label:"Losses", data:%s, backgroundColor:"#ff4081" }] }, options:{ responsive:true, maintainAspectRatio:false } });'
        '</script>'
    ) % (json.dumps(labels), json.dumps(data), json.dumps(plabels), json.dumps(pwins), json.dumps(plosses))
    body = cards + recent_tbl + charts
    return layout("overview", "Dashboard Overview", body)

@app.route("/leaderboard")
def leaderboard_page():
    import database
    database.initialize_database()
    sort_by = request.args.get("sort", "wins")
    search = request.args.get("search", "")
    rows = database.get_leaderboard(sort_by=sort_by, search=search, limit=50)
    tr = ""
    for i, r in enumerate(rows, start=1):
        tr += "<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%.1f%%</td><td>%d</td></tr>" % (
            i, r["name"], r["matches"], r["wins"], r["losses"], r["win_pct"], r["highest"])
    body = (
        '<form class="controls" method="get" action="/leaderboard">'
        '<input type="text" name="search" value="%s" placeholder="Search player">'
        '<select name="sort">'
        '<option value="wins" %s>Sort by Wins</option>'
        '<option value="highest" %s>Sort by Highest Score</option>'
        '<option value="win_pct" %s>Sort by Win %%</option>'
        '</select>'
        '<button type="submit">Apply</button>'
        '</form>'
        '<div class="section"><h3>Leaderboard</h3>'
        '<table><tr><th>Rank</th><th>Player</th><th>Matches</th><th>Wins</th><th>Losses</th><th>Win %%</th><th>High Score</th></tr>'
        '%s</table></div>'
    ) % (search, "selected" if sort_by=="wins" else "", "selected" if sort_by=="highest" else "", "selected" if sort_by=="win_pct" else "", tr)
    return layout("leaderboard", "Leaderboard", body)

@app.route("/history")
def history_page():
    import database
    database.initialize_database()
    page = int(request.args.get("page", 1))
    search = request.args.get("search", "")
    difficulty = request.args.get("difficulty", "")
    per_page = 10
    rows, total = database.get_match_history_filtered(page=page, per_page=per_page, search=search, difficulty=difficulty)
    tr = ""
    for r in rows:
        tr += "<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>" % (
            r["date"][:19], r["p1_name"], r["p1_score"], r["p2_name"], r["p2_score"], r["winner"], r["difficulty"])
    pages = (total + per_page - 1) // per_page
    pag = ""
    for p in range(1, pages+1):
        pag += '<a href="/history?page=%d&search=%s&difficulty=%s">%d</a> ' % (p, search, difficulty, p)
    body = (
        '<form class="controls" method="get" action="/history">'
        '<input type="text" name="search" value="%s" placeholder="Search player/winner">'
        '<select name="difficulty">'
        '<option value="">All difficulties</option>'
        '<option value="Easy" %s>Easy</option>'
        '<option value="Medium" %s>Medium</option>'
        '<option value="Hard" %s>Hard</option>'
        '</select>'
        '<button type="submit">Filter</button>'
        '</form>'
        '<div class="section"><h3>Match History (page %d of %d, %d total)</h3>'
        '<table><tr><th>Date</th><th>Player 1</th><th>Score</th><th>Player 2</th><th>Score</th><th>Winner</th><th>Difficulty</th></tr>'
        '%s</table>'
        '<div class="pagination">%s</div></div>'
    ) % (search, "selected" if difficulty=="Easy" else "", "selected" if difficulty=="Medium" else "", "selected" if difficulty=="Hard" else "", page, max(pages,1), total, tr, pag)
    return layout("history", "Match History", body)

@app.route("/players")
def players_page():
    import database
    database.initialize_database()
    stats = database.get_all_player_stats()
    tr = ""
    for r in stats:
        tr += "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%.1f%%</td><td>%d</td></tr>" % (
            r["name"], r["matches"], r["wins"], r["losses"], r["win_pct"], r["highest"])
    body = (
        '<div class="section"><h3>Player Statistics</h3>'
        '<table><tr><th>Player</th><th>Matches</th><th>Wins</th><th>Losses</th><th>Win %%</th><th>High Score</th></tr>'
        '%s</table></div>'
    ) % tr
    return layout("players", "Player Statistics", body)

@app.route("/tournaments")
def tournaments_page():
    import database
    database.initialize_database()
    tournaments = database.get_tournaments()
    body = '<div class="section"><h3>Tournaments</h3>'
    for t in tournaments:
        players = database.get_tournament_players(t["id"])
        matches = database.get_tournament_matches(t["id"])
        body += '<div class="card" style="margin-bottom:12px;"><b>%s</b> (size %d, %s)' % (t["name"], t["size"], t["status"])
        if t["champion"]:
            body += ' - Champion: %s' % t["champion"]
        body += '<br>Players: %s<br>' % ", ".join(p["name"] for p in players)
        body += '<table><tr><th>Round</th><th>Match</th><th>P1</th><th>P2</th><th>Winner</th><th>Score</th></tr>'
        for m in matches:
            body += '<tr><td>%d</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s-%s</td></tr>' % (
                m["round"], m["match_number"], m["player1"], m["player2"], m["winner"] or "", 
                str(m["score1"]) if m["score1"] is not None else "", str(m["score2"]) if m["score2"] is not None else "")
        body += '</table></div>'
    if not tournaments:
        body += '<p>No tournaments yet.</p>'
    body += '</div>'
    return layout("tournaments", "Tournaments", body)

@app.route("/achievements")
def achievements_page():
    import database
    database.initialize_database()
    achs = database.get_all_achievements()
    body = '<div class="section"><h3>Achievements</h3>'
    body += '<table><tr><th>Player</th><th>Achievement</th><th>Date</th></tr>'
    for a in achs:
        body += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (a["player"], a["key"], a["date"][:16])
    body += '</table></div>'
    if not achs:
        body += '<p>No achievements yet.</p>'
    return layout("achievements", "Achievements", body)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
