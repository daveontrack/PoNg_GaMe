import sys
import threading
from OpenGL.GL import *
from OpenGL.GLUT import *

try:
    import winsound
except ImportError:
    winsound = None


# =====================================
# 1. GAME SETTINGS
# =====================================

WIDTH = 800
HEIGHT = 600

PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 8

BALL_SIZE = 16

WINNING_SCORE = 5


# =====================================
# 2. PADDLE POSITIONS
# =====================================

# Player 1: Left paddle
left_x = 30
left_y = 250

# Player 2: Right paddle
right_x = 755
right_y = 250


# =====================================
# 3. BALL POSITION AND MOVEMENT
# =====================================

ball_x = WIDTH // 2
ball_y = HEIGHT // 2

# Positive ball_dx means EAST (right)
# Negative ball_dx means WEST (left)

ball_dx = 5
ball_dy = 3


# =====================================
# 4. SCORE
# =====================================

left_score = 0
right_score = 0

# Game state: "menu", "playing", "paused", "gameover"
game_state = "menu"
winner = ""

# Store keyboard inputs
keys = set()
special_keys = set()


# =====================================
# 5. DRAW RECTANGLE
# =====================================

def draw_rectangle(x, y, width, height):

    glBegin(GL_QUADS)

    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)

    glEnd()


# =====================================
# 6. DRAW TEXT
# =====================================

def draw_text(x, y, text):

    glRasterPos2f(x, y)

    for character in text:

        glutBitmapCharacter(
            GLUT_BITMAP_HELVETICA_18,
            ord(character)
        )


# =====================================
# 6B. SCORE SOUND
# =====================================

def play_score_sound(frequency=880):

    if winsound is None:
        return

    def _beep():
        try:
            winsound.Beep(frequency, 100)
        except Exception:
            pass

    threading.Thread(target=_beep, daemon=True).start()


# =====================================
# 7. RESET BALL
# =====================================

def reset_ball(direction):

    global ball_x, ball_y
    global ball_dx, ball_dy

    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2

    # Start moving towards the specified side
    ball_dx = 5 * direction
    ball_dy = 3


# =====================================
# 7B. RESET GAME
# =====================================

def reset_game():

    global left_y, right_y
    global ball_x, ball_y
    global ball_dx, ball_dy
    global left_score, right_score
    global game_state, winner

    left_y = 250
    right_y = 250

    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2

    ball_dx = 5
    ball_dy = 3

    left_score = 0
    right_score = 0

    game_state = "playing"
    winner = ""


# =====================================
# 8. DISPLAY GAME
# =====================================

def display():

    glClear(GL_COLOR_BUFFER_BIT)

    # Draw center line
    glColor3f(0.5, 0.5, 0.5)

    for y in range(0, HEIGHT, 30):

        draw_rectangle(
            WIDTH // 2 - 2,
            y,
            4,
            15
        )

    # Draw left paddle
    glColor3f(1.0, 1.0, 1.0)

    draw_rectangle(
        left_x,
        left_y,
        PADDLE_WIDTH,
        PADDLE_HEIGHT
    )

    # Draw right paddle
    draw_rectangle(
        right_x,
        right_y,
        PADDLE_WIDTH,
        PADDLE_HEIGHT
    )

    # Draw ball
    draw_rectangle(
        ball_x - BALL_SIZE // 2,
        ball_y - BALL_SIZE // 2,
        BALL_SIZE,
        BALL_SIZE
    )

    # Draw scores
    glColor3f(1.0, 1.0, 1.0)

    draw_text(340, 550, str(left_score))
    draw_text(450, 550, str(right_score))

    # Draw game title
    draw_text(340, 580, "PONG GAME")

    # Draw player instructions
    draw_text(180, 20, "PLAYER 1: W / S")
    draw_text(480, 20, "PLAYER 2: UP / DOWN")

    # Draw state messages
    if game_state == "menu":
        draw_text(300, 300, "Press SPACE to start")

    elif game_state == "paused":
        draw_text(330, 300, "PAUSED")
        draw_text(250, 270, "Press P to resume, R to restart")

    elif game_state == "gameover":
        draw_text(300, 320, winner + " wins!")
        draw_text(250, 280, "Press R to restart")

    glutSwapBuffers()


# =====================================
# 9. UPDATE GAME
# =====================================

def update(value):

    global left_y, right_y
    global ball_x, ball_y
    global ball_dx, ball_dy
    global left_score, right_score
    global game_state, winner

    # Stop updates when not playing
    if game_state != "playing":
        glutPostRedisplay()
        glutTimerFunc(16, update, 0)
        return

    # ---------------------------------
    # PLAYER 1 MOVEMENT
    # ---------------------------------

    if b'w' in keys:
        left_y += PADDLE_SPEED

    if b's' in keys:
        left_y -= PADDLE_SPEED

    # ---------------------------------
    # PLAYER 2 MOVEMENT
    # ---------------------------------

    if GLUT_KEY_UP in special_keys:
        right_y += PADDLE_SPEED

    if GLUT_KEY_DOWN in special_keys:
        right_y -= PADDLE_SPEED

    # Keep paddles inside the screen
    left_y = max(
        0,
        min(HEIGHT - PADDLE_HEIGHT, left_y)
    )

    right_y = max(
        0,
        min(HEIGHT - PADDLE_HEIGHT, right_y)
    )

    # ---------------------------------
    # AUTOMATIC BALL MOVEMENT
    # ---------------------------------

    # Update horizontal position
    ball_x += ball_dx

    # Update vertical position
    ball_y += ball_dy

    radius = BALL_SIZE // 2

    # ---------------------------------
    # TOP WALL COLLISION
    # ---------------------------------

    if ball_y + radius >= HEIGHT:

        ball_y = HEIGHT - radius

        ball_dy = -abs(ball_dy)

    # ---------------------------------
    # BOTTOM WALL COLLISION
    # ---------------------------------

    if ball_y - radius <= 0:

        ball_y = radius

        ball_dy = abs(ball_dy)

    # ---------------------------------
    # LEFT PADDLE COLLISION
    # ---------------------------------

    if (
        ball_dx < 0
        and ball_x - radius <= left_x + PADDLE_WIDTH
        and ball_x + radius >= left_x
        and ball_y + radius >= left_y
        and ball_y - radius <= left_y + PADDLE_HEIGHT
    ):

        # Change direction to EAST
        ball_x = left_x + PADDLE_WIDTH + radius

        ball_dx = min(12.0, abs(ball_dx) + 0.5)

        # Change vertical direction based on hit position
        difference = (
            ball_y - (left_y + PADDLE_HEIGHT / 2)
        ) / (PADDLE_HEIGHT / 2)

        ball_dy = difference * 6

    # ---------------------------------
    # RIGHT PADDLE COLLISION
    # ---------------------------------

    if (
        ball_dx > 0
        and ball_x + radius >= right_x
        and ball_x - radius <= right_x + PADDLE_WIDTH
        and ball_y + radius >= right_y
        and ball_y - radius <= right_y + PADDLE_HEIGHT
    ):

        # Change direction to WEST
        ball_x = right_x - radius

        ball_dx = -min(12.0, abs(ball_dx) + 0.5)

        # Change vertical direction based on hit position
        difference = (
            ball_y - (right_y + PADDLE_HEIGHT / 2)
        ) / (PADDLE_HEIGHT / 2)

        ball_dy = difference * 6

    # ---------------------------------
    # PLAYER 2 SCORES
    # ---------------------------------

    if ball_x + radius < 0:

        right_score += 1

        play_score_sound(880)

        # Restart ball towards Player 1
        reset_ball(-1)

        if right_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = "Player 2"

    # ---------------------------------
    # PLAYER 1 SCORES
    # ---------------------------------

    if ball_x - radius > WIDTH:

        left_score += 1

        play_score_sound(660)

        # Restart ball towards Player 2
        reset_ball(1)

        if left_score >= WINNING_SCORE:
            game_state = "gameover"
            winner = "Player 1"

    # Refresh display
    glutPostRedisplay()

    # Repeat game update every 16 milliseconds
    glutTimerFunc(16, update, 0)


# =====================================
# 10. KEYBOARD CONTROLS
# =====================================

def keyboard_down(key, x, y):

    global game_state

    # Press ESC to exit
    if key == b'\x1b':
        sys.exit(0)

    lowered = key.lower()

    if lowered == b' ':
        if game_state == "menu":
            reset_game()
        return

    if lowered == b'p':
        if game_state == "playing":
            game_state = "paused"
        elif game_state == "paused":
            game_state = "playing"
        return

    if lowered == b'r':
        if game_state in ("menu", "paused", "gameover"):
            reset_game()
        return

    keys.add(lowered)


def keyboard_up(key, x, y):

    keys.discard(key.lower())


# Arrow key controls
def special_down(key, x, y):

    special_keys.add(key)


def special_up(key, x, y):

    special_keys.discard(key)


# =====================================
# 11. MAIN FUNCTION
# =====================================

def main():

    glutInit(sys.argv)

    glutInitDisplayMode(
        GLUT_DOUBLE | GLUT_RGB
    )

    glutInitWindowSize(WIDTH, HEIGHT)

    glutInitWindowPosition(100, 100)

    glutCreateWindow(
        b"Python OpenGL - Pong Game"
    )

    # Black background
    glClearColor(0.0, 0.0, 0.0, 1.0)

    # Set 2D coordinate system
    glMatrixMode(GL_PROJECTION)

    glLoadIdentity()

    glOrtho(
        0, WIDTH,
        0, HEIGHT,
        -1, 1
    )

    glMatrixMode(GL_MODELVIEW)

    glLoadIdentity()

    # Register display function
    glutDisplayFunc(display)

    # Register keyboard functions
    glutKeyboardFunc(keyboard_down)
    glutKeyboardUpFunc(keyboard_up)

    # Register arrow keys
    glutSpecialFunc(special_down)
    glutSpecialUpFunc(special_up)

    # Start automatic game movement
    glutTimerFunc(16, update, 0)

    # Start game loop
    glutMainLoop()


# =====================================
# 12. START PROGRAM
# =====================================

if __name__ == "__main__":

    main()
