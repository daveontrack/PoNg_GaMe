# 🏓 Pong Championship

A modern arcade Pong game built with **Python**, **PyOpenGL**, **GLUT**, and **Pygame**.
It includes AI, tournaments, achievements, power-ups, replays, audio, SQLite stats, and a web dashboard.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![OpenGL](https://img.shields.io/badge/OpenGL-GLUT-green)
![Pygame](https://img.shields.io/badge/Pygame-mixer-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📸 Screenshot

![Pong Championship gameplay](assets/screenshot.png)

---

## ✨ Features

- 🎮 **Classic Pong** with smooth gameplay
- 🤖 **AI opponent** (Easy / Medium / Hard)
- 👥 **Two-player mode**
- 🏆 **Tournaments** (4 / 8 / 16 players)
- 🏅 **Achievements** with in-game notifications
- ⚡ **Power-ups** (Speed, Slow, Paddle Expand, Paddle Shrink, Score Bonus)
- 🔁 **Match replays** with pause, restart, and speed control
- 🎵 **Advanced audio** (multiple tracks, mute, volumes)
- 🎨 **Themes** (Neon, Retro, Ice, Fire, Forest, Gold)
- 📊 **SQLite stats** and **Flask dashboard**
- 💾 **Persistent settings** (`settings.json`)

---

## 📦 Installation

```bash
python -m venv venv

# Windows
venv\Scripts\python.exe -m pip install PyOpenGL PyOpenGL_accelerate pygame-ce flask

# Linux / macOS
venv/bin/python -m pip install PyOpenGL PyOpenGL_accelerate pygame-ce flask
```

---

## ▶️ Run the Game

```bash
# Windows
venv\Scripts\python.exe pong1.py

# Linux / macOS
venv/bin/python pong1.py
```

## 📊 Run the Dashboard

```bash
# Windows
venv\Scripts\python.exe db_viewer.py

# Linux / macOS
venv/bin/python db_viewer.py
```

Open: **http://127.0.0.1:5000**

---

## 🎮 Controls

| Action | Keys |
|---|---|
| Menu navigate | Up / Down |
| Select | Enter |
| Back | Backspace |
| Exit | Esc |
| Player 1 move | W / S |
| Player 2 move | Up / Down (or Page Up / Down) |
| Pause | Space or P |
| Restart | R |
| Music toggle | M |
| Music volume | + / - |
| Sound effects toggle | Shift + S |
| Sound volume | [ / ] |

---

## 🗂️ Project Structure

```
gameproject/
├── pong1.py          # Main game
├── database.py       # SQLite layer
├── db_viewer.py      # Flask dashboard
├── assets/           # Audio files and screenshot
├── README.md
└── venv/
```

---

## 🗄️ Database

- File: `pong_game.db` (created automatically)
- Tables: `scores`, `players`, `tournaments`, `tournament_players`, `tournament_matches`, `achievements`, `replays`
- Safe migrations. No duplicate records. Missing/corrupt DB is recreated.

---

## 🤖 AI Opponent

- Mode: **1 Player**
- Difficulties: **Easy**, **Medium**, **Hard**

---

## 🏆 Tournament Mode

1. Open **Tournament** from the main menu.
2. Choose size (4 / 8 / 16).
3. Register player names.
4. Play matches. Winners advance automatically.

---

## 🏅 Achievements

Unlocked automatically for milestones such as:
- First win
- 5 / 10 wins
- Score 10 in a match
- Perfect game
- Comeback victory
- 3-win streak
- AI Master (10 wins vs AI)
- Tournament Champion
- Unbeaten Champion
- Veteran (50 matches)
- Arcade Legend (8 achievements)

---

## ⚡ Power-Ups

- Speed Boost
- Slow Ball
- Paddle Expansion
- Paddle Reduction
- Score Bonus

Settings control: enable/disable, spawn rate, duration, and Classic Mode.

---

## 🔁 Replay System

- Every match is recorded automatically.
- Open **Replays** from the main menu.
- Controls: **Space** pause, **R** restart, **+/-** speed, **Backspace** exit.

---

## 🎵 Audio

- Multiple background tracks with next/previous
- Separate music and SFX volumes
- Mute and pause/play
- Settings persist across restarts

---

## 🎬 In-Game Animations

- Ball trail with fading opacity
- Paddle-hit particles and expanding hit-flash ring
- Screen shake on win
- Confetti on victory
- Animated countdown and game-over screens
- Achievement notification slide-in
- Starfield background and fade transitions
- Floating power-ups and paddle size effects

---

## 📝 Notes

- Replace `assets/background.mp3` with a real MP3 if desired. WAV fallback works.
- Missing or corrupt save files reset to defaults safely.

---

## 📄 License

MIT License. See `LICENSE` file if present.
