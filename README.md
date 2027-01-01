# Pong Championship

A Python arcade Pong game built with PyOpenGL, GLUT, and Pygame (mixer), with SQLite score tracking, a professional web dashboard, AI opponent, tournament mode, achievements, themes, and advanced audio.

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

## Run the Game

```bash
# Windows
venv\Scripts\python.exe pong1.py
# Linux/macOS
venv/bin/python pong1.py
```

## Run the Dashboard

```bash
# Windows
venv\Scripts\python.exe db_viewer.py
# Linux/macOS
venv/bin/python db_viewer.py
```

Open http://127.0.0.1:5000

## Controls

- Main menu: Up/Down navigate, Enter select, Backspace back, Esc exit
- Game: W/S move Player 1, Up/Down (or Page Up/Down) move Player 2
- Pause: SPACE or P
- Restart: R (from menu, paused, or game over)
- Music: M toggle, +/- volume, track switching in Audio
- Sound effects: Shift+S toggle, [ and ] volume
- After each point: 3-2-1 countdown before play resumes
- Power-ups may spawn on paddle hits (Fast/Slow ball)
- Obstacles (center wall) toggle in Settings
- Themes selectable in Settings
- Name entry: type name, Enter confirm, Backspace delete
- Settings: Up/Down select, Left/Right change value, Enter toggle
- Audio Settings: Up/Down select, Left/Right change volume/track, Enter toggle
- Match History / Leaderboard / Player Stats / Tournament / Achievements: Backspace/Enter back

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

## Database

- SQLite file `pong_game.db` is created next to `database.py` on first run.
- Tables: `scores`, `players`, `tournaments`, `tournament_players`, `tournament_matches`, `achievements`.
- Each player has a unique ID, name, total matches, wins, losses, win percentage, highest score, AI wins, and streaks.
- Scores are saved automatically when a match ends. Duplicate saves are prevented.
- Schema updates are applied safely without deleting existing records.
- Missing or corrupted database is recreated automatically.

## Dashboard Features

- Overview: total players, total matches, total wins, highest score, recent matches, tournament counts.
- Leaderboard: rankings with sort by wins, highest score, or win percentage, plus search.
- Match History: paginated list with search and difficulty filter.
- Player Statistics: matches, wins, losses, win %, high score.
- Tournaments: list of tournaments, participants, matches, and champions.
- Achievements: list of unlocked achievements by player.
- Charts: matches over time and wins vs losses by player.

## AI Opponent

- Choose 1 Player mode in Settings or the Mode menu item.
- Difficulty Easy, Medium, Hard changes AI speed and accuracy.

## Tournament Mode

- Open Tournament from the main menu.
- Choose size 4, 8, or 16 with Left/Right, then press Enter.
- Register player names one by one.
- The bracket is generated and shown. Press Enter to play the next match.
- Winners advance automatically. The final champion is shown at the end.

## Achievements

- Unlocked automatically based on performance.
- Includes: first win, 5 wins, 10 wins, score 10, perfect game, comeback, 3-win streak, AI master, tournament champion, unbeaten champion, veteran (50 matches), arcade legend (8 achievements).
- Notifications appear in-game with animation.
- View them in-game via the Achievements menu or in the dashboard.

## Audio

- Multiple music tracks with next/previous controls.
- Separate music and sound effects volume.
- Mute/unmute and pause/play.
- Settings persist across restarts.

## Notes

- Replace assets/background.mp3 with a real MP3 for background music. The game falls back to background.wav if MP3 is missing or invalid.
- Missing or corrupted save files are handled gracefully and reset to defaults.
"
## Replay System

- Each completed match is recorded automatically.
- Open "Replays" from the main menu to browse previous matches.
- Select a match and press Enter to watch it.
- Controls during replay: Space pause/resume, R restart, +/- or Left/Right adjust speed, Backspace exit.

## Power-Ups

- Types: Speed Boost, Slow Ball, Paddle Expansion, Paddle Reduction, Score Bonus.
- Settings control enable/disable, spawn frequency, effect duration, and Classic Mode.
- Power-ups collected are tracked per player in the database.

## Computer Graphics Demonstrations

- New main-menu option "Computer Graphics Demos".
- Modes: viewing pipeline, transformations, window-to-viewport, clipping, projection, 3D objects, rendering styles, lighting, animation.
- Controls shown on each demo screen.
