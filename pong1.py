import sys
import os
import atexit
try:
    import graphics_demo as gd
except Exception:
    gd = None
import random
import json
import datetime
import math
try:
    import database
    DB_AVAILABLE = True
except Exception:
    database = None
    DB_AVAILABLE = False

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

WIDTH = 800
HEIGHT = 600
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
BALL_SIZE = 16
FRAME_DELAY = 20
WINNING_SCORE = 5

PLAYER1_NAME = "Player 1"
PLAYER2_NAME = "Player 2"

left_x = 30
left_y = 250
right_x = 755
right_y = 250
ball_x = 400
ball_y = 300
ball_dx = 2
ball_dy = 1
player1_score = 0
player2_score = 0
game_state = "menu"
winner = ""
keys = set()
special_keys = set()

difficulty = "Medium"
ball_speed_mult = 1.0
ball_speed_increment = 0.25
ball_speed_cap = 6.0
PADDLE_SPEED = 8
players_mode = "2 Players"

menu_items = ["Start Game", "Mode: 2 Players", "Instructions", "Settings", "Audio", "Leaderboard", "Match History", "Player Stats", "Tournament", "Achievements", "Replays", "Computer Graphics Demos", "Exit"]
menu_selected = 0
settings_items = ["Music Volume", "Sound Effects", "Difficulty", "Winning Score", "Players", "Theme", "Obstacles", "Power-ups", "Power-Up Spawn", "Effect Duration", "Classic Mode", "Music", "Back"]
settings_selected = 0
pause_items = ["Resume", "Main Menu"]
pause_selected = 0
history_items = []
history_scroll = 0

transition_state = "none"
transition_alpha = 0.0
pending_state = None
TRANSITION_SPEED = 0.12
anim_time = 0

stars = []

def init_stars():
    global stars
    stars = [(random.randrange(WIDTH), random.randrange(HEIGHT), random.uniform(0.5, 2.0)) for _ in range(70)]

def update_stars():
    global stars
    new = []
    for x, y, s in stars:
        y -= s
        if y < 0:
            y = HEIGHT
            x = random.randrange(WIDTH)
        new.append((x, y, s))
    stars = new

def draw_stars():
    glColor3f(0.25, 0.25, 0.55)
    glPointSize(2)
    glBegin(GL_POINTS)
    for x, y, s in stars:
        glVertex2f(x, y)
    glEnd()
    glPointSize(1)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
HIGH_SCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
STATS_FILE = os.path.join(BASE_DIR, "stats.json")
MATCH_HISTORY_FILE = os.path.join(BASE_DIR, "match_history.txt")

music_volume = 0.30
sound_volume = 0.70
music_enabled = True
sound_enabled = True
mixer_initialized = False
music_loaded = False
paddle_hit_sound = None
wall_hit_sound = None
score_sound = None
victory_sound = None
countdown_beep_sound = None

high_score = 0
new_high_score = False

total_matches = 0
p1_wins = 0
p2_wins = 0

name_entry_target = 1
name_buffer = ""

ball_trail = []
particles = []
shake_timer = 0
shake_amp = 0
countdown_timer = 0
countdown_value = 0
match_saved = False
# Replay
replay_frames = []
replay_recording = False
replay_data = None
replay_index = 0
replay_playing = False
replay_speed = 1.0
replay_list = []
replay_selected = 0
# Achievements
p1_max_deficit = 0
p2_max_deficit = 0
achievement_queue = []
achievement_notify_timer = 0
achievement_notify_text = ""
# Achievements
ACHIEVEMENT_DESC = {
    "first_win": "Win your first match.",
    "five_wins": "Win 5 matches.",
    "ten_wins": "Win 10 matches.",
    "high_scorer": "Score 10 in a match.",
    "tournament_champ": "Win a tournament.",
    "ai_beater_hard": "Beat AI on Hard.",
    "perfect_game": "Win without opponent scoring.",
    "comeback": "Win after being 3 behind.",
    "win_streak_3": "Win 3 in a row.",
    "ai_master": "Win 10 vs AI.",
    "unbeaten_champ": "Win tournament unbeaten.",
    "veteran": "Complete 50 matches.",
    "arcade_legend": "Unlock 8 achievements.",
}
ACHIEVEMENTS = {
    "first_win": "First Victory",
    "five_wins": "5 Wins",
    "ten_wins": "10 Wins",
    "high_scorer": "Score 10 in a Match",
    "tournament_champ": "Tournament Champion",
    "ai_beater_hard": "Beat AI on Hard",
    "perfect_game": "Perfect Game",
    "comeback": "Comeback Victory",
    "win_streak_3": "Winning Streak",
    "ai_master": "AI Master",
    "unbeaten_champ": "Unbeaten Champion",
    "veteran": "Veteran Player",
    "arcade_legend": "Arcade Legend",
}
# Tournament
tournament_id = None
tournament_size = 4
tournament_players = []
tournament_round = 1
tournament_matches = []
tournament_match_index = 0
tournament_champion = None
tournament_register_index = 0
tournament_name = "Tournament"
in_tournament_match = False
tournament_current_match = None
# Themes
THEMES = {
    "Neon": {"P1": (0.0, 1.0, 0.5), "P2": (1.0, 0.2, 0.8), "AI": (1.0, 0.6, 0.0), "BALL": (1.0, 1.0, 1.0), "BG": (0.02, 0.02, 0.08)},
    "Retro": {"P1": (0.0, 1.0, 0.0), "P2": (1.0, 1.0, 0.0), "AI": (1.0, 0.5, 0.0), "BALL": (1.0, 1.0, 1.0), "BG": (0.05, 0.02, 0.05)},
    "Ice": {"P1": (0.4, 0.8, 1.0), "P2": (0.8, 0.9, 1.0), "AI": (0.6, 0.7, 1.0), "BALL": (1.0, 1.0, 1.0), "BG": (0.02, 0.05, 0.12)},
    "Fire": {"P1": (1.0, 0.4, 0.0), "P2": (1.0, 0.2, 0.0), "AI": (1.0, 0.8, 0.0), "BALL": (1.0, 1.0, 0.6), "BG": (0.10, 0.02, 0.02)},
    "Forest": {"P1": (0.2, 0.8, 0.3), "P2": (0.6, 0.9, 0.4), "AI": (0.4, 0.7, 0.2), "BALL": (0.9, 1.0, 0.9), "BG": (0.02, 0.08, 0.04)},
    "Gold": {"P1": (1.0, 0.85, 0.2), "P2": (1.0, 0.7, 0.1), "AI": (0.9, 0.6, 0.0), "BALL": (1.0, 1.0, 0.8), "BG": (0.08, 0.06, 0.02)},
}
current_theme = "Neon"
# Power-ups
powerup_active = False
powerup_type = ""
powerup_x = 0.0
powerup_y = 0.0
powerup_timer = 0
powerup_effect = ""
powerup_effect_timer = 0
left_paddle_height = PADDLE_HEIGHT
right_paddle_height = PADDLE_HEIGHT
left_paddle_timer = 0
right_paddle_timer = 0
left_shrink_timer = 0
right_shrink_timer = 0
obstacles_enabled = True
powerups_enabled = True
powerup_spawn_freq = 0.25
powerup_effect_duration = 250
classic_mode = False
# extra sounds
powerup_sound = None
obstacle_sound = None
menu_nav_sound = None
lose_sound = None
achievement_sound = None
# Music tracks
music_tracks = ["background.wav", "track2.wav", "track3.wav"]
current_track_index = 0
music_paused = False
muted = False
audio_items = ["Music Volume", "Sound Effects Volume", "Mute", "Pause Music", "Track", "Back"]
audio_selected = 0

def initialize_audio():
    global mixer_initialized, music_loaded
    global paddle_hit_sound, wall_hit_sound, score_sound, victory_sound, countdown_beep_sound, powerup_sound, obstacle_sound, menu_nav_sound, lose_sound, achievement_sound
    if not PYGAME_AVAILABLE:
        return
    try:
        pygame.mixer.init()
        mixer_initialized = True
    except Exception:
        mixer_initialized = False
        return
    def load_sound(filename):
        path = os.path.join(ASSETS_DIR, filename)
        if not os.path.isfile(path):
            return None
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(sound_volume)
            return sound
        except Exception:
            return None
    paddle_hit_sound = load_sound("paddle_hit.wav")
    wall_hit_sound = load_sound("wall_hit.wav")
    score_sound = load_sound("score.wav")
    victory_sound = load_sound("victory.wav")
    countdown_beep_sound = load_sound("countdown_beep.wav")
    powerup_sound = load_sound("powerup.wav")
    obstacle_sound = load_sound("obstacle_hit.wav")
    menu_nav_sound = load_sound("menu_nav.wav")
    lose_sound = load_sound("lose.wav")
    achievement_sound = load_sound("achievement.wav")
    global music_loaded, current_track_index
    current_track_index = current_track_index % len(music_tracks)
    track = music_tracks[current_track_index]
    path = os.path.join(ASSETS_DIR, track)
    if not os.path.isfile(path) and track == "background.wav":
        # try mp3 first
        mp3 = os.path.join(ASSETS_DIR, "background.mp3")
        if os.path.isfile(mp3):
            path = mp3
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(0.0 if muted else music_volume)
        music_loaded = True
        if music_enabled and not muted and not music_paused:
            pygame.mixer.music.play(-1)
    except Exception:
        music_loaded = False

def toggle_mute():
    global muted
    muted = not muted
    try:
        if muted:
            pygame.mixer.music.set_volume(0.0)
        else:
            pygame.mixer.music.set_volume(music_volume)
    except Exception:
        pass

def next_track():
    global current_track_index
    current_track_index = (current_track_index + 1) % len(music_tracks)
    restart_music()

def prev_track():
    global current_track_index
    current_track_index = (current_track_index - 1) % len(music_tracks)
    restart_music()

def toggle_pause_music():
    global music_paused
    music_paused = not music_paused
    try:
        if music_paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()
    except Exception:
        pass

def restart_music():
    global music_loaded
    if not PYGAME_AVAILABLE:
        return
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    track = music_tracks[current_track_index]
    path = os.path.join(ASSETS_DIR, track)
    if not os.path.isfile(path) and track == "background.wav":
        mp3 = os.path.join(ASSETS_DIR, "background.mp3")
        if os.path.isfile(mp3):
            path = mp3
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(0.0 if muted else music_volume)
        music_loaded = True
        if music_enabled and not muted and not music_paused:
            pygame.mixer.music.play(-1)
    except Exception:
        music_loaded = False

def play_menu_nav():
    play_sound(menu_nav_sound)

def cleanup_audio():
    if not mixer_initialized:
        return
    try:
        pygame.mixer.music.stop()
        pygame.mixer.quit()
    except Exception:
        pass

def toggle_music():
    global music_enabled
    if not music_loaded:
        return
    music_enabled = not music_enabled
    try:
        if music_enabled:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play(-1)
        else:
            pygame.mixer.music.pause()
    except Exception:
        pass

def change_music_volume(delta):
    global music_volume
    music_volume = max(0.0, min(1.0, music_volume + delta))
    if mixer_initialized and music_loaded:
        try:
            pygame.mixer.music.set_volume(0.0 if muted else music_volume)
        except Exception:
            pass

def apply_theme(name):
    global current_theme, NEON_GREEN, NEON_MAGENTA, NEON_ORANGE, NEON_YELLOW, NEON_CYAN, NEON_BLUE
    if name not in THEMES:
        name = "Neon"
    current_theme = name
    t = THEMES[name]
    NEON_GREEN = t["P1"]
    NEON_MAGENTA = t["P2"]
    NEON_ORANGE = t["AI"]
    NEON_YELLOW = t["BALL"]
    NEON_CYAN = t["BALL"]
    NEON_BLUE = t["BALL"]

def toggle_sound_effects():
    global sound_enabled
    sound_enabled = not sound_enabled

def change_sound_volume(delta):
    global sound_volume
    sound_volume = max(0.0, min(1.0, sound_volume + delta))
    for s in (paddle_hit_sound, wall_hit_sound, score_sound, victory_sound, countdown_beep_sound):
        if s is not None:
            try:
                s.set_volume(sound_volume)
            except Exception:
                pass

def play_sound(sound):
    if not sound_enabled or not mixer_initialized or sound is None:
        return
    try:
        sound.play()
    except Exception:
        pass

def play_hit_sound():
    play_sound(paddle_hit_sound)

def play_powerup_sound():
    play_sound(powerup_sound)

def play_obstacle_sound():
    play_sound(obstacle_sound)

def play_wall_sound():
    play_sound(wall_hit_sound)

def play_score_sound():
    play_sound(score_sound)

def play_victory_sound():
    play_sound(victory_sound)

atexit.register(cleanup_audio)

def apply_difficulty():
    global ball_speed_mult, ball_speed_increment, ball_speed_cap, PADDLE_SPEED
    if difficulty == "Easy":
        ball_speed_mult = 0.8
        ball_speed_increment = 0.2
        ball_speed_cap = 5.0
        PADDLE_SPEED = 10
    elif difficulty == "Hard":
        ball_speed_mult = 1.5
        ball_speed_increment = 0.35
        ball_speed_cap = 7.5
        PADDLE_SPEED = 6
    else:
        ball_speed_mult = 1.0
        ball_speed_increment = 0.25
        ball_speed_cap = 6.0
        PADDLE_SPEED = 8

def start_tournament_registration():
    global tournament_id, tournament_players, tournament_register_index, name_buffer, in_tournament_match
    tournament_players = []
    tournament_register_index = 0
    name_buffer = ""
    if DB_AVAILABLE:
        try:
            tournament_id = database.create_tournament(tournament_name, tournament_size)
        except Exception:
            tournament_id = None
    request_state_change("tournament_register")
    glutPostRedisplay()

def confirm_tournament_player():
    global tournament_register_index, name_buffer, tournament_players
    name = name_buffer.strip() or ("Player " + str(tournament_register_index + 1))
    tournament_players.append(name)
    if DB_AVAILABLE and tournament_id is not None:
        try:
            database.add_tournament_player(tournament_id, name, tournament_register_index + 1)
        except Exception:
            pass
    name_buffer = ""
    tournament_register_index += 1
    if tournament_register_index >= tournament_size:
        # generate first round pairs
        pairs = []
        for i in range(0, tournament_size, 2):
            pairs.append((tournament_players[i], tournament_players[i+1]))
        if DB_AVAILABLE and tournament_id is not None:
            try:
                database.create_tournament_matches(tournament_id, pairs, 1)
            except Exception:
                pass
        tournament_matches = []
        for p1, p2 in pairs:
            tournament_matches.append({"player1": p1, "player2": p2, "winner": None})
        tournament_round = 1
        tournament_match_index = 0
        request_state_change("tournament_bracket")
    glutPostRedisplay()

def start_next_tournament_match():
    global PLAYER1_NAME, PLAYER2_NAME, in_tournament_match, tournament_current_match
    matches = database.get_tournament_matches(tournament_id, tournament_round) if (DB_AVAILABLE and tournament_id) else tournament_matches
    # find next unplayed
    next_m = None
    for m in matches:
        if not m["winner"]:
            next_m = m
            break
    if next_m is None:
        # round complete; generate next round
        winners = [m["winner"] for m in matches if m["winner"]]
        if len(winners) <= 1:
            # tournament over
            global tournament_champion
            tournament_champion = winners[0] if winners else None
            if DB_AVAILABLE and tournament_champion:
                try:
                    database.unlock_achievement(tournament_champion, "tournament_champ")
                    database.unlock_achievement(tournament_champion, "unbeaten_champ")
                    achievement_queue.append(ACHIEVEMENTS["tournament_champ"])
                    play_sound(achievement_sound)
                except Exception:
                    pass
            if DB_AVAILABLE and tournament_id is not None:
                try:
                    database.update_tournament_status(tournament_id, "completed", tournament_champion)
                except Exception:
                    pass
            request_state_change("tournament_result")
            glutPostRedisplay()
            return
        pairs = []
        for i in range(0, len(winners), 2):
            if i+1 < len(winners):
                pairs.append((winners[i], winners[i+1]))
        if DB_AVAILABLE and tournament_id is not None:
            try:
                database.create_tournament_matches(tournament_id, pairs, tournament_round + 1)
            except Exception:
                pass
        tournament_round += 1
        tournament_match_index = 0
        request_state_change("tournament_bracket")
        glutPostRedisplay()
        return
    tournament_current_match = next_m
    PLAYER1_NAME = next_m["player1"]
    PLAYER2_NAME = next_m["player2"]
    in_tournament_match = True
    reset_game_variables()
    reset_game()
    request_state_change("playing")
    glutPostRedisplay()

def reset_game_variables():
    global left_y, right_y, ball_x, ball_y, ball_dx, ball_dy
    global player1_score, player2_score, winner, new_high_score
    global ball_trail, particles
    apply_difficulty()
    left_y = 250
    right_y = 250
    ball_x = WIDTH / 2
    ball_y = HEIGHT / 2
    ball_dx = 2 * ball_speed_mult
    ball_dy = 1 * ball_speed_mult
    player1_score = 0
    player2_score = 0
    winner = ""
    new_high_score = False
    ball_trail = []
    particles = []
    global countdown_timer, countdown_value, match_saved
    global powerup_active, powerup_type, powerup_x, powerup_y, powerup_timer
    global powerup_effect, powerup_effect_timer
    global p1_max_deficit, p2_max_deficit, replay_frames
    countdown_timer = 0
    countdown_value = 0
    match_saved = False
    p1_max_deficit = 0
    p2_max_deficit = 0
    replay_frames = []
    powerup_active = False
    powerup_type = ""
    powerup_timer = 0
    powerup_effect = ""
    powerup_effect_timer = 0
    left_paddle_height = PADDLE_HEIGHT
    right_paddle_height = PADDLE_HEIGHT
    left_paddle_timer = 0
    right_paddle_timer = 0
    left_shrink_timer = 0
    right_shrink_timer = 0

def reset_game():
    global game_state
    reset_game_variables()
    game_state = "playing"

def reset_ball(direction):
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x = WIDTH / 2
    ball_y = HEIGHT / 2
    ball_dx = 2 * direction * ball_speed_mult
    ball_dy = 1 * ball_speed_mult

def request_state_change(new_state):
    global transition_state, pending_state, transition_alpha
    if transition_state != "none":
        return
    if new_state == game_state:
        return
    pending_state = new_state
    transition_state = "out"
    transition_alpha = 0.0

def start_game_from_menu():
    global name_entry_target, name_buffer
    name_entry_target = 1
    name_buffer = PLAYER1_NAME if False else ""
    name_buffer = ""
    request_state_change("name_entry")

def spawn_particles(x, y, color, count=14):
    for _ in range(count):
        ang = random.uniform(0, math.pi * 2)
        spd = random.uniform(80, 260)
        particles.append({
            "x": x, "y": y,
            "vx": math.cos(ang) * spd / 60.0,
            "vy": math.sin(ang) * spd / 60.0,
            "life": random.uniform(0.3, 0.7),
            "color": color,
        })

def spawn_powerup(x, y):
    global powerup_active, powerup_type, powerup_x, powerup_y, powerup_timer
    powerup_active = True
    powerup_type = random.choice(["FAST", "SLOW", "PADDLE_EXPAND", "PADDLE_SHRINK", "SCORE_BONUS"])
    powerup_x = x
    powerup_y = y
    powerup_timer = 300

def apply_powerup(ptype, side):
    global ball_dx, ball_dy, powerup_effect, powerup_effect_timer
    global left_paddle_height, right_paddle_height, left_paddle_timer, right_paddle_timer, left_shrink_timer, right_shrink_timer
    powerup_effect = ptype
    powerup_effect_timer = powerup_effect_duration
    if ptype == "FAST":
        ball_dx *= 1.3
        ball_dy *= 1.3
    elif ptype == "SLOW":
        ball_dx *= 0.7
        ball_dy *= 0.7
    elif ptype == "PADDLE_EXPAND":
        if side == "left":
            left_paddle_height = int(PADDLE_HEIGHT * 1.5)
            left_paddle_timer = powerup_effect_duration
        else:
            right_paddle_height = int(PADDLE_HEIGHT * 1.5)
            right_paddle_timer = powerup_effect_duration
    elif ptype == "PADDLE_SHRINK":
        opp = "right" if side == "left" else "left"
        if opp == "left":
            left_paddle_height = int(PADDLE_HEIGHT * 0.6)
            left_shrink_timer = powerup_effect_duration
        else:
            right_paddle_height = int(PADDLE_HEIGHT * 0.6)
            right_shrink_timer = powerup_effect_duration
    elif ptype == "SCORE_BONUS":
        global player1_score, player2_score, game_state, winner
        if side == "left":
            player1_score += 1
        else:
            player2_score += 1
        play_score_sound()
        # check win
        if player1_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = PLAYER1_NAME
            play_victory_sound()
            on_game_over()
        elif player2_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = PLAYER2_NAME
            play_victory_sound()
            on_game_over()
        else:
            reset_ball(1 if side == "left" else -1)
            ball_trail.clear()
            game_state = "countdown"
            global countdown_timer, countdown_value
            countdown_timer = 90
            countdown_value = 3

def spawn_confetti():
    for _ in range(60):
        particles.append({
            "x": random.randrange(WIDTH),
            "y": HEIGHT + random.randrange(50),
            "vx": random.uniform(-1.5, 1.5),
            "vy": random.uniform(-4, -1),
            "life": random.uniform(1.0, 2.0),
            "color": random.choice([(1,1,0),(0,1,1),(1,0,1),(0,1,0.4),(1,0.5,0)]),
        })

def draw_rectangle(x, y, width, height):
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()

def draw_text(x, y, text):
    glRasterPos2f(x, y)
    for character in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(character))

def draw_text_big(x, y, text):
    glRasterPos2f(x, y)
    for character in text:
        glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(character))

def text_width(text, big=False):
    total = 0
    for ch in text:
        if big:
            total += glutBitmapWidth(GLUT_BITMAP_TIMES_ROMAN_24, ord(ch))
        else:
            total += glutBitmapWidth(GLUT_BITMAP_HELVETICA_18, ord(ch))
    return total

def draw_text_centered(y, text, big=False):
    w = text_width(text, big)
    x = (WIDTH - w) / 2
    if big:
        draw_text_big(x, y, text)
    else:
        draw_text(x, y, text)

def draw_volume_bar(x, y, width, height, value, color):
    glColor3f(0.15, 0.15, 0.2)
    draw_rectangle(x, y, width, height)
    glColor3f(*color)
    draw_rectangle(x, y, width * value, height)
    glColor3f(0.6, 0.6, 0.7)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()

NEON_CYAN = (0.0, 1.0, 1.0)
NEON_MAGENTA = (1.0, 0.0, 1.0)
NEON_GREEN = (0.0, 1.0, 0.4)
NEON_YELLOW = (1.0, 1.0, 0.0)
NEON_ORANGE = (1.0, 0.5, 0.0)
WHITE = (1.0, 1.0, 1.0)
GRAY = (0.5, 0.5, 0.6)
DARK = (0.05, 0.05, 0.12)

def draw_main_menu():
    glColor3f(*NEON_CYAN)
    draw_text_centered(520, "PONG CHAMPIONSHIP", big=True)
    glColor3f(0.0, 0.6, 0.6)
    draw_text_centered(518, "PONG CHAMPIONSHIP", big=True)
    glColor3f(*NEON_MAGENTA)
    draw_text_centered(485, "Arcade Edition")
    glColor3f(*NEON_YELLOW)
    draw_text_centered(455, "High Score: " + str(high_score))
    glColor3f(*GRAY)
    draw_text_centered(425, "Matches: " + str(total_matches) + "   P1 Wins: " + str(p1_wins) + "   P2 Wins: " + str(p2_wins))
    y = 360
    for i, item in enumerate(menu_items):
        if i == menu_selected:
            glColor3f(*NEON_YELLOW)
            prefix = "> "
        else:
            glColor3f(*GRAY)
            prefix = "  "
        draw_text_centered(y, prefix + item)
        y -= 40
    glColor3f(*GRAY)

def draw_instructions():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "INSTRUCTIONS", big=True)
    lines = [
        ("Player 1 (Left): W = up, S = down", NEON_GREEN),
        ("Player 2 (Right): Up/Down arrows (or AI in 1P mode)", NEON_GREEN),
        ("", WHITE),
        ("Score a point when the ball passes the opponent's paddle.", WHITE),
        ("First to " + str(WINNING_SCORE) + " points wins the match.", WHITE),
        ("", WHITE),
        ("Press SPACE or P to pause/resume during play.", NEON_YELLOW),
        ("Press R to restart from menu, paused, or game over.", NEON_YELLOW),
        ("Press M to toggle music, +/- to change music volume.", NEON_YELLOW),
        ("Press [ and ] to change sound-effect volume.", NEON_YELLOW),
        ("Press Shift+S to toggle sound effects.", NEON_YELLOW),
        ("After each point: 3-2-1 countdown, then play resumes.", NEON_YELLOW),
        ("", WHITE),
        ("Difficulty changes ball speed and paddle speed.", GRAY),
        ("Settings are saved to settings.json.", GRAY),
    ]
    y = 500
    for text, color in lines:
        glColor3f(*color)
        draw_text_centered(y, text)
        y -= 28
    glColor3f(*GRAY)
    draw_text_centered(50, "Backspace or Enter: back to menu")

def draw_settings():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "SETTINGS", big=True)
    values = [
        str(int(music_volume * 100)) + "%",
        "ON" if sound_enabled else "OFF",
        difficulty,
        str(WINNING_SCORE),
        players_mode,
        current_theme,
        "ON" if obstacles_enabled else "OFF",
        "ON" if powerups_enabled else "OFF",
        ["Low", "Medium", "High"][ [0.1, 0.25, 0.5].index(powerup_spawn_freq) if powerup_spawn_freq in (0.1, 0.25, 0.5) else 1],
        ["Short", "Medium", "Long"][ [150, 250, 400].index(powerup_effect_duration) if powerup_effect_duration in (150, 250, 400) else 1],
        "ON" if classic_mode else "OFF",
        "ON" if music_enabled else "OFF",
    ]
    y = 470
    for i, item in enumerate(settings_items):
        if i == settings_selected:
            glColor3f(*NEON_YELLOW)
            prefix = "> "
        else:
            glColor3f(*GRAY)
            prefix = "  "
        label = prefix + item
        if i < len(values):
            label = label + ":  " + values[i]
        draw_text_centered(y, label)
        y -= 38
    draw_volume_bar(260, 432, 280, 16, music_volume, NEON_CYAN)
    glColor3f(*GRAY)
    draw_text_centered(120, "Up/Down: select   Left/Right: change value")
    draw_text_centered(95, "Enter: toggle   Backspace: back")

def draw_cg_menu():
    if gd is None:
        glColor3f(*GRAY)
        draw_text_centered(300, "graphics_demo module not available")
        return
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "COMPUTER GRAPHICS DEMOS", big=True)
    y = 500
    for i, m in enumerate(gd.CG_MODES):
        if i == gd.cg_selected:
            glColor3f(*NEON_YELLOW)
            prefix = "> "
        else:
            glColor3f(*GRAY)
            prefix = "  "
        draw_text(40, y, prefix + str(i+1) + ". " + m)
        y -= 30
    glColor3f(*GRAY)
    draw_text_centered(120, "Up/Down: select   Enter: open   Backspace: back")

def draw_cg_demo():
    if gd is None:
        glColor3f(*GRAY)
        draw_text_centered(300, "graphics_demo module not available")
        return
    mode = gd.CG_MODES[gd.cg_mode_index]
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, mode.upper(), big=True)
    glColor3f(*GRAY)
    draw_text_centered(520, "Left/Right: change mode   Backspace: back")
    # Window-to-Viewport demo
    if mode == "Window-to-Viewport":
        glViewport(0, 0, WIDTH//2, HEIGHT)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(-4, 4, -4, 4, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glColor3f(*NEON_GREEN)
        glutWireCube(2.0)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glViewport(WIDTH//2, 0, WIDTH//2, HEIGHT)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(-4, 4, -4, 4, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glColor3f(*NEON_ORANGE)
        glutWireSphere(1.5, 16, 16)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glViewport(0, 0, WIDTH, HEIGHT)
        glColor3f(*GRAY)
        draw_text(40, 120, "glViewport splits the display region")
    # 2D transformations demo
    if mode == "Transformations":
        glPushMatrix()
        glTranslatef(WIDTH/2 + gd.tx, HEIGHT/2 + gd.ty, 0)
        glRotatef(gd.rotation, 0, 0, 1)
        glScalef(gd.scale, gd.scale, 1)
        glColor3f(*NEON_GREEN)
        glBegin(GL_QUADS)
        glVertex2f(-40, -40); glVertex2f(40, -40); glVertex2f(40, 40); glVertex2f(-40, 40)
        glEnd()
        glPopMatrix()
        glColor3f(*GRAY)
        draw_text_centered(120, "Arrows: translate  R: rotate  +/-: scale")
    elif mode == "Viewing Pipeline":
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluPerspective(45, WIDTH/float(HEIGHT), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        gluLookAt(gd.cam_x, gd.cam_y, gd.cam_z, gd.look_x, gd.look_y, gd.look_z, 0, 1, 0)
        glRotatef(gd.anim_angle, 0, 1, 0)
        glColor3f(*NEON_GREEN)
        glutWireTeapot(1.5)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glColor3f(*NEON_GREEN)
        draw_text(40, 480, "Modelview / Projection / Viewport")
        draw_text(40, 450, "Camera: gluLookAt")
        draw_text(40, 420, "Pos: " + str(round(gd.cam_x,1)) + "," + str(round(gd.cam_y,1)) + "," + str(round(gd.cam_z,1)))
        glColor3f(*GRAY)
        draw_text(40, 120, "Arrows: move camera  W/S: zoom")
    elif mode == "Clipping Algorithms":
        xmin, ymin, xmax, ymax = gd.clip_xmin, gd.clip_ymin, gd.clip_xmax, gd.clip_ymax
        # clip window
        glColor3f(*NEON_YELLOW)
        glBegin(GL_LINE_LOOP)
        glVertex2f(WIDTH/2 + xmin*50, HEIGHT/2 + ymin*50)
        glVertex2f(WIDTH/2 + xmax*50, HEIGHT/2 + ymin*50)
        glVertex2f(WIDTH/2 + xmax*50, HEIGHT/2 + ymax*50)
        glVertex2f(WIDTH/2 + xmin*50, HEIGHT/2 + ymax*50)
        glEnd()
        # original line
        glColor3f(*NEON_MAGENTA)
        glBegin(GL_LINES)
        glVertex2f(WIDTH/2 + gd.clip_line[0][0]*50, HEIGHT/2 + gd.clip_line[0][1]*50)
        glVertex2f(WIDTH/2 + gd.clip_line[1][0]*50, HEIGHT/2 + gd.clip_line[1][1]*50)
        glEnd()
        # clipped line
        res = gd.cohen_sutherland_clip(gd.clip_line[0], gd.clip_line[1], xmin, ymin, xmax, ymax)
        if res:
            glColor3f(*NEON_GREEN)
            glBegin(GL_LINES)
            glVertex2f(WIDTH/2 + res[0][0]*50, HEIGHT/2 + res[0][1]*50)
            glVertex2f(WIDTH/2 + res[1][0]*50, HEIGHT/2 + res[1][1]*50)
            glEnd()
        # region codes
        c1 = gd.region_code(gd.clip_line[0][0], gd.clip_line[0][1], xmin, ymin, xmax, ymax)
        c2 = gd.region_code(gd.clip_line[1][0], gd.clip_line[1][1], xmin, ymin, xmax, ymax)
        glColor3f(*GRAY)
        draw_text(40, 120, "Region code P1: " + str(c1) + "  P2: " + str(c2))
        draw_text(40, 95, "Cohen-Sutherland: accept/reject/clip")
    elif mode == "Projection":
        glColor3f(*NEON_GREEN)
        draw_text(40, 480, "0: Orthographic  1: Perspective  2: Oblique (simulated)")
        draw_text(40, 450, "Current: " + str(gd.proj_mode))
        # 3D view
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        if gd.proj_mode == 1:
            gluPerspective(45, WIDTH/float(HEIGHT), 0.1, 100.0)
        elif gd.proj_mode == 2:
            glFrustum(-2, 2, -2, 2, 1, 100)
        else:
            glOrtho(-4, 4, -4, 4, 0.1, 100)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glTranslatef(0, 0, -6)
        glRotatef(gd.anim_angle, 1, 1, 0)
        glColor3f(*NEON_ORANGE)
        glutWireCube(2.0)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    elif mode in ("3D Objects", "Wireframe and Solid", "Lighting and Attenuation"):
        # switch to 3D perspective
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluPerspective(45, WIDTH/float(HEIGHT), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glTranslatef(0, 0, -6)
        glRotatef(gd.anim_angle, 1, 1, 0)
        if mode == "Lighting and Attenuation" and gd.light_enabled:
            glEnable(GL_LIGHTING)
            glEnable(GL_LIGHT0)
            glEnable(GL_COLOR_MATERIAL)
            glLightfv(GL_LIGHT0, GL_POSITION, (1, 1, 2, 0))
        if gd.render_mode == "wire":
            glutWireCube(2.0)
            glutWireSphere(1.2, 16, 16)
        else:
            glutSolidCube(2.0)
            glutSolidSphere(1.2, 16, 16)
        glDisable(GL_LIGHTING)
        glDisable(GL_LIGHT0)
        glDisable(GL_COLOR_MATERIAL)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glColor3f(*NEON_GREEN)
        draw_text(40, 480, "Objects: Cube, Sphere (octahedron/dodecahedron/icosahedron available)")
        draw_text(40, 450, "Rendering: " + gd.render_mode)
        draw_text(40, 420, "Lighting: " + ("ON" if gd.light_enabled else "OFF"))
        glColor3f(*GRAY)
        draw_text(40, 120, "T: toggle wire/solid  L: toggle lighting")
    elif mode == "Animation and Double Buffering":
        glPushMatrix()
        glTranslatef(WIDTH/2, HEIGHT/2, 0)
        glRotatef(gd.anim_angle, 0, 0, 1)
        glColor3f(*NEON_MAGENTA)
        glBegin(GL_TRIANGLES)
        glVertex2f(0, 60); glVertex2f(-50, -40); glVertex2f(50, -40)
        glEnd()
        glPopMatrix()
        glColor3f(*GRAY)
        draw_text(40, 120, "Double buffering via GLUT_DOUBLE and glutSwapBuffers")
    else:
        glColor3f(*GRAY)
        draw_text_centered(300, "Demo coming soon")

def draw_name_entry():
    glColor3f(*NEON_CYAN)
    draw_text_centered(500, "ENTER PLAYER NAMES", big=True)
    glColor3f(*NEON_GREEN)
    label1 = "Player 1: " + (name_buffer if name_entry_target == 1 else (PLAYER1_NAME if PLAYER1_NAME else ""))
    if name_entry_target == 1:
        label1 = "Player 1: " + name_buffer + "_"
    draw_text_centered(420, label1)
    glColor3f(*NEON_MAGENTA)
    label2 = "Player 2: " + (name_buffer if name_entry_target == 2 else (PLAYER2_NAME if PLAYER2_NAME else ""))
    if name_entry_target == 2:
        label2 = "Player 2: " + name_buffer + "_"
    draw_text_centered(360, label2)
    glColor3f(*GRAY)
    draw_text_centered(260, "Type name, Enter to confirm, Backspace to delete")
    draw_text_centered(230, "Max 16 characters")
    draw_text_centered(120, "Esc: cancel to menu")

def draw_history():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "MATCH HISTORY", big=True)
    if DB_AVAILABLE:
        try:
            rows = database.get_match_history(15)
        except Exception:
            rows = []
    else:
        rows = []
    y = 500
    for r in rows:
        glColor3f(*WHITE)
        line = "{} {}-{} {} | {} | {}".format(r["p1_name"], r["p1_score"], r["p2_score"], r["p2_name"], r["winner"], r["date"][:16])
        draw_text(20, y, line[:100])
        y -= 24
    if not rows:
        # fallback to file
        lines = read_match_history_lines()
        start = max(0, len(lines) - 12 - history_scroll)
        end = len(lines) - history_scroll
        for line in lines[start:end]:
            glColor3f(*WHITE)
            draw_text(40, y, line[:95])
            y -= 26
        if not lines:
            glColor3f(*GRAY)
            draw_text_centered(400, "No matches recorded yet.")
    glColor3f(*GRAY)
    draw_text_centered(60, "Up/Down: scroll   Backspace/Enter: back")

def draw_leaderboard():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "LEADERBOARD", big=True)
    glColor3f(*NEON_YELLOW)
    draw_text(60, 520, "Rank")
    draw_text(140, 520, "Player")
    draw_text(360, 520, "High Score")
    draw_text(520, 520, "Difficulty")
    if DB_AVAILABLE:
        try:
            rows = database.get_top_scores(10)
        except Exception:
            rows = []
    else:
        rows = []
    y = 490
    for i, r in enumerate(rows, start=1):
        glColor3f(*WHITE)
        draw_text(60, y, str(i))
        draw_text(140, y, str(r["name"])[:18])
        draw_text(360, y, str(r["score"]))
        draw_text(520, y, str(r["difficulty"]))
        y -= 30
    if not rows:
        glColor3f(*GRAY)
        draw_text_centered(400, "No scores yet. Play a match!")
    glColor3f(*GRAY)
    draw_text_centered(60, "Backspace/Enter: back")

def draw_player_stats():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "PLAYER STATISTICS", big=True)
    glColor3f(*NEON_YELLOW)
    draw_text(40, 520, "Player")
    draw_text(200, 520, "Matches")
    draw_text(300, 520, "Wins")
    draw_text(380, 520, "Losses")
    draw_text(470, 520, "Win %")
    draw_text(560, 520, "High Score")
    if DB_AVAILABLE:
        try:
            rows = database.get_all_player_stats()
        except Exception:
            rows = []
    else:
        rows = []
    y = 490
    for r in rows:
        glColor3f(*WHITE)
        draw_text(40, y, str(r["name"])[:14])
        draw_text(200, y, str(r["matches"]))
        draw_text(300, y, str(r["wins"]))
        draw_text(380, y, str(r["losses"]))
        draw_text(470, y, "{:.1f}".format(r["win_pct"]))
        draw_text(560, y, str(r["highest"]))
        y -= 28
    if not rows:
        glColor3f(*GRAY)
        draw_text_centered(400, "No player stats yet. Play a match!")
    glColor3f(*GRAY)
    draw_text_centered(60, "Backspace/Enter: back")

def load_replay_list():
    global replay_list, replay_selected
    if DB_AVAILABLE:
        try:
            replay_list = database.get_replays(50)
        except Exception:
            replay_list = []
    else:
        replay_list = []
    replay_selected = 0

def draw_replay_menu():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "REPLAY HISTORY", big=True)
    if not replay_list:
        glColor3f(*GRAY)
        draw_text_centered(400, "No replays yet. Play a match!")
    else:
        y = 500
        for i, r in enumerate(replay_list[:12]):
            if i == replay_selected:
                glColor3f(*NEON_YELLOW)
                prefix = "> "
            else:
                glColor3f(*GRAY)
                prefix = "  "
            label = prefix + r["player1"] + " " + str(r["score1"]) + " - " + str(r["score2"]) + " " + r["player2"] + " (" + r["difficulty"] + ") " + r["date"]
            draw_text(40, y, label[:95])
            y -= 30
    glColor3f(*GRAY)
    draw_text_centered(120, "Up/Down: select   Enter: play   Backspace: back")

def start_replay(rid):
    global replay_data, replay_index, replay_playing, replay_speed
    if not DB_AVAILABLE:
        return
    try:
        replay_data = database.get_replay(rid)
    except Exception:
        replay_data = None
    if replay_data:
        replay_index = 0
        replay_playing = True
        replay_speed = 1.0
        request_state_change("replay")

def draw_replay():
    global replay_index
    if not replay_data or not replay_data.get("frames"):
        glColor3f(*GRAY)
        draw_text_centered(300, "No replay data")
        return
    frames = replay_data["frames"]
    if replay_index >= len(frames):
        replay_index = len(frames) - 1
    f = frames[replay_index]
    # draw field
    draw_center_line()
    # paddles
    glColor3f(*NEON_GREEN)
    draw_rectangle(30, f[2], PADDLE_WIDTH, PADDLE_HEIGHT)
    glColor3f(*NEON_ORANGE)
    draw_rectangle(WIDTH - 30 - PADDLE_WIDTH, f[3], PADDLE_WIDTH, PADDLE_HEIGHT)
    # ball
    glColor3f(*NEON_YELLOW)
    draw_circle(f[0], f[1], 10)
    # scores
    glColor3f(*NEON_GREEN)
    draw_text(60, HEIGHT - 40, replay_data["player1"] + " " + str(f[4]))
    glColor3f(*NEON_ORANGE)
    draw_text(WIDTH - 200, HEIGHT - 40, replay_data["player2"] + " " + str(f[5]))
    glColor3f(*GRAY)
    draw_text_centered(60, "Space: pause  R: restart  +/-: speed  Backspace: exit   Speed: " + str(replay_speed) + "x")
    if not replay_playing:
        draw_text_centered(300, "PAUSED")

def draw_audio_settings():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "AUDIO SETTINGS", big=True)
    values = [
        str(int(music_volume * 100)) + "%",
        str(int(sound_volume * 100)) + "%",
        "ON" if not muted else "OFF (muted)",
        "PAUSED" if music_paused else "PLAYING",
        music_tracks[current_track_index],
        "",
    ]
    y = 470
    for i, item in enumerate(audio_items):
        if i == audio_selected:
            glColor3f(*NEON_YELLOW)
            prefix = "> "
        else:
            glColor3f(*GRAY)
            prefix = "  "
        label = prefix + item
        if i < len(values) and values[i] != "":
            label = label + ":  " + values[i]
        draw_text_centered(y, label)
        y -= 38
    glColor3f(*GRAY)
    draw_text_centered(120, "Up/Down: select   Left/Right: change")
    draw_text_centered(95, "Enter: toggle   Backspace: back")

def draw_achievements():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "ACHIEVEMENTS", big=True)
    y = 500
    for pname in (PLAYER1_NAME, PLAYER2_NAME):
        glColor3f(*NEON_YELLOW)
        draw_text(40, y, pname)
        y -= 22
        if DB_AVAILABLE:
            try:
                achs = database.get_player_achievements(pname)
                pstats = database.get_player_statistics(pname)
            except Exception:
                achs = []
                pstats = None
        else:
            achs = []
            pstats = None
        amap = {a["key"]: a["date"] for a in achs}
        for k, v in ACHIEVEMENTS.items():
            if k in amap:
                glColor3f(*NEON_GREEN)
                status = "[X]"
            else:
                glColor3f(*GRAY)
                status = "[ ]"
            draw_text(50, y, status + " " + v)
            y -= 16
            glColor3f(*GRAY)
            draw_text(70, y, ACHIEVEMENT_DESC.get(k, ""))
            y -= 14
            if k in amap:
                draw_text(70, y, "Unlocked: " + amap[k][:10])
                y -= 16
        if pstats:
            glColor3f(*NEON_CYAN)
            draw_text(50, y, "Progress: " + str(len(achs)) + "/" + str(len(ACHIEVEMENTS)) + "  Streak: " + str(pstats["current_streak"]) + "  Best: " + str(pstats["longest_streak"]))
            y -= 20
        y -= 10
    glColor3f(*GRAY)
    draw_text_centered(60, "Backspace/Enter: back")

def draw_tournament_menu():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "TOURNAMENT", big=True)
    glColor3f(*NEON_YELLOW)
    draw_text_centered(480, "Size: " + str(tournament_size))
    glColor3f(*GRAY)
    draw_text_centered(440, "Left/Right: change size (4/8/16)")
    draw_text_centered(400, "Enter: start registration")
    draw_text_centered(360, "Backspace: back")

def draw_tournament_register():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "REGISTER PLAYERS", big=True)
    glColor3f(*NEON_GREEN)
    draw_text_centered(480, "Player " + str(tournament_register_index + 1) + " of " + str(tournament_size))
    glColor3f(*WHITE)
    label = "Name: " + name_buffer + "_"
    draw_text_centered(420, label)
    glColor3f(*GRAY)
    draw_text_centered(360, "Type name, Enter to confirm")
    # show registered
    y = 300
    for i, p in enumerate(tournament_players):
        draw_text_centered(y, str(i+1) + ". " + p)
        y -= 22

def draw_tournament_bracket():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "TOURNAMENT BRACKET", big=True)
    matches = get_tournament_matches(tournament_id, tournament_round) if (DB_AVAILABLE and tournament_id) else tournament_matches
    y = 500
    for m in matches:
        p1 = m["player1"] if isinstance(m, dict) else m["player1"]
        p2 = m["player2"]
        w = m["winner"]
        label = p1 + " vs " + p2
        if w:
            label += "  ->  " + w
        glColor3f(*(NEON_YELLOW if (not w) else GRAY))
        draw_text_centered(y, label)
        y -= 28
    glColor3f(*GRAY)
    draw_text_centered(120, "Enter: play next match   Backspace: menu")

def draw_tournament_result():
    glColor3f(*NEON_CYAN)
    draw_text_centered(560, "TOURNAMENT CHAMPION", big=True)
    glColor3f(*NEON_YELLOW)
    draw_text_centered(420, str(tournament_champion) if tournament_champion else "")
    glColor3f(*GRAY)
    draw_text_centered(320, "Press Enter or Backspace to return to menu")

def read_match_history_lines():
    global history_items
    if not os.path.isfile(MATCH_HISTORY_FILE):
        history_items = []
        return history_items
    try:
        with open(MATCH_HISTORY_FILE, "r") as f:
            history_items = [ln.rstrip("\n") for ln in f.readlines() if ln.strip()]
    except Exception:
        history_items = []
    return history_items

def draw_game_scene():
    # ball trail
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    n = len(ball_trail)
    for i, (tx, ty) in enumerate(ball_trail):
        a = (i + 1) / (n + 1) * 0.5
        glColor4f(1.0, 1.0, 0.4, a)
        draw_rectangle(tx - BALL_SIZE / 2, ty - BALL_SIZE / 2, BALL_SIZE, BALL_SIZE)
    glDisable(GL_BLEND)
    glColor3f(0.4, 0.4, 0.5)
    for y in range(0, HEIGHT, 30):
        draw_rectangle(WIDTH / 2 - 2, y, 4, 15)
    glColor3f(*NEON_GREEN)
    draw_rectangle(left_x, left_y, PADDLE_WIDTH, left_paddle_height)
    if players_mode == "1 Player":
        glColor3f(*NEON_ORANGE)
    else:
        glColor3f(*NEON_MAGENTA)
    draw_rectangle(right_x, right_y, PADDLE_WIDTH, right_paddle_height)
    # Obstacle
    if obstacles_enabled:
        glColor3f(*NEON_YELLOW)
        gap = 140
        mid = HEIGHT / 2.0
        draw_rectangle(WIDTH/2 - 8, 0, 16, mid - gap)
        draw_rectangle(WIDTH/2 - 8, mid + gap, 16, HEIGHT - (mid + gap))
    # Power-up
    if powerup_active:
        colors = {"FAST": (1,0.3,0.3), "SLOW": (0.3,0.6,1), "PADDLE_EXPAND": (0.2,1,0.4), "PADDLE_SHRINK": (1,0.5,0.2), "SCORE_BONUS": (1,1,0)}
        glColor3f(*colors.get(powerup_type, NEON_YELLOW))
        draw_rectangle(powerup_x - 12, powerup_y - 12, 24, 24)
        glColor3f(*DARK)
        draw_text(powerup_x - 6, powerup_y - 4, powerup_type[0])
    glColor3f(*NEON_YELLOW)
    draw_rectangle(ball_x - BALL_SIZE / 2, ball_y - BALL_SIZE / 2, BALL_SIZE, BALL_SIZE)
    # particles
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    for p in particles:
        a = max(0.0, p["life"])
        glColor4f(p["color"][0], p["color"][1], p["color"][2], a)
        draw_rectangle(p["x"] - 2, p["y"] - 2, 4, 4)
    glDisable(GL_BLEND)
    glColor3f(0.1, 0.1, 0.18)
    draw_rectangle(0, HEIGHT - 70, WIDTH, 70)
    glColor3f(*NEON_GREEN)
    draw_text(60, HEIGHT - 28, PLAYER1_NAME)
    draw_text(60, HEIGHT - 52, str(player1_score))
    glColor3f(*NEON_MAGENTA)
    draw_text(WIDTH - 160, HEIGHT - 28, PLAYER2_NAME)
    draw_text(WIDTH - 120, HEIGHT - 52, str(player2_score))
    glColor3f(*GRAY)
    draw_text_centered(HEIGHT - 45, "-")
    if powerup_effect:
        glColor3f(*NEON_YELLOW)
        draw_text_centered(HEIGHT - 60, "Effect: " + powerup_effect)
    glColor3f(*NEON_CYAN)
    draw_text_centered(HEIGHT - 15, "PONG CHAMPIONSHIP")
    if game_state == "playing":
        status = "Status: Playing"
    elif game_state == "paused":
        status = "Status: Paused"
    elif game_state == "gameover":
        status = "Status: Game Over"
    else:
        status = "Status: " + game_state
    glColor3f(*GRAY)
    draw_text(10, 10, status)
    draw_text(150, 20, "P1: W/S     P2: Up/Down or PgUp/PgDn")
    music_status = "ON" if music_enabled else "OFF"
    sound_status = "ON" if sound_enabled else "OFF"
    draw_text(230, 40, "MUSIC: " + music_status + "  VOL: " + str(int(music_volume * 100)) + "%  SFX: " + sound_status)
    draw_text(120, 60, "M: music  +/-: volume  Shift+S: sound effects")

def draw_pause_overlay():
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.55)
    draw_rectangle(0, 0, WIDTH, HEIGHT)
    glDisable(GL_BLEND)
    glColor3f(*NEON_YELLOW)
    draw_text_centered(340, "PAUSED", big=True)
    y = 260
    for i, item in enumerate(pause_items):
        if i == pause_selected:
            glColor3f(*NEON_YELLOW)
            prefix = "> "
        else:
            glColor3f(*GRAY)
            prefix = "  "
        draw_text_centered(y, prefix + item)
        y -= 40
    glColor3f(*GRAY)
    draw_text_centered(150, "SPACE/P: resume   R: restart   Backspace: menu")

def draw_gameover_overlay():
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.6)
    draw_rectangle(0, 0, WIDTH, HEIGHT)
    glDisable(GL_BLEND)
    pulse = 0.7 + 0.3 * math.sin(anim_time * 0.15)
    glColor3f(NEON_ORANGE[0] * pulse, NEON_ORANGE[1] * pulse, NEON_ORANGE[2] * pulse)
    draw_text_centered(360, winner + " WINS!", big=True)
    glColor3f(*WHITE)
    draw_text_centered(300, "Final Score: " + str(player1_score) + " - " + str(player2_score))
    glColor3f(*NEON_YELLOW)
    draw_text_centered(270, "High Score: " + str(high_score))
    if new_high_score:
        glColor3f(*NEON_GREEN)
        draw_text_centered(245, "NEW HIGH SCORE!")
    if winner == PLAYER1_NAME:
        glColor3f(*NEON_GREEN)
        draw_text_centered(215, "Victory!")
    else:
        glColor3f(*NEON_MAGENTA)
        draw_text_centered(215, "Defeat!")
    glColor3f(*GRAY)
    draw_text_centered(170, "R: restart   M: main menu   Backspace: menu")
    draw_text_centered(145, "Esc: exit")

def update(value):
    global left_y, right_y, ball_x, ball_y, ball_dx, ball_dy
    global player1_score, player2_score, game_state, winner
    global countdown_timer, countdown_value
    global powerup_active, powerup_type, powerup_x, powerup_y, powerup_timer
    global powerup_effect, powerup_effect_timer
    global p1_max_deficit, p2_max_deficit
    global achievement_notify_timer, achievement_notify_text, replay_index, replay_playing, replay_data
    global left_paddle_height, right_paddle_height, left_paddle_timer, right_paddle_timer, left_shrink_timer, right_shrink_timer
    global transition_state, transition_alpha, pending_state
    global anim_time, shake_timer
    global ball_trail
    anim_time += 1
    if shake_timer > 0:
        shake_timer -= 1
    if transition_state == "out":
        transition_alpha += TRANSITION_SPEED
        if transition_alpha >= 1.0:
            transition_alpha = 1.0
            if pending_state is not None:
                game_state = pending_state
                pending_state = None
            transition_state = "in"
    elif transition_state == "in":
        transition_alpha -= TRANSITION_SPEED
        if transition_alpha <= 0.0:
            transition_alpha = 0.0
            transition_state = "none"
    update_stars()
    # particles update
    alive = []
    for p in particles:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.05
        p["life"] -= 0.02
        if p["life"] > 0:
            alive.append(p)
    particles[:] = alive

    # track comeback deficits
    d1 = player2_score - player1_score
    if d1 > p1_max_deficit:
        p1_max_deficit = d1
    d2 = player1_score - player2_score
    if d2 > p2_max_deficit:
        p2_max_deficit = d2
    # achievement notification timer
    global achievement_queue
    if achievement_notify_timer <= 0 and achievement_queue:
        achievement_notify_text = achievement_queue.pop(0)
        achievement_notify_timer = 180
    if achievement_notify_timer > 0:
        achievement_notify_timer -= 1
    if game_state == "cg_demo":
        if gd is not None:
            gd.update_cg()
        glutPostRedisplay()
        glutTimerFunc(FRAME_DELAY, update, 0)
        return
    if game_state == "replay":
        global replay_index, replay_playing, replay_data
        if replay_playing and replay_data and replay_data.get("frames"):
            replay_index += replay_speed
            if replay_index >= len(replay_data["frames"]):
                replay_index = len(replay_data["frames"]) - 1
                replay_playing = False
        glutPostRedisplay()
        glutTimerFunc(FRAME_DELAY, update, 0)
        return
    if game_state == "countdown":
        global countdown_timer, countdown_value
        countdown_timer -= 1
        new_val = (countdown_timer // 30) + 1
        if new_val != countdown_value and new_val >= 1:
            countdown_value = new_val
            if countdown_beep_sound is not None:
                play_sound(countdown_beep_sound)
        if countdown_timer <= 0:
            countdown_value = 0
            game_state = "playing"
        glutPostRedisplay()
        glutTimerFunc(FRAME_DELAY, update, 0)
        return
    if game_state != "playing":
        glutPostRedisplay()
        glutTimerFunc(FRAME_DELAY, update, 0)
        return
    if b'w' in keys:
        left_y += PADDLE_SPEED
    if b's' in keys:
        left_y -= PADDLE_SPEED
    # player 2 or AI
    if players_mode == "2 Players":
        if GLUT_KEY_UP in special_keys or GLUT_KEY_PAGE_UP in special_keys:
            right_y += PADDLE_SPEED
        if GLUT_KEY_DOWN in special_keys or GLUT_KEY_PAGE_DOWN in special_keys:
            right_y -= PADDLE_SPEED
    else:
        # AI: track ball with difficulty-based behavior
        if difficulty == "Easy":
            ai_speed = PADDLE_SPEED * 0.45
            deadband = 40
            target_y = ball_y + random.uniform(-30, 30)
        elif difficulty == "Hard":
            ai_speed = PADDLE_SPEED * 1.05
            deadband = 4
            # predict landing at right paddle x
            t = (right_x - ball_x) / (ball_dx if ball_dx != 0 else 1)
            target_y = ball_y + ball_dy * t
            target_y = max(0, min(HEIGHT, target_y))
        else:
            ai_speed = PADDLE_SPEED * 0.75
            deadband = 12
            target_y = ball_y
        center = right_y + PADDLE_HEIGHT / 2
        if center < target_y - deadband:
            right_y += ai_speed
        elif center > target_y + deadband:
            right_y -= ai_speed
    left_y = max(0, min(HEIGHT - left_paddle_height, left_y))
    right_y = max(0, min(HEIGHT - right_paddle_height, right_y))
    ball_x += ball_dx
    ball_y += ball_dy
    ball_trail.append((ball_x, ball_y))
    if len(ball_trail) > 14:
        ball_trail.pop(0)
    radius = BALL_SIZE / 2
    TOP_BOUND = HEIGHT - 70
    if ball_y + radius >= TOP_BOUND:
        ball_y = TOP_BOUND - radius
        ball_dy = -abs(ball_dy)
        play_wall_sound()
    if ball_y - radius <= 0:
        ball_y = radius
        ball_dy = abs(ball_dy)
        play_wall_sound()
    # Obstacle (center wall with gap)
    if obstacles_enabled:
        cx = WIDTH / 2.0
        mid = HEIGHT / 2.0
        gap = 140
        if abs(ball_x - cx) < radius + 10:
            if not (mid - gap < ball_y < mid + gap):
                ball_dx = -ball_dx
                if ball_x < cx:
                    ball_x = cx - radius - 10
                else:
                    ball_x = cx + radius + 10
                play_obstacle_sound()
                spawn_particles(ball_x, ball_y, NEON_YELLOW, 8)
    # Power-up update
    if powerup_active:
        powerup_timer -= 1
        powerup_y += math.sin(powerup_timer * 0.1) * 0.3
        # collection
        for side, (px, py, ph) in (("left", (left_x, left_y, left_paddle_height)), ("right", (right_x, right_y, right_paddle_height))):
            if (powerup_x >= px and powerup_x <= px + PADDLE_WIDTH and
                    powerup_y >= py and powerup_y <= py + ph):
                apply_powerup(powerup_type, side)
                play_powerup_sound()
                spawn_particles(powerup_x, powerup_y, NEON_YELLOW, 14)
                powerup_active = False
                if DB_AVAILABLE:
                    try:
                        pname = PLAYER1_NAME if side == "left" else PLAYER2_NAME
                        database.increment_powerups_collected(pname)
                    except Exception:
                        pass
                break
        if powerup_timer <= 0:
            powerup_active = False
    if powerup_effect_timer > 0:
        powerup_effect_timer -= 1
        if powerup_effect_timer == 0:
            if powerup_effect == "FAST":
                ball_dx /= 1.3
                ball_dy /= 1.3
            elif powerup_effect == "SLOW":
                ball_dx /= 0.7
                ball_dy /= 0.7
            powerup_effect = ""
    # paddle timers
    if left_paddle_timer > 0:
        left_paddle_timer -= 1
        if left_paddle_timer == 0:
            left_paddle_height = PADDLE_HEIGHT
    if right_paddle_timer > 0:
        right_paddle_timer -= 1
        if right_paddle_timer == 0:
            right_paddle_height = PADDLE_HEIGHT
    if left_shrink_timer > 0:
        left_shrink_timer -= 1
        if left_shrink_timer == 0:
            left_paddle_height = PADDLE_HEIGHT
    if right_shrink_timer > 0:
        right_shrink_timer -= 1
        if right_shrink_timer == 0:
            right_paddle_height = PADDLE_HEIGHT
    if (ball_dx < 0 and ball_x - radius <= left_x + PADDLE_WIDTH
            and ball_x + radius >= left_x
            and ball_y + radius >= left_y
            and ball_y - radius <= left_y + left_paddle_height):
        ball_x = left_x + PADDLE_WIDTH + radius
        ball_dx = min(ball_speed_cap, abs(ball_dx) + ball_speed_increment)
        difference = (ball_y - (left_y + PADDLE_HEIGHT / 2)) / (PADDLE_HEIGHT / 2)
        ball_dy = difference * 3
        play_hit_sound()
        spawn_particles(ball_x, ball_y, NEON_GREEN, 12)
        if (not classic_mode) and powerups_enabled and not powerup_active:
            if random.random() < powerup_spawn_freq:
                spawn_powerup(ball_x, ball_y)
    if (ball_dx > 0 and ball_x + radius >= right_x
            and ball_x - radius <= right_x + PADDLE_WIDTH
            and ball_y + radius >= right_y
            and ball_y - radius <= right_y + right_paddle_height):
        ball_x = right_x - radius
        ball_dx = -min(ball_speed_cap, abs(ball_dx) + ball_speed_increment)
        difference = (ball_y - (right_y + PADDLE_HEIGHT / 2)) / (PADDLE_HEIGHT / 2)
        ball_dy = difference * 3
        play_hit_sound()
        spawn_particles(ball_x, ball_y, NEON_MAGENTA, 12)
        if (not classic_mode) and powerups_enabled and not powerup_active:
            if random.random() < powerup_spawn_freq:
                spawn_powerup(ball_x, ball_y)
    if ball_x + radius < 0:
        player2_score += 1
        play_score_sound()
        reset_ball(1)
        ball_trail = []
        if player2_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = PLAYER2_NAME
            play_victory_sound()
            on_game_over()
        else:
            game_state = "countdown"
            countdown_timer = 90
            countdown_value = 3
            if countdown_beep_sound is not None:
                play_sound(countdown_beep_sound)
    if ball_x - radius > WIDTH:
        player1_score += 1
        play_score_sound()
        reset_ball(-1)
        ball_trail = []
        if player1_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = PLAYER1_NAME
            play_victory_sound()
            on_game_over()
        else:
            game_state = "countdown"
            countdown_timer = 90
            countdown_value = 3
            if countdown_beep_sound is not None:
                play_sound(countdown_beep_sound)
    # record replay frame
    global replay_frames
    if game_state == "playing":
        replay_frames.append([round(ball_x, 1), round(ball_y, 1), round(left_y, 1), round(right_y, 1), player1_score, player2_score])
    glutPostRedisplay()
    glutTimerFunc(FRAME_DELAY, update, 0)

def on_game_over():
    global shake_timer, shake_amp, total_matches, p1_wins, p2_wins
    global match_saved, high_score, in_tournament_match, tournament_current_match
    shake_timer = 40
    shake_amp = 10
    spawn_confetti()
    total_matches += 1
    if winner == PLAYER1_NAME:
        p1_wins += 1
    else:
        p2_wins += 1
    save_stats()
    append_match_history()
    update_high_score()
    if not match_saved and DB_AVAILABLE:
        match_saved = True
        vs_ai = (players_mode == "1 Player")
        try:
            # update progress for both players
            database.update_player_progress(PLAYER1_NAME, winner == PLAYER1_NAME, vs_ai and (PLAYER1_NAME == winner))
            database.update_player_progress(PLAYER2_NAME, winner == PLAYER2_NAME, vs_ai and (PLAYER2_NAME == winner))
            # achievements
            unlocked = []
            wstats = database.get_player_statistics(winner)
            lstats = database.get_player_statistics(PLAYER1_NAME if winner == PLAYER2_NAME else PLAYER2_NAME)
            loser = PLAYER2_NAME if winner == PLAYER1_NAME else PLAYER1_NAME
            loser_score = player2_score if winner == PLAYER1_NAME else player1_score
            winner_score = player1_score if winner == PLAYER1_NAME else player2_score
            if wstats:
                if wstats["wins"] >= 1:
                    if database.unlock_achievement(winner, "first_win"):
                        unlocked.append("first_win")
                if wstats["wins"] >= 5:
                    if database.unlock_achievement(winner, "five_wins"):
                        unlocked.append("five_wins")
                if wstats["wins"] >= 10:
                    if database.unlock_achievement(winner, "ten_wins"):
                        unlocked.append("ten_wins")
                if winner_score >= 10:
                    if database.unlock_achievement(winner, "high_scorer"):
                        unlocked.append("high_scorer")
                if loser_score == 0:
                    if database.unlock_achievement(winner, "perfect_game"):
                        unlocked.append("perfect_game")
                # comeback: winner was behind by >=3 at some point
                deficit = p1_max_deficit if winner == PLAYER1_NAME else p2_max_deficit
                if deficit >= 3:
                    if database.unlock_achievement(winner, "comeback"):
                        unlocked.append("comeback")
                # winning streak
                if wstats["current_streak"] >= 3:
                    if database.unlock_achievement(winner, "win_streak_3"):
                        unlocked.append("win_streak_3")
                # ai master
                if vs_ai and wstats["ai_wins"] >= 10:
                    if database.unlock_achievement(winner, "ai_master"):
                        unlocked.append("ai_master")
                if players_mode == "1 Player" and difficulty == "Hard" and winner == PLAYER1_NAME:
                    if database.unlock_achievement(winner, "ai_beater_hard"):
                        unlocked.append("ai_beater_hard")
                # veteran
                if wstats["matches"] >= 50:
                    if database.unlock_achievement(winner, "veteran"):
                        unlocked.append("veteran")
            # tournament
            if in_tournament_match and tournament_champion is None:
                pass
            # arcade legend: unlock 8 achievements
            if wstats:
                cnt = database.get_achievement_count(winner)
                if cnt >= 8:
                    if database.unlock_achievement(winner, "arcade_legend"):
                        unlocked.append("arcade_legend")
            # save replay
            try:
                database.save_replay(PLAYER1_NAME, PLAYER2_NAME, player1_score, player2_score, winner, difficulty, replay_frames)
            except Exception:
                pass
            # play sounds + queue notifications
            if unlocked:
                play_sound(achievement_sound)
                for k in unlocked:
                    achievement_queue.append(ACHIEVEMENTS.get(k, k))
            if winner == PLAYER1_NAME:
                pass
            else:
                if players_mode == "1 Player":
                    play_sound(lose_sound)
        except Exception:
            pass
        if in_tournament_match and tournament_current_match is not None:
            in_tournament_match = False
            mid = tournament_current_match["id"] if isinstance(tournament_current_match, dict) else None
            w = winner
            s1 = player1_score
            s2 = player2_score
            if DB_AVAILABLE and mid is not None:
                try:
                    database.record_tournament_match(mid, w, s1, s2)
                except Exception:
                    pass
            tournament_current_match = None
            # unbeaten champion if tournament completed without loss (champion always unbeaten)
            # check round completion
            request_state_change("tournament_bracket")
        if in_tournament_match and tournament_champion is None:
            pass
        diff = difficulty
        ws = WINNING_SCORE
        # save both players
        r1 = "Win" if winner == PLAYER1_NAME else "Loss"
        r2 = "Win" if winner == PLAYER2_NAME else "Loss"
        try:
            database.save_score(PLAYER1_NAME, player1_score, PLAYER2_NAME, diff, ws, r1)
            database.save_score(PLAYER2_NAME, player2_score, PLAYER1_NAME, diff, ws, r2)
        except Exception:
            pass
        try:
            high_score = database.get_high_score()
        except Exception:
            pass
    if in_tournament_match and tournament_current_match is not None:
        in_tournament_match = False
        mid = tournament_current_match["id"] if isinstance(tournament_current_match, dict) else None
        w = winner
        s1 = player1_score
        s2 = player2_score
        if DB_AVAILABLE and mid is not None:
            try:
                database.record_tournament_match(mid, w, s1, s2)
            except Exception:
                pass
        tournament_current_match = None
        # go to bracket after short delay? immediate
        request_state_change("tournament_bracket")

def update_high_score():
    global high_score, new_high_score
    match_best = max(player1_score, player2_score)
    if match_best > high_score:
        high_score = match_best
        new_high_score = True
        save_high_score()

def load_high_score():
    global high_score
    try:
        if os.path.isfile(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, "r") as f:
                high_score = int(f.read().strip())
    except Exception:
        high_score = 0

def save_high_score():
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            f.write(str(high_score))
    except Exception:
        pass

def load_stats():
    global total_matches, p1_wins, p2_wins
    try:
        if os.path.isfile(STATS_FILE):
            with open(STATS_FILE, "r") as f:
                data = json.load(f)
            total_matches = int(data.get("total_matches", 0))
            p1_wins = int(data.get("p1_wins", 0))
            p2_wins = int(data.get("p2_wins", 0))
    except Exception:
        total_matches = 0
        p1_wins = 0
        p2_wins = 0

def save_stats():
    try:
        with open(STATS_FILE, "w") as f:
            json.dump({"total_matches": total_matches, "p1_wins": p1_wins, "p2_wins": p2_wins}, f)
    except Exception:
        pass

def append_match_history():
    try:
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        line = "{} | {} {} - {} {} | Winner: {}".format(date, PLAYER1_NAME, player1_score, player2_score, PLAYER2_NAME, winner)
        with open(MATCH_HISTORY_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass

def load_settings():
    global difficulty, WINNING_SCORE, music_volume, sound_volume
    global music_enabled, sound_enabled, players_mode
    global obstacles_enabled, powerups_enabled, current_theme
    global current_track_index, muted, music_paused
    global powerup_spawn_freq, powerup_effect_duration, classic_mode
    try:
        if os.path.isfile(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
            difficulty = data.get("difficulty", difficulty)
            WINNING_SCORE = int(data.get("winning_score", WINNING_SCORE))
            music_volume = float(data.get("music_volume", music_volume))
            sound_volume = float(data.get("sound_volume", sound_volume))
            music_enabled = bool(data.get("music_enabled", music_enabled))
            sound_enabled = bool(data.get("sound_enabled", sound_enabled))
            players_mode = data.get("players_mode", players_mode)
            obstacles_enabled = bool(data.get("obstacles_enabled", obstacles_enabled))
            powerups_enabled = bool(data.get("powerups_enabled", powerups_enabled))
            powerup_spawn_freq = float(data.get("powerup_spawn_freq", powerup_spawn_freq))
            powerup_effect_duration = int(data.get("powerup_effect_duration", powerup_effect_duration))
            classic_mode = bool(data.get("classic_mode", classic_mode))
            current_theme = data.get("theme", current_theme)
            apply_theme(current_theme)
            current_track_index = int(data.get("music_track_index", current_track_index))
            muted = bool(data.get("muted", muted))
            music_paused = bool(data.get("music_paused", music_paused))
    except Exception:
        pass

def save_settings():
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump({
                "difficulty": difficulty,
                "winning_score": WINNING_SCORE,
                "music_volume": music_volume,
                "sound_volume": sound_volume,
                "music_enabled": music_enabled,
                "sound_enabled": sound_enabled,
                "players_mode": players_mode,
                "theme": current_theme,
                "obstacles_enabled": obstacles_enabled,
                "powerups_enabled": powerups_enabled,
                "powerup_spawn_freq": powerup_spawn_freq,
                "powerup_effect_duration": powerup_effect_duration,
                "classic_mode": classic_mode,
                "music_track_index": current_track_index,
                "muted": muted,
                "music_paused": music_paused,
            }, f)
    except Exception:
        pass

def keyboard_down(key, x, y):
    global game_state, winner, menu_selected, settings_selected, pause_selected
    global PLAYER1_NAME, PLAYER2_NAME, name_entry_target, name_buffer
    global WINNING_SCORE, players_mode, obstacles_enabled, powerups_enabled, audio_selected, replay_selected, replay_playing, replay_index, replay_speed
    if game_state == "name_entry":
        if key == b'\x1b':
            request_state_change("menu")
            glutPostRedisplay()
            return
        if key == b'\x08':
            name_buffer = name_buffer[:-1]
            glutPostRedisplay()
            return
        if key in (b'\r', b'\n'):
            if name_entry_target == 1:
                if name_buffer.strip():
                    PLAYER1_NAME = name_buffer.strip()
                if players_mode == "1 Player":
                    PLAYER2_NAME = "Computer"
                    name_entry_target = 1
                    name_buffer = ""
                    reset_game_variables()
                    game_state = "playing"
                    glutPostRedisplay()
                    return
                name_entry_target = 2
                name_buffer = ""
                if name_buffer.strip():
                    PLAYER2_NAME = name_buffer.strip()
                reset_game_variables()
                game_state = "playing"
            glutPostRedisplay()
            return
        if len(key) == 1:
            c = key[0]
            if 32 <= c <= 126 and len(name_buffer) < 16:
                name_buffer += chr(c)
                glutPostRedisplay()
            return
        return
    if key == b'\x1b':
        cleanup_audio()
        sys.exit(0)
    if key == b'S':
        toggle_sound_effects()
        save_settings()
        glutPostRedisplay()
        return
    if key == b'M' or key == b'm':
        toggle_music()
        save_settings()
        glutPostRedisplay()
        return
    if key == b'+' or key == b'=':
        change_music_volume(0.1)
        save_settings()
        glutPostRedisplay()
        return
    if key == b'-':
        change_music_volume(-0.1)
        save_settings()
        glutPostRedisplay()
        return
    if key == b'[':
        change_sound_volume(-0.1)
        save_settings()
        glutPostRedisplay()
        return
    if key == b']':
        change_sound_volume(0.1)
        save_settings()
        glutPostRedisplay()
        return
    lowered = key.lower()
    if key == b'\x08':
        if game_state in ("instructions", "settings", "history", "leaderboard", "player_stats", "tournament_menu", "tournament_register", "tournament_bracket", "tournament_result", "achievements", "audio_settings", "replay_menu", "replay", "cg_menu", "cg_demo"):
            request_state_change("menu")
        elif game_state == "paused":
            request_state_change("menu")
        elif game_state == "gameover":
            request_state_change("menu")
        glutPostRedisplay()
        return
    if key in (b'\r', b'\n'):
        if game_state == "menu":
            if menu_selected == 0:
                start_game_from_menu()
            elif menu_selected == 1:
                players_mode = "1 Player" if players_mode == "2 Players" else "2 Players"
                menu_items[1] = "Mode: " + players_mode
                save_settings()
            elif menu_selected == 2:
                request_state_change("instructions")
            elif menu_selected == 3:
                request_state_change("settings")
            elif menu_selected == 4:
                request_state_change("audio_settings")
            elif menu_selected == 5:
                request_state_change("leaderboard")
            elif menu_selected == 6:
                read_match_history_lines()
                request_state_change("history")
            elif menu_selected == 7:
                request_state_change("player_stats")
            elif menu_selected == 8:
                request_state_change("tournament_menu")
            elif menu_selected == 9:
                request_state_change("achievements")
            elif menu_selected == 10:
                load_replay_list()
                request_state_change("replay_menu")
            elif menu_selected == 11:
                request_state_change("cg_menu")
            elif menu_selected == 12:
                cleanup_audio()
                sys.exit(0)
        elif game_state == "instructions":
            request_state_change("menu")
        elif game_state == "settings":
            if settings_selected == 1:
                toggle_sound_effects()
            elif settings_selected == 3:
                scores = [3, 5, 7, 10]
                i = scores.index(WINNING_SCORE) if WINNING_SCORE in scores else 1
                WINNING_SCORE = scores[(i + 1) % len(scores)]
            elif settings_selected == 4:
                players_mode = "1 Player" if players_mode == "2 Players" else "2 Players"
                menu_items[1] = "Mode: " + players_mode
            elif settings_selected == 5:
                themes = list(THEMES.keys())
                i = themes.index(current_theme) if current_theme in themes else 0
                apply_theme(themes[(i + 1) % len(themes)])
            elif settings_selected == 6:
                global obstacles_enabled
                obstacles_enabled = not obstacles_enabled
            elif settings_selected == 7:
                global powerups_enabled
                powerups_enabled = not powerups_enabled
            elif settings_selected == 10:
                global classic_mode
                classic_mode = not classic_mode
                if classic_mode:
                    powerups_enabled = False
            elif settings_selected == 11:
                toggle_music()
            elif settings_selected == 12:
                request_state_change("menu")
            save_settings()
        elif game_state == "history":
            request_state_change("menu")
        elif game_state == "leaderboard":
            request_state_change("menu")
        elif game_state == "player_stats":
            request_state_change("menu")
        elif game_state == "achievements":
            request_state_change("menu")
        elif game_state == "cg_menu":
            if gd is not None and key == b"\r":
                gd.cg_mode_index = gd.cg_selected
                request_state_change("cg_demo")
        elif game_state == "cg_demo":
            if gd is not None:
                if key in (b"r", b"R"):
                    gd.rotation = (gd.rotation + 15) % 360
                elif key in (b"+", b"="):
                    gd.scale = min(3.0, gd.scale + 0.1)
                elif key in (b"-", b"_"):
                    gd.scale = max(0.2, gd.scale - 0.1)
                elif key in (b"a", b"A"):
                    gd.tx -= 10
                elif key in (b"d", b"D"):
                    gd.tx += 10
                elif key in (b"w", b"W"):
                    gd.ty += 10
                elif key in (b"s", b"S"):
                    gd.ty -= 10
                elif key in (b"t", b"T"):
                    gd.render_mode = "wire" if gd.render_mode == "solid" else "solid"
                elif key in (b"l", b"L"):
                    gd.light_enabled = not gd.light_enabled
                elif key in (b"0",):
                    gd.proj_mode = 0
                elif key in (b"1",):
                    gd.proj_mode = 1
                elif key in (b"2",):
                    gd.proj_mode = 2
                elif key in (b"a", b"A"):
                    gd.cam_x -= 0.5
                elif key in (b"d", b"D"):
                    gd.cam_x += 0.5
                elif key in (b"w", b"W"):
                    gd.cam_z -= 0.5
                elif key in (b"s", b"S"):
                    gd.cam_z += 0.5
        elif game_state == "audio_settings":
            global audio_selected
            if audio_selected == 2:
                toggle_mute()
            elif audio_selected == 3:
                toggle_pause_music()
            elif audio_selected == 5:
                request_state_change("menu")
            save_settings()
        elif game_state == "replay_menu":
            if replay_list and key == b"\r":
                start_replay(replay_list[replay_selected]["id"])
        elif game_state == "replay":
            if key == b" ":
                global replay_playing
                replay_playing = not replay_playing
            elif key in (b"r", b"R"):
                global replay_index
                replay_index = 0
                replay_playing = True
            elif key in (b"+", b"="):
                global replay_speed
                replay_speed = min(4.0, replay_speed + 0.25)
            elif key in (b"-", b"_"):
                replay_speed = max(0.25, replay_speed - 0.25)
        elif game_state == "audio_settings":
            request_state_change("menu")
        elif game_state in ("replay_menu", "replay", "cg_menu", "cg_demo"):
            request_state_change("menu")
        elif game_state == "tournament_menu":
            if key in (b'\r', b'\n'):
                start_tournament_registration()
            elif key == b'\x1b':
                request_state_change("menu")
        elif game_state == "tournament_register":
            if key == b'\x08':
                name_buffer = name_buffer[:-1]
            elif key in (b'\r', b'\n'):
                confirm_tournament_player()
            else:
                if len(key) == 1 and key.isalnum() and len(name_buffer) < 16:
                    name_buffer += key.decode("ascii", "ignore")
        elif game_state == "tournament_bracket":
            if key in (b'\r', b'\n'):
                start_next_tournament_match()
            elif key == b'\x1b':
                request_state_change("menu")
        elif game_state == "tournament_result":
            request_state_change("menu")
        elif game_state == "paused":
            if pause_selected == 0:
                game_state = "playing"
            elif pause_selected == 1:
                request_state_change("menu")
        elif game_state == "gameover":
            reset_game()
        glutPostRedisplay()
        return
    if lowered == b' ':
        if game_state == "menu":
            start_game_from_menu()
        elif game_state == "playing":
            game_state = "paused"
        elif game_state == "paused":
            game_state = "playing"
        glutPostRedisplay()
        return
    if lowered == b'p':
        if game_state == "playing":
            game_state = "paused"
        elif game_state == "paused":
            game_state = "playing"
        glutPostRedisplay()
        return
    if lowered == b'r':
        if game_state in ("menu", "paused", "gameover"):
            reset_game()
        glutPostRedisplay()
        return
    if lowered == b'm':
        if game_state == "gameover":
            request_state_change("menu")
            glutPostRedisplay()
            return
    keys.add(lowered)

def keyboard_up(key, x, y):
    keys.discard(key.lower())

def special_down(key, x, y):
    global menu_selected, settings_selected, pause_selected, difficulty, WINNING_SCORE
    global history_scroll, players_mode, obstacles_enabled, powerups_enabled, tournament_size, audio_selected, replay_selected, replay_speed
    if game_state == "menu":
        if key == GLUT_KEY_UP:
            menu_selected = (menu_selected - 1) % len(menu_items)
            play_menu_nav()
        elif key == GLUT_KEY_DOWN:
            menu_selected = (menu_selected + 1) % len(menu_items)
            play_menu_nav()
    elif game_state == "settings":
        if key == GLUT_KEY_UP:
            settings_selected = (settings_selected - 1) % len(settings_items)
        elif key == GLUT_KEY_DOWN:
            settings_selected = (settings_selected + 1) % len(settings_items)
        elif key == GLUT_KEY_LEFT:
            if settings_selected == 0:
                change_music_volume(-0.1)
            elif settings_selected == 2:
                dirs = ["Easy", "Medium", "Hard"]
                i = dirs.index(difficulty)
                i = (i - 1) % 3
                difficulty = dirs[i]
                apply_difficulty()
            elif settings_selected == 3:
                scores = [3, 5, 7, 10]
                i = scores.index(WINNING_SCORE) if WINNING_SCORE in scores else 1
                WINNING_SCORE = scores[(i - 1) % len(scores)]
            elif settings_selected == 4:
                players_mode = "1 Player" if players_mode == "2 Players" else "2 Players"
                menu_items[1] = "Mode: " + players_mode
            elif settings_selected == 5:
                themes = list(THEMES.keys())
                i = themes.index(current_theme) if current_theme in themes else 0
                apply_theme(themes[(i - 1) % len(themes)])
            elif settings_selected == 6:
                obstacles_enabled = not obstacles_enabled
            elif settings_selected == 7:
                powerups_enabled = not powerups_enabled
            elif settings_selected == 8:
                freqs = [0.1, 0.25, 0.5]
                i = freqs.index(powerup_spawn_freq) if powerup_spawn_freq in freqs else 1
                powerup_spawn_freq = freqs[(i - 1) % len(freqs)]
            elif settings_selected == 9:
                durs = [150, 250, 400]
                i = durs.index(powerup_effect_duration) if powerup_effect_duration in durs else 1
                powerup_effect_duration = durs[(i - 1) % len(durs)]
            elif settings_selected == 10:
                classic_mode = not classic_mode
                if classic_mode:
                    powerups_enabled = False
            save_settings()
        elif key == GLUT_KEY_RIGHT:
            if settings_selected == 0:
                change_music_volume(0.1)
            elif settings_selected == 2:
                dirs = ["Easy", "Medium", "Hard"]
                i = dirs.index(difficulty)
                i = (i + 1) % 3
                difficulty = dirs[i]
                apply_difficulty()
            elif settings_selected == 3:
                scores = [3, 5, 7, 10]
                i = scores.index(WINNING_SCORE) if WINNING_SCORE in scores else 1
                WINNING_SCORE = scores[(i + 1) % len(scores)]
            elif settings_selected == 4:
                players_mode = "1 Player" if players_mode == "2 Players" else "2 Players"
                menu_items[1] = "Mode: " + players_mode
            elif settings_selected == 5:
                themes = list(THEMES.keys())
                i = themes.index(current_theme) if current_theme in themes else 0
                apply_theme(themes[(i + 1) % len(themes)])
            elif settings_selected == 6:
                obstacles_enabled = not obstacles_enabled
            elif settings_selected == 7:
                powerups_enabled = not powerups_enabled
            elif settings_selected == 8:
                freqs = [0.1, 0.25, 0.5]
                i = freqs.index(powerup_spawn_freq) if powerup_spawn_freq in freqs else 1
                powerup_spawn_freq = freqs[(i + 1) % len(freqs)]
            elif settings_selected == 9:
                durs = [150, 250, 400]
                i = durs.index(powerup_effect_duration) if powerup_effect_duration in durs else 1
                powerup_effect_duration = durs[(i + 1) % len(durs)]
            elif settings_selected == 10:
                classic_mode = not classic_mode
                if classic_mode:
                    powerups_enabled = False
            save_settings()
    elif game_state == "paused":
        if key == GLUT_KEY_UP:
            pause_selected = (pause_selected - 1) % len(pause_items)
        elif key == GLUT_KEY_DOWN:
            pause_selected = (pause_selected + 1) % len(pause_items)
    elif game_state == "history":
        if key == GLUT_KEY_UP:
            history_scroll = max(0, history_scroll - 1)
        elif key == GLUT_KEY_DOWN:
            history_scroll += 1
    elif game_state == "replay_menu":
        global replay_selected
        if key == GLUT_KEY_UP:
            if replay_list:
                replay_selected = (replay_selected - 1) % len(replay_list)
        elif key == GLUT_KEY_DOWN:
            if replay_list:
                replay_selected = (replay_selected + 1) % len(replay_list)
        elif key == GLUT_KEY_LEFT:
            pass
        elif key == GLUT_KEY_RIGHT:
            pass
    elif game_state == "replay":
        global replay_speed
        if key == GLUT_KEY_LEFT:
            replay_speed = max(0.25, replay_speed - 0.25)
        elif key == GLUT_KEY_RIGHT:
            replay_speed = min(4.0, replay_speed + 0.25)
    elif game_state == "cg_menu":
        if key == GLUT_KEY_UP:
            if gd is not None:
                gd.cg_selected = (gd.cg_selected - 1) % len(gd.CG_MODES)
        elif key == GLUT_KEY_DOWN:
            if gd is not None:
                gd.cg_selected = (gd.cg_selected + 1) % len(gd.CG_MODES)
    elif game_state == "cg_demo":
        if gd is not None:
            if key == GLUT_KEY_LEFT:
                gd.cg_prev_mode()
            elif key == GLUT_KEY_RIGHT:
                gd.cg_next_mode()
            elif key == GLUT_KEY_UP:
                gd.ty += 10
            elif key == GLUT_KEY_DOWN:
                gd.ty -= 10
    elif game_state == "audio_settings":
        global audio_selected
        if key == GLUT_KEY_UP:
            audio_selected = (audio_selected - 1) % len(audio_items)
        elif key == GLUT_KEY_DOWN:
            audio_selected = (audio_selected + 1) % len(audio_items)
        elif key == GLUT_KEY_LEFT:
            if audio_selected == 0:
                change_music_volume(-0.1)
            elif audio_selected == 1:
                change_sound_volume(-0.1)
            elif audio_selected == 4:
                prev_track()
        elif key == GLUT_KEY_RIGHT:
            if audio_selected == 0:
                change_music_volume(0.1)
            elif audio_selected == 1:
                change_sound_volume(0.1)
            elif audio_selected == 4:
                next_track()
    elif game_state == "tournament_menu":
        global tournament_size
        if key == GLUT_KEY_LEFT:
            if tournament_size == 8:
                tournament_size = 4
            elif tournament_size == 16:
                tournament_size = 8
        elif key == GLUT_KEY_RIGHT:
            if tournament_size == 4:
                tournament_size = 8
            elif tournament_size == 8:
                tournament_size = 16
    special_keys.add(key)
    glutPostRedisplay()

def special_up(key, x, y):
    special_keys.discard(key)

def display():
    global shake_timer
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glClearColor(*DARK, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()
    if shake_timer > 0:
        glTranslatef(random.uniform(-shake_amp, shake_amp), random.uniform(-shake_amp, shake_amp), 0)
    if game_state in ("menu", "instructions", "settings", "history", "leaderboard", "player_stats", "name_entry", "tournament_menu", "tournament_register", "tournament_bracket", "tournament_result", "achievements", "audio_settings", "replay_menu", "replay", "cg_menu", "cg_demo"):
        draw_stars()
    if game_state == "menu":
        draw_main_menu()
    elif game_state == "instructions":
        draw_instructions()
    elif game_state == "settings":
        draw_settings()
    elif game_state == "history":
        draw_history()
    elif game_state == "leaderboard":
        draw_leaderboard()
    elif game_state == "player_stats":
        draw_player_stats()
    elif game_state == "tournament_menu":
        draw_tournament_menu()
    elif game_state == "tournament_register":
        draw_tournament_register()
    elif game_state == "tournament_bracket":
        draw_tournament_bracket()
    elif game_state == "tournament_result":
        draw_tournament_result()
    elif game_state == "achievements":
        draw_achievements()
    elif game_state == "audio_settings":
        draw_audio_settings()
    elif game_state == "replay_menu":
        draw_replay_menu()
    elif game_state == "replay":
        draw_replay()
    elif game_state == "cg_menu":
        draw_cg_menu()
    elif game_state == "cg_demo":
        draw_cg_demo()
    elif game_state == "name_entry":
        draw_name_entry()
    else:
        draw_game_scene()
        if game_state == "paused":
            draw_pause_overlay()
        elif game_state == "countdown":
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(0.0, 0.0, 0.0, 0.35)
            draw_rectangle(0, 0, WIDTH, HEIGHT)
            glDisable(GL_BLEND)
            glColor3f(*NEON_YELLOW)
            draw_text_centered(300, str(countdown_value), big=True)
        elif game_state == "gameover":
            draw_gameover_overlay()
    # achievement notification
    if achievement_notify_timer > 0:
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        # slide in
        t = achievement_notify_timer
        yoff = 0
        if t > 150:
            yoff = (180 - t) * 2
        elif t < 30:
            yoff = (30 - t) * 2
        else:
            yoff = 0
        glColor4f(0.1, 0.1, 0.18, 0.9)
        draw_rectangle(WIDTH/2 - 220, HEIGHT - 90 - yoff, 440, 60)
        glColor4f(1.0, 0.85, 0.2, 1.0)
        draw_text(WIDTH/2 - 210, HEIGHT - 60 - yoff, "Achievement Unlocked!")
        glColor4f(1.0, 1.0, 1.0, 1.0)
        draw_text(WIDTH/2 - 210, HEIGHT - 80 - yoff, achievement_notify_text[:40])
        glDisable(GL_BLEND)
    if transition_state != "none":
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0.0, 0.0, 0.0, transition_alpha)
        draw_rectangle(0, 0, WIDTH, HEIGHT)
        glDisable(GL_BLEND)
    glPopMatrix()
    glutSwapBuffers()

def main():
    global players_mode
    load_settings()
    menu_items[1] = "Mode: " + players_mode
    apply_theme(current_theme)
    apply_difficulty()
    if DB_AVAILABLE:
        try:
            database.initialize_database()
            high_score = database.get_high_score()
        except Exception:
            pass
    init_stars()
    initialize_audio()
    load_high_score()
    load_stats()
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_RGB | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"PONG CHAMPIONSHIP")
    glClearColor(*DARK, 1.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WIDTH, 0, HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_DEPTH_TEST)
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard_down)
    glutKeyboardUpFunc(keyboard_up)
    glutSpecialFunc(special_down)
    glutSpecialUpFunc(special_up)
    glutTimerFunc(FRAME_DELAY, update, 0)
    glutMainLoop()

if __name__ == "__main__":
    main()