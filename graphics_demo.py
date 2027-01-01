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
render_mode = "solid"
light_enabled = True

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

def region_code(x, y, xmin, ymin, xmax, ymax):
    code = 0
    if x < xmin:
        code |= 1
    if x > xmax:
        code |= 2
    if y < ymin:
        code |= 4
    if y > ymax:
        code |= 8
    return code


def cohen_sutherland_clip(p1, p2, xmin, ymin, xmax, ymax):
    x1, y1 = p1
    x2, y2 = p2
    code1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
    code2 = region_code(x2, y2, xmin, ymin, xmax, ymax)
    while True:
        if code1 == 0 and code2 == 0:
            return ((x1, y1), (x2, y2))
        if (code1 & code2) != 0:
            return None
        code_out = code1 if code1 != 0 else code2
        if code_out & 8:
            x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
            y = ymax
        elif code_out & 4:
            x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
            y = ymin
        elif code_out & 2:
            y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
            x = xmax
        else:
            y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
            x = xmin
        if code_out == code1:
            x1, y1 = x, y
            code1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
        else:
            x2, y2 = x, y
            code2 = region_code(x2, y2, xmin, ymin, xmax, ymax)
