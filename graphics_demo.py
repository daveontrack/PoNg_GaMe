# Computer Graphics Demonstrations module
# Uses the same GLUT window/context as pong1.py

import math

# Demo modes
CG_MODES = [
    "Viewing Pipeline",
    "Transformations",
    "Window-to-Viewport",
    "Clipping Algorithms",
    "Projection",
    "3D Objects",
    "Wireframe and Solid",
    "Lighting and Attenuation",
    "Animation and Double Buffering",
]

cg_mode_index = 0
cg_selected = 0

# Transformation demo state
tx, ty = 0.0, 0.0
rotation = 0.0
scale = 1.0

# Camera demo state
cam_x, cam_y, cam_z = 0.0, 0.0, 8.0
look_x, look_y, look_z = 0.0, 0.0, 0.0

# Projection mode: 0 ortho, 1 perspective, 2 oblique-ish (simulated)
proj_mode = 0

# Animation state
anim_angle = 0.0

# Clipping demo
clip_xmin, clip_ymin = -2.0, -1.5
clip_xmax, clip_ymax = 2.0, 1.5
clip_line = ((-3.0, -2.0), (3.0, 2.0))


def cg_next_mode():
    global cg_mode_index
    cg_mode_index = (cg_mode_index + 1) % len(CG_MODES)


def cg_prev_mode():
    global cg_mode_index
    cg_mode_index = (cg_mode_index - 1) % len(CG_MODES)


def update_cg():
    global anim_angle
    anim_angle = (anim_angle + 2.0) % 360.0


def draw_cg_menu():
    # simple text menu drawn by caller using draw_text
    pass