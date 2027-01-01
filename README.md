# Pong Championship

A Python arcade Pong game built with PyOpenGL, GLUT, and Pygame (mixer), with SQLite score tracking.

## Requirements

- Python 3.x (tested with 3.15)
- Virtual environment with dependencies installed

## Installation

```bash
python -m venv venv
# Windows
venv\Scripts\python.exe -m pip install PyOpenGL PyOpenGL_accelerate pygame-ce flask
# Linux/macOS
venv/bin/python -m pip install PyOpenGL PyOpenGL_accelerate pygame-ce flask
```

## Run

```bash
# Windows
venv\Scripts\python.exe pong1.py
# Linux/macOS
venv/bin/python pong1.py
```

## Controls

- Main menu: Up/Down navigate, Enter select, Backspace back, Esc exit
- Game: W/S move Player 1, Up/Down (or Page Up/Down) move Player 2
- Pause: SPACE or P
- Restart: R (from menu, paused, or game over)
- Music: M toggle, +/- volume
- Sound effects: Shift+S toggle, [ and ] volume
- After each point: 3-2-1 countdown before play resumes
- Power-ups may spawn on paddle hits (Fast/Slow ball)
- Obstacles (center wall) toggle in Settings
- Themes selectable in Settings
- Name entry: type name, Enter confirm, Backspace delete
- Settings: Up/Down select, Left/Right change value, Enter toggle
- Match History / Leaderboard / Player Stats: Up/Down scroll, Backspace/Enter back

## Project Structure

```
gameproject/
  venv/
  pong1.py
  database.py
  db_viewer.py
  pong_game.db   (created automatically)
  assets/
  README.md
```

## Database Viewer

Run the read-only web dashboard:

```bash
venv\Scripts\python.exe db_viewer.py
```

Open http://127.0.0.1:5000

The dashboard shows tables, leaderboard, match history, and player statistics with win percentage.

## Database

- SQLite file `pong_game.db` is created next to `database.py` on first run.
- Tables: `scores`, `players`.
- Each player has a unique ID, name, total matches, wins, losses, win percentage, and highest score.
- Scores are saved automatically when a match ends. Duplicate saves are prevented.
- Schema updates are applied safely without deleting existing records.
- Missing or corrupted database is recreated automatically.

## Player Statistics

- In-game: open Player Stats from the main menu to see all players' matches, wins, losses, win %, and high score.
- Dashboard: the Player Statistics card shows the same data.

## Notes

- Replace assets/background.mp3 with a real MP3 for background music. The game falls back to background.wav if MP3 is missing or invalid.
- Missing or corrupted save files are handled gracefully and reset to defaults.
"