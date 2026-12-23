# Echoes of the Lost Temple - 3D OpenGL action-roguelite
# Controls: WASD move, L-Click slash/parry, R-Click disc, Space dash, T clone, Q swap, C camera, F11/F fullscreen

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import ctypes
import json
import math
import os
import random
import sys
import time
import webbrowser


# window and arena layout
WINDOW_W = 1280
WINDOW_H = 760
FOV_Y = 56.0
ARENA_HALF = 560.0
TILE_SIZE = 80.0
WALL_HEIGHT = 112.0
WALL_THICK = 40.0
PILLAR_RADIUS = 28.0

# player movement and health
PLAYER_RADIUS = 20.0
PLAYER_SPEED = 365.0
DASH_SPEED = 1100.0
DASH_DURATION = 0.20
DASH_COOLDOWN = 0.55
MAX_HP = 6
INVULN_DURATION = 1.1

# 3-hit sword combo tuning
SLASH_COOLDOWNS = (0.21, 0.20, 0.34)
SLASH_RANGES = (118.0, 126.0, 150.0)
SLASH_ARCS = (128.0, 138.0, 160.0)
SLASH_DAMAGES = (25.0, 30.0, 46.0)
SLASH_KNOCKBACK = (200.0, 230.0, 440.0)

# boomerang throwing disc
DISC_SPEED = 760.0
DISC_MAX_DIST = 470.0
DISC_DAMAGE = 26.0
DISC_COOLDOWN = 0.85

# 5-second time clone and swap
CLONE_BUFFER_SEC = 5.0
CLONE_RECORD_STEP = 0.04
REWIND_DURATION = 0.36
CLONE_HOLD_SEC = 1.6
MAX_CLONES = 3
COMBO_WINDOW = 0.75
COMBO_MULTIPLIER = 2.2
SWAP_COOLDOWN = 1.5
SWAP_RADIUS = 115.0
SWAP_DAMAGE = 32.0

# pickups, switches, and trap cycles
CRYSTAL_PICKUP_DIST = 66.0
SWITCH_RADIUS = 56.0
SPIKE_CYCLE = 4.6
SPIKE_HALF = 30.0
LASER_CYCLE = 5.2

# screen states
MODE_TITLE = 0
MODE_PLAY = 1
MODE_PAUSE = 2
MODE_CONTROLS = 3
MODE_CREDITS = 4
MODE_UPGRADE = 5
MODE_GAME_OVER = 6
MODE_VICTORY = 7

CREDITS = (
    'BADRUDDOZA KAIF',
    'AURITRA BOSE',
    'MAKSURATUN NESSA',
)

PORTFOLIO_URL = 'https://bokaif.github.io'

CRYSTAL_COLORS = (
    (0.20, 0.95, 0.84),
    (0.98, 0.82, 0.22),
    (0.90, 0.40, 0.98),
)

THEMES = [
    {
        'name': 'Paharpur Bihar', 'region': 'Naogaon',
        'sky_top': (0.07, 0.05, 0.11), 'sky_bottom': (0.22, 0.11, 0.09), 'abyss': (0.14, 0.06, 0.05),
        'floor_a': (0.52, 0.36, 0.26), 'floor_b': (0.42, 0.29, 0.21), 'inlay': (0.76, 0.58, 0.36),
        'wall': (0.60, 0.33, 0.22), 'trim': (0.80, 0.56, 0.34), 'pillar': (0.66, 0.40, 0.27),
        'accent': (0.98, 0.74, 0.26), 'flame': (1.00, 0.54, 0.12),
    },
    {
        'name': 'Kantanagar Temple', 'region': 'Dinajpur',
        'sky_top': (0.09, 0.05, 0.10), 'sky_bottom': (0.28, 0.13, 0.10), 'abyss': (0.18, 0.07, 0.06),
        'floor_a': (0.50, 0.33, 0.24), 'floor_b': (0.39, 0.25, 0.19), 'inlay': (0.86, 0.52, 0.24),
        'wall': (0.58, 0.26, 0.19), 'trim': (0.86, 0.64, 0.30), 'pillar': (0.68, 0.36, 0.24),
        'accent': (1.00, 0.64, 0.20), 'flame': (1.00, 0.44, 0.14),
    },
    {
        'name': 'Mahasthangarh', 'region': 'Bogra',
        'sky_top': (0.07, 0.04, 0.08), 'sky_bottom': (0.25, 0.08, 0.09), 'abyss': (0.18, 0.05, 0.05),
        'floor_a': (0.36, 0.31, 0.30), 'floor_b': (0.28, 0.24, 0.24), 'inlay': (0.78, 0.32, 0.20),
        'wall': (0.40, 0.31, 0.28), 'trim': (0.72, 0.44, 0.26), 'pillar': (0.46, 0.35, 0.31),
        'accent': (0.98, 0.36, 0.20), 'flame': (1.00, 0.38, 0.12),
    },
    {
        'name': 'Shalban Bihar', 'region': 'Comilla',
        'sky_top': (0.04, 0.06, 0.14), 'sky_bottom': (0.10, 0.16, 0.28), 'abyss': (0.05, 0.09, 0.18),
        'floor_a': (0.32, 0.36, 0.44), 'floor_b': (0.24, 0.28, 0.36), 'inlay': (0.36, 0.82, 0.96),
        'wall': (0.34, 0.37, 0.46), 'trim': (0.58, 0.70, 0.86), 'pillar': (0.42, 0.46, 0.56),
        'accent': (0.32, 0.88, 0.98), 'flame': (0.38, 0.86, 1.00),
    },
]

UPGRADES = [
    {'id': 'strong_sword', 'name': 'STRONG SWORD', 'desc': '+35% SWORD & DISC DAMAGE', 'color': (1.00, 0.58, 0.22)},
    {'id': 'clone_bomb', 'name': 'CLONE BOMB', 'desc': 'CLONES EXPLODE WHEN THEY FADE', 'color': (0.30, 0.90, 0.94)},
    {'id': 'shock_dash', 'name': 'SHOCK DASH', 'desc': 'DASHING THROUGH FOES STUNS THEM', 'color': (0.98, 0.84, 0.30)},
    {'id': 'shield', 'name': 'SHIELD', 'desc': 'BLOCKS 1 HIT ON EVERY FLOOR', 'color': (0.96, 0.78, 0.32)},
]

_quadric = None


def get_quadric():
    global _quadric
    if _quadric is None:
        _quadric = gluNewQuadric()
    return _quadric


# color, angle, and camera projection helpers
def clamp01(value):
    return 0.0 if value < 0.0 else (1.0 if value > 1.0 else value)


def scale_color(color, factor):
    return (clamp01(color[0] * factor), clamp01(color[1] * factor), clamp01(color[2] * factor))


def mix_color(color_a, color_b, t):
    return (
        clamp01(color_a[0] + (color_b[0] - color_a[0]) * t),
        clamp01(color_a[1] + (color_b[1] - color_a[1]) * t),
        clamp01(color_a[2] + (color_b[2] - color_a[2]) * t),
    )


def angle_to(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    return 0.0 if dx * dx + dy * dy < 1e-6 else math.degrees(math.atan2(-dx, dy)) % 360.0


def angle_diff(ang_a, ang_b):
    return (ang_b - ang_a + 180.0) % 360.0 - 180.0


def lerp_angle(ang_a, ang_b, t):
    return (ang_a + angle_diff(ang_a, ang_b) * t) % 360.0


def local_to_world(ox, oy, oz, yaw_deg, lx, ly, lz):
    rad = math.radians(yaw_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return ox + lx * cos_a - ly * sin_a, oy + lx * sin_a + ly * cos_a, oz + lz


# camera forward, right, and up vectors for projection and aiming
def camera_basis(eye, target):
    fx, fy, fz = target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]
    fwd_len = math.sqrt(fx * fx + fy * fy + fz * fz)
    fx, fy, fz = (0.0, 1.0, 0.0) if fwd_len < 1e-6 else (fx / fwd_len, fy / fwd_len, fz / fwd_len)
    rx, ry = fy, -fx
    right_len = math.hypot(rx, ry)
    rx, ry = (1.0, 0.0) if right_len < 1e-6 else (rx / right_len, ry / right_len)
    ux, uy, uz = ry * fz, -rx * fz, rx * fy - ry * fx
    return (fx, fy, fz), (rx, ry, 0.0), (ux, uy, uz)


# project a 3d world point onto 2d screen coordinates for floating hud elements
def project_2d(wx, wy, wz, eye, target, fov, aspect=None):
    fwd, right, up = camera_basis(eye, target)
    dx, dy, dz = wx - eye[0], wy - eye[1], wz - eye[2]
    cam_z = dx * fwd[0] + dy * fwd[1] + dz * fwd[2]
    if cam_z < 8.0:
        return None
    cam_x = dx * right[0] + dy * right[1]
    cam_y = dx * up[0] + dy * up[1] + dz * up[2]
    tan_half = math.tan(math.radians(fov * 0.5))
    view_aspect = aspect if aspect is not None else (WINDOW_W / float(WINDOW_H))
    ndc_x = cam_x / (cam_z * tan_half * view_aspect)
    ndc_y = cam_y / (cam_z * tan_half)
    if abs(ndc_x) > 1.15 or abs(ndc_y) > 1.15:
        return None
    return (ndc_x + 1.0) * 0.5 * WINDOW_W, (ndc_y + 1.0) * 0.5 * WINDOW_H


# floating text popups and 3d particle bursts
def add_popup(game, text, color=(0.95, 0.80, 0.36), x=None, y=None, z=96.0):
    player = game['player']
    game['popups'].append({
        'text': text,
        'color': color,
        'x': player['x'] if x is None else x,
        'y': player['y'] if y is None else y,
        'z': z,
        'life': 0.9,
        'max_life': 0.9,
    })
    if len(game['popups']) > 8:
        game['popups'].pop(0)


def spawn_particles(game, x, y, z, color, count=10, speed=220.0, size=6.0):
    particles = game['particles']
    for _ in range(count):
        if len(particles) >= 75:
            particles.pop(0)
        ang = random.uniform(0.0, math.tau)
        spd = random.uniform(speed * 0.45, speed)
        particles.append({
            'x': x, 'y': y, 'z': z,
            'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd, 'vz': random.uniform(80, 220),
            'size': size, 'yaw': random.uniform(0, 360),
            'life': random.uniform(0.25, 0.52), 'max_life': 0.52, 'color': color,
        })


# software 3d primitives (backface culled and depth sorted)
def draw_flat_quad(x1, y1, x2, y2, z, color):
    glColor3f(color[0], color[1], color[2])
    glVertex3f(x1, y1, z)
    glVertex3f(x2, y1, z)
    glVertex3f(x2, y2, z)
    glVertex3f(x1, y2, z)


def draw_diamond(cx, cy, z, rx, ry, color):
    glColor3f(color[0], color[1], color[2])
    glVertex3f(cx, cy + ry, z)
    glVertex3f(cx + rx, cy, z)
    glVertex3f(cx, cy - ry, z)
    glVertex3f(cx - rx, cy, z)


def draw_ribbon(x1, y1, x2, y2, half_w, z, color):
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        return
    px, py = (-dy / dist) * half_w, (dx / dist) * half_w
    glColor3f(color[0], color[1], color[2])
    glVertex3f(x1 - px, y1 - py, z)
    glVertex3f(x1 + px, y1 + py, z)
    glVertex3f(x2 + px, y2 + py, z)
    glVertex3f(x2 - px, y2 - py, z)


def smooth_path(frames, min_dist=26.0, off_x=0.0, off_y=0.0):
    if len(frames) < 2:
        return []
    pts = [(frames[0]['x'] + off_x, frames[0]['y'] + off_y)]
    for frame in frames[1:]:
        fx, fy = frame['x'] + off_x, frame['y'] + off_y
        if math.hypot(fx - pts[-1][0], fy - pts[-1][1]) >= min_dist:
            pts.append((fx, fy))
    end_pt = (frames[-1]['x'] + off_x, frames[-1]['y'] + off_y)
    if math.hypot(end_pt[0] - pts[-1][0], end_pt[1] - pts[-1][1]) > 8.0:
        pts.append(end_pt)
    if len(pts) < 3:
        return pts

    # smooth sharp corners while keeping endpoints fixed
    for _ in range(2):
        smoothed = [pts[0]]
        for i in range(1, len(pts) - 1):
            smoothed.append((
                pts[i - 1][0] * 0.25 + pts[i][0] * 0.50 + pts[i + 1][0] * 0.25,
                pts[i - 1][1] * 0.25 + pts[i][1] * 0.50 + pts[i + 1][1] * 0.25,
            ))
        smoothed.append(pts[-1])
        pts = smoothed
    return pts


# draw only camera-facing box faces with directional shading
def draw_culled_box(cx, cy, cz, hx, hy, hz, yaw_deg, color, eye, bright=False):
    dx, dy, dz = eye[0] - cx, eye[1] - cy, eye[2] - cz
    r, g, b = color
    shades = (1.12, 1.00, 0.92, 0.90, 0.86, 0.78) if bright else (1.16, 1.00, 0.76, 0.84, 0.66, 0.48)
    rad = math.radians(yaw_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    local_x = dx * cos_a + dy * sin_a
    local_y = -dx * sin_a + dy * cos_a
    hxc, hxs, hyc, hys = hx * cos_a, hx * sin_a, hy * cos_a, hy * sin_a
    p0 = (cx - hxc + hys, cy - hxs - hyc)
    p1 = (cx + hxc + hys, cy + hxs - hyc)
    p2 = (cx + hxc - hys, cy + hxs + hyc)
    p3 = (cx - hxc - hys, cy - hxs + hyc)
    z1, z2 = cz - hz, cz + hz

    if dz > hz:
        glColor3f(clamp01(r * shades[0]), clamp01(g * shades[0]), clamp01(b * shades[0]))
        for pt in (p0, p1, p2, p3):
            glVertex3f(pt[0], pt[1], z2)
    elif dz < -hz:
        glColor3f(clamp01(r * shades[5]), clamp01(g * shades[5]), clamp01(b * shades[5]))
        for pt in (p3, p2, p1, p0):
            glVertex3f(pt[0], pt[1], z1)
    if local_y < -hy:
        glColor3f(clamp01(r * shades[1]), clamp01(g * shades[1]), clamp01(b * shades[1]))
        glVertex3f(p0[0], p0[1], z1); glVertex3f(p1[0], p1[1], z1); glVertex3f(p1[0], p1[1], z2); glVertex3f(p0[0], p0[1], z2)
    elif local_y > hy:
        glColor3f(clamp01(r * shades[2]), clamp01(g * shades[2]), clamp01(b * shades[2]))
        glVertex3f(p2[0], p2[1], z1); glVertex3f(p3[0], p3[1], z1); glVertex3f(p3[0], p3[1], z2); glVertex3f(p2[0], p2[1], z2)
    if local_x < -hx:
        glColor3f(clamp01(r * shades[3]), clamp01(g * shades[3]), clamp01(b * shades[3]))
        glVertex3f(p3[0], p3[1], z1); glVertex3f(p0[0], p0[1], z1); glVertex3f(p0[0], p0[1], z2); glVertex3f(p3[0], p3[1], z2)
    elif local_x > hx:
        glColor3f(clamp01(r * shades[4]), clamp01(g * shades[4]), clamp01(b * shades[4]))
        glVertex3f(p1[0], p1[1], z1); glVertex3f(p2[0], p2[1], z1); glVertex3f(p2[0], p2[1], z2); glVertex3f(p1[0], p1[1], z2)


# draw a faceted diamond crystal with backface culling
def draw_crystal_gem(cx, cy, cz, radius, half_h, spin_deg, color, eye):
    top, bot = (cx, cy, cz + half_h), (cx, cy, cz - half_h)
    ring = [(cx + math.cos(math.radians(spin_deg + k * 90.0)) * radius, cy + math.sin(math.radians(spin_deg + k * 90.0)) * radius, cz) for k in range(4)]
    r, g, b = color
    for k in range(4):
        v1, v2 = ring[k], ring[(k + 1) % 4]
        for pt_a, pt_b, tip, shade in ((v1, v2, top, 1.15 - k * 0.07), (v2, v1, bot, 0.72 - k * 0.05)):
            e1 = (pt_b[0] - pt_a[0], pt_b[1] - pt_a[1], pt_b[2] - pt_a[2])
            e2 = (tip[0] - pt_a[0], tip[1] - pt_a[1], tip[2] - pt_a[2])
            nx = e1[1] * e2[2] - e1[2] * e2[1]
            ny = e1[2] * e2[0] - e1[0] * e2[2]
            nz = e1[0] * e2[1] - e1[1] * e2[0]
            mx = (pt_a[0] + pt_b[0] + tip[0]) / 3.0
            my = (pt_a[1] + pt_b[1] + tip[1]) / 3.0
            mz = (pt_a[2] + pt_b[2] + tip[2]) / 3.0
            if nx * (eye[0] - mx) + ny * (eye[1] - my) + nz * (eye[2] - mz) > 0.0:
                glColor3f(clamp01(r * shade), clamp01(g * shade), clamp01(b * shade))
                glVertex3f(*pt_a); glVertex3f(*pt_b); glVertex3f(*tip); glVertex3f(*tip)


# depth-sorted draw queue (renders far to near without hardware depth testing)
def add_draw_item(draw_queue, eye, fwd, kind, cx, cy, cz, data, bias=0.0):
    depth = (cx - eye[0]) * fwd[0] + (cy - eye[1]) * fwd[1] + (cz - eye[2]) * fwd[2] + bias
    if depth > -150.0:
        draw_queue.append((depth, kind, data))


def render_draw_queue(draw_queue, eye):
    draw_queue.sort(key=lambda item: item[0], reverse=True)
    quad = get_quadric()
    in_quads = False
    for _, kind, data in draw_queue:
        if kind == 0:
            if not in_quads:
                glBegin(GL_QUADS); in_quads = True
            draw_culled_box(*data[:-1], eye, data[-1])
        elif kind == 1:
            if not in_quads:
                glBegin(GL_QUADS); in_quads = True
            draw_crystal_gem(*data, eye)
        elif kind == 2:
            if in_quads:
                glEnd(); in_quads = False
            cx, cy, cz, radius, color = data
            glPushMatrix(); glTranslatef(cx, cy, cz); glColor3f(*color); gluSphere(quad, radius, 8, 8); glPopMatrix()
        elif kind == 3:
            if in_quads:
                glEnd(); in_quads = False
            x1, y1, z1, x2, y2, z2, r1, r2, color = data
            dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist < 1e-3:
                continue
            glPushMatrix(); glTranslatef(x1, y1, z1)
            if abs(dx) < 1e-4 and abs(dy) < 1e-4:
                if dz < 0:
                    glRotatef(180.0, 1.0, 0.0, 0.0)
            else:
                glRotatef(math.degrees(math.acos(max(-1.0, min(1.0, dz / dist)))), -dy, dx, 0.0)
            glColor3f(*color); gluCylinder(quad, r1, r2, dist, 6, 1); glPopMatrix()
    if in_quads:
        glEnd()


# collision resolution and raycasting
def get_solid_boxes(game):
    boxes = list(game['walls'])
    for px, py in game['pillars']:
        boxes.append((px - PILLAR_RADIUS, py - PILLAR_RADIUS, px + PILLAR_RADIUS, py + PILLAR_RADIUS))
    for door in game['vault_doors']:
        if door['open_amt'] < 0.70:
            boxes.append(door['gate'])
    return boxes


def resolve_box(x, y, radius, box):
    x1, y1, x2, y2 = box
    cx, cy = max(x1, min(x, x2)), max(y1, min(y, y2))
    dx, dy = x - cx, y - cy
    dist_sq = dx * dx + dy * dy
    if dist_sq >= radius * radius:
        return x, y
    if dist_sq > 1e-6:
        dist = math.sqrt(dist_sq)
        return x + (dx / dist) * (radius - dist), y + (dy / dist) * (radius - dist)
    left, right, bot, top = abs(x - x1), abs(x2 - x), abs(y - y1), abs(y2 - y)
    nearest = min(left, right, bot, top)
    if nearest == left: return x1 - radius, y
    if nearest == right: return x2 + radius, y
    if nearest == bot: return x, y1 - radius
    return x, y2 + radius


def move_circle(game, x, y, dx, dy, radius, boxes=None):
    if boxes is None:
        boxes = get_solid_boxes(game)
    dist = math.hypot(dx, dy)
    steps = max(1, int(math.ceil(dist / 12.0)))
    step_x, step_y = dx / steps, dy / steps
    limit = ARENA_HALF - radius - 4.0
    nx, ny = x, y
    for _ in range(steps):
        nx = max(-limit, min(limit, nx + step_x))
        ny = max(-limit, min(limit, ny + step_y))
        for _ in range(2):
            for box in boxes:
                nx, ny = resolve_box(nx, ny, radius, box)
            nx = max(-limit, min(limit, nx))
            ny = max(-limit, min(limit, ny))
    return nx, ny


def segment_box_hit(x1, y1, x2, y2, box):
    bx1, by1, bx2, by2 = box
    dx, dy = x2 - x1, y2 - y1
    tmin, tmax = 0.0, 1.0
    for p0, delta, bmin, bmax in ((x1, dx, bx1, bx2), (y1, dy, by1, by2)):
        if abs(delta) < 1e-8:
            if p0 < bmin or p0 > bmax:
                return None
        else:
            t1, t2 = (bmin - p0) / delta, (bmax - p0) / delta
            if t1 > t2:
                t1, t2 = t2, t1
            tmin, tmax = max(tmin, t1), min(tmax, t2)
            if tmin > tmax:
                return None
    return tmin


def has_line_of_sight(x1, y1, x2, y2, boxes):
    for box in boxes:
        hit_t = segment_box_hit(x1, y1, x2, y2, box)
        if hit_t is not None and 0.0 < hit_t < 1.0:
            return False
    return True


def point_segment_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq < 1e-6:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / len_sq))
    return math.hypot(px - (x1 + dx * t), py - (y1 + dy * t))


def cast_ray(ox, oy, dx, dy, boxes, max_dist=1250.0):
    best_t = 1.0
    ex, ey = ox + dx * max_dist, oy + dy * max_dist
    bound = ARENA_HALF - 4.0
    for delta, origin in ((dx, ox), (dy, oy)):
        if abs(delta) > 1e-8:
            for edge in (-bound, bound):
                t = (edge - origin) / (delta * max_dist)
                if 0.002 < t < best_t:
                    best_t = t
    for box in boxes:
        t = segment_box_hit(ox, oy, ex, ey, box)
        if t is not None and 0.002 < t < best_t:
            best_t = t
    return ox + dx * max_dist * best_t, oy + dy * max_dist * best_t


def split_wall_chunks(x1, y1, x2, y2):
    # split long walls into smaller blocks so depth sorting stays clean
    nx = max(1, int(math.ceil((x2 - x1) / 88.0)))
    ny = max(1, int(math.ceil((y2 - y1) / 88.0)))
    dx, dy = (x2 - x1) / nx, (y2 - y1) / ny
    return [(x1 + i * dx, y1 + j * dy, x1 + (i + 1) * dx, y1 + (j + 1) * dy) for i in range(nx) for j in range(ny)]


# floor layout generation (boss arena every 3rd floor, vault + crystals otherwise)
def build_floor(game, floor_num):
    is_boss = (floor_num % 3 == 0)
    theme = THEMES[2] if is_boss else THEMES[(floor_num - 1) % len(THEMES)]
    game['floor'] = floor_num
    game['theme'] = theme
    game['is_boss'] = is_boss

    # outer perimeter walls with north exit gap
    L, wt = ARENA_HALF, WALL_THICK
    walls = [
        (-L, L - wt, -114.0, L), (114.0, L - wt, L, L),
        (-L, -L, -L + wt, -165.0), (-L, 165.0, -L + wt, L),
        (L - wt, -L, L, -165.0), (L - wt, 165.0, L, L),
        (-L, -L, -245.0, -L + wt), (245.0, -L, L, -L + wt),
    ]
    braziers = [(-455.0, -455.0), (455.0, -455.0), (-455.0, 455.0), (455.0, 455.0), (-155.0, L - 78.0), (155.0, L - 78.0)]
    pillars, vault_doors, crystals, spikes = [], [], [], []

    if is_boss:
        # open boss arena with four corner pillars and side spike traps
        pillars = [(-265.0, -200.0), (265.0, -200.0), (-265.0, 210.0), (265.0, 210.0)]
        spikes = [
            {'x': -380.0, 'y': 10.0, 'offset': 0.0, 'height': 0.0, 'warning': False, 'active': False},
            {'x': 380.0, 'y': 10.0, 'offset': 2.3, 'height': 0.0, 'warning': False, 'active': False},
        ]
    else:
        # locked corner crystal vault connected to a floor pressure switch
        side = random.choice((-1, 1))
        vt = 34.0
        vx1, vx2 = (-L + 40.0, -L + 270.0) if side == -1 else (L - 270.0, L - 40.0)
        vy1, vy2 = 220.0, 455.0
        vcx, vcy = (vx1 + vx2) * 0.5, (vy1 + vy2) * 0.5
        walls += [
            (vx1, vy2 - vt, vx2, vy2), (vx1, vy1, vx1 + vt, vy2), (vx2 - vt, vy1, vx2, vy2),
            (vx1, vy1, vcx - 56.0, vy1 + vt), (vcx + 56.0, vy1, vx2, vy1 + vt),
        ]
        gate = (vcx - 56.0, vy1, vcx + 56.0, vy1 + vt)
        switch_x = -side * random.uniform(210.0, 300.0)
        switch_y = random.uniform(-90.0, 80.0)
        vault_doors.append({
            'switch_x': switch_x, 'switch_y': switch_y, 'gate': gate,
            'vault_box': (vx1, vy1, vx2, vy2),
            'unlocked': False, 'pressed': False, 'open_amt': 0.0, 'hold_timer': 0.0,
        })

        # alternate center cover layout between odd and even floors
        if floor_num % 2 == 1:
            pillars = [(-220.0, -140.0), (220.0, -140.0), (-210.0, 120.0), (210.0, 120.0)]
            walls.append((-110.0, -15.0, 110.0, 15.0))
        else:
            pillars = [(0.0, -180.0), (-280.0, 0.0), (280.0, 0.0), (0.0, 210.0)]
            walls.append((-side * 170.0 - 16.0, 160.0, -side * 170.0 + 16.0, 320.0))

        pillars = [(px, py) for px, py in pillars if math.hypot(px - switch_x, py - switch_y) > 105.0 and math.hypot(px - vcx, py - vy1) > 120.0]

        # one crystal inside the locked vault and two in the open arena
        crystal_spots = [
            (vcx, vcy + 12.0),
            (-side * random.uniform(300.0, 385.0), random.uniform(230.0, 355.0)),
            (side * random.uniform(260.0, 365.0), random.uniform(-250.0, -135.0)),
        ]
        solid = list(walls) + [(px - PILLAR_RADIUS, py - PILLAR_RADIUS, px + PILLAR_RADIUS, py + PILLAR_RADIUS) for px, py in pillars]
        for idx, (cx, cy) in enumerate(crystal_spots):
            if idx > 0:
                cx, cy = move_circle({'walls': walls, 'pillars': pillars, 'vault_doors': []}, cx, cy, 0.0, 0.0, 48.0, solid)
            crystals.append({'x': cx, 'y': cy, 'alive': True, 'color': CRYSTAL_COLORS[idx], 'phase': idx * 2.1})

        # floor spike traps placed clear of switches and pillars
        spike_spots = ((-160.0, -290.0), (160.0, -290.0), (-side * 120.0, 130.0))[:min(3, 1 + floor_num)]
        for idx, (spx, spy) in enumerate(spike_spots):
            if math.hypot(spx - switch_x, spy - switch_y) > 98.0 and all(math.hypot(spx - px, spy - py) > 82.0 for px, py in pillars):
                spikes.append({'x': spx, 'y': spy, 'offset': (idx * 1.4) % SPIKE_CYCLE, 'height': 0.0, 'warning': False, 'active': False})

    wall_chunks = []
    for wall in walls:
        wall_chunks.extend(split_wall_chunks(*wall))

    game['walls'] = walls
    game['wall_chunks'] = wall_chunks
    game['pillars'] = pillars
    game['braziers'] = braziers
    game['vault_doors'] = vault_doors
    game['crystals'] = crystals
    game['crystals_collected'] = 0
    game['spikes'] = spikes
    game['portal_open'] = False
    game['portal_amt'] = 0.0
    game['spawn'] = (0.0, -405.0)
    game['fireflies'] = [
        (math.cos(ang) * random.uniform(520, 860), math.sin(ang) * random.uniform(520, 860), random.uniform(0, 300), random.uniform(0, 6.28))
        for ang in [random.uniform(0, math.tau) for _ in range(28)]
    ]


# crystals, upgrades, vault switches, spikes, and north exit portal
def collect_crystal(game, crystal):
    if not crystal['alive']:
        return
    crystal['alive'] = False
    game['crystals_collected'] += 1
    player = game['player']
    healed = player['hp'] < player['max_hp']
    if healed:
        player['hp'] += 1
    player['clone_charges'] = min(float(MAX_CLONES), player['clone_charges'] + 0.65)
    game['score'] += 220
    game['trauma'] = min(1.0, game['trauma'] + 0.25)
    spawn_particles(game, crystal['x'], crystal['y'], 56.0, crystal['color'], 16, 260.0, 7.0)
    add_popup(game, '+1 HP' if healed else f"{game['crystals_collected']}/3", crystal['color'], crystal['x'], crystal['y'], 96.0)


def open_upgrade_screen(game):
    pool = list(UPGRADES)
    random.shuffle(pool)
    game['upgrade_choices'] = pool[:3]
    game['mode'] = MODE_UPGRADE


def pick_upgrade(game, idx, on_next_floor):
    if idx < 0 or idx >= len(game['upgrade_choices']):
        return
    chosen = game['upgrade_choices'][idx]
    game['upgrades'][chosen['id']] = game['upgrades'].get(chosen['id'], 0) + 1
    if chosen['id'] == 'shield':
        game['player']['has_shield'] = True
    game['mode'] = MODE_PLAY
    game['upgrade_choices'] = []
    on_next_floor(game)


def update_world(game, dt, on_portal_enter, on_player_hit, on_enemy_hit):
    player = game['player']
    sim_time = game['sim_time']

    # auto-collect crystals when walking close
    for crystal in game['crystals']:
        if crystal['alive'] and math.hypot(player['x'] - crystal['x'], player['y'] - crystal['y']) <= CRYSTAL_PICKUP_DIST:
            collect_crystal(game, crystal)

    # vault doors open only when player or clone stands on switch (plus interior escape sensor)
    vault_crystal_taken = len(game['crystals']) > 0 and not game['crystals'][0]['alive']
    for door in game['vault_doors']:
        if vault_crystal_taken:
            door['unlocked'] = True
        gx1, gy1, gx2, gy2 = door['gate']
        gcx, gcy = (gx1 + gx2) * 0.5, (gy1 + gy2) * 0.5
        vx1, vy1, vx2, vy2 = door['vault_box']
        inside_exit = vx1 < player['x'] < vx2 and vy1 < player['y'] < vy2 and math.hypot(player['x'] - gcx, player['y'] - gcy) < 120.0
        pressed = door['unlocked'] or inside_exit or math.hypot(player['x'] - door['switch_x'], player['y'] - door['switch_y']) <= SWITCH_RADIUS
        if not pressed:
            for clone in game['clones']:
                if math.hypot(clone['x'] - door['switch_x'], clone['y'] - door['switch_y']) <= SWITCH_RADIUS + 6.0:
                    pressed = True
                    break
        if pressed:
            door['hold_timer'] = 0.4
        elif door['hold_timer'] > 0.0:
            door['hold_timer'] = max(0.0, door['hold_timer'] - dt)
            pressed = door['hold_timer'] > 0.0
        door['pressed'] = pressed
        door['open_amt'] += ((1.0 if pressed else 0.0) - door['open_amt']) * min(1.0, dt * 8.5)
        if not pressed and door['open_amt'] < 0.70:
            player['x'], player['y'] = resolve_box(player['x'], player['y'], PLAYER_RADIUS + 2.0, door['gate'])

    # pop-up floor spikes damage both the player and knocked-back enemies
    for spike in game['spikes']:
        phase = (sim_time + spike['offset']) % SPIKE_CYCLE
        if phase < 2.6:
            spike['warning'], spike['active'], spike['height'] = False, False, 0.0
        elif phase < 3.35:
            spike['warning'], spike['active'], spike['height'] = True, False, 6.0
        else:
            spike['warning'], spike['active'] = False, True
            t_in = phase - 3.35
            if t_in < 0.14:
                spike['height'] = 6.0 + (t_in / 0.14) * 38.0
            elif t_in > 1.05:
                spike['height'] = max(0.0, (1.25 - t_in) / 0.20 * 44.0)
            else:
                spike['height'] = 44.0
        if spike['active'] and spike['height'] > 20.0:
            if player['dash_timer'] <= 0.0 and not game['rewinding']:
                if abs(player['x'] - spike['x']) < SPIKE_HALF and abs(player['y'] - spike['y']) < SPIKE_HALF:
                    on_player_hit(game, 1, spike['x'], spike['y'], 'Hit by Floor Spikes')
            for enemy in game['enemies']:
                if enemy['alive'] and not enemy['is_boss'] and enemy['spike_cd'] <= 0.0:
                    if abs(enemy['x'] - spike['x']) < SPIKE_HALF + 8.0 and abs(enemy['y'] - spike['y']) < SPIKE_HALF + 8.0:
                        enemy['spike_cd'] = 0.9
                        on_enemy_hit(game, enemy, 40.0, 'SPIKE!')

    # open the north exit once all enemies and crystals are cleared
    alive_enemies = sum(1 for enemy in game['enemies'] if enemy['alive'])
    alive_crystals = sum(1 for crystal in game['crystals'] if crystal['alive'])
    if not game['portal_open'] and alive_enemies == 0 and alive_crystals == 0:
        game['portal_open'] = True
        game['intro_timer'], game['intro_max'] = 2.0, 2.0
        game['intro_title'], game['intro_sub'], game['intro_color'] = 'EXIT OPEN', 'GO NORTH', (0.32, 0.88, 0.92)
    if game['portal_open']:
        game['portal_amt'] = min(1.0, game['portal_amt'] + dt * 2.2)
        if game['portal_amt'] > 0.72 and abs(player['x']) < 82.0 and player['y'] > ARENA_HALF - 88.0:
            on_portal_enter(game)


# sky dome, floating arena island, lit floor tiles, and ground indicators
def draw_sky_and_floor(game, eye):
    theme = game['theme']
    elapsed = game['elapsed']
    L = ARENA_HALF
    sky_bot, sky_top, abyss = theme['sky_bottom'], theme['sky_top'], theme['abyss']
    if game['rewinding']:
        sky_bot = mix_color(sky_bot, (0.08, 0.34, 0.42), 0.5)
        abyss = mix_color(abyss, (0.06, 0.22, 0.30), 0.5)
    sky_mid = mix_color(sky_bot, sky_top, 0.48)

    glBegin(GL_QUADS)
    # dusk abyss and octagonal sky backdrop
    draw_flat_quad(-2300.0, -2300.0, 2300.0, 2300.0, -320.0, scale_color(abyss, 0.75))
    draw_diamond(0.0, 0.0, -300.0, 820.0, 820.0, mix_color(abyss, theme['accent'], 0.20))

    sky_radius = 2050.0
    for i in range(8):
        a0, a1 = i * (math.tau / 8.0), (i + 1) * (math.tau / 8.0)
        x0, y0, x1, y1 = math.cos(a0) * sky_radius, math.sin(a0) * sky_radius, math.cos(a1) * sky_radius, math.sin(a1) * sky_radius
        for z0, z1, c0, c1 in ((-320.0, 20.0, abyss, sky_bot), (20.0, 440.0, sky_bot, sky_mid), (440.0, 1240.0, sky_mid, sky_top)):
            glColor3f(*c0); glVertex3f(x0, y0, z0); glVertex3f(x1, y1, z0)
            glColor3f(*c1); glVertex3f(x1, y1, z1); glVertex3f(x0, y0, z1)

    # floating stone island base and trim
    draw_culled_box(0.0, 0.0, -74.0, L + 6.0, L + 6.0, 72.0, 0.0, scale_color(theme['wall'], 0.66), eye)
    draw_culled_box(0.0, 0.0, -5.0, L + 12.0, L + 12.0, 5.0, 0.0, scale_color(theme['trim'], 0.85), eye)

    # tiled floor with baked radial glow from braziers and crystals
    tiles = int(round((L * 2.0) / TILE_SIZE))
    flame_col = theme['flame']
    for ix in range(tiles):
        x1 = -L + ix * TILE_SIZE
        tx = x1 + TILE_SIZE * 0.5
        for iy in range(tiles):
            y1 = -L + iy * TILE_SIZE
            ty = y1 + TILE_SIZE * 0.5
            r, g, b = theme['floor_a'] if (ix + iy) % 2 == 0 else theme['floor_b']
            for bx, by in game['braziers']:
                d2 = (tx - bx) ** 2 + (ty - by) ** 2
                if d2 < 220.0 * 220.0:
                    glow = (1.0 - math.sqrt(d2) / 220.0) * 0.26
                    r += flame_col[0] * glow; g += flame_col[1] * glow; b += flame_col[2] * glow
            for crystal in game['crystals']:
                if crystal['alive']:
                    d2 = (tx - crystal['x']) ** 2 + (ty - crystal['y']) ** 2
                    if d2 < 180.0 * 180.0:
                        glow = (1.0 - math.sqrt(d2) / 180.0) * 0.22
                        r += crystal['color'][0] * glow; g += crystal['color'][1] * glow; b += crystal['color'][2] * glow
            draw_flat_quad(x1 + 1.5, y1 + 1.5, x1 + TILE_SIZE - 1.5, y1 + TILE_SIZE - 1.5, 0.0, (clamp01(r), clamp01(g), clamp01(b)))

    # center courtyard inlay and north runner path
    inlay, dark_stone = theme['inlay'], scale_color(theme['floor_b'], 0.72)
    draw_diamond(0.0, 0.0, 0.6, 165.0, 165.0, dark_stone)
    draw_diamond(0.0, 0.0, 0.7, 138.0, 138.0, scale_color(inlay, 0.70))
    draw_diamond(0.0, 0.0, 0.8, 102.0, 102.0, dark_stone)
    draw_diamond(0.0, 0.0, 0.9, 64.0, 64.0, scale_color(inlay, 0.92))
    draw_flat_quad(-38.0, 145.0, 38.0, L - 18.0, 0.55, dark_stone)

    # vault switch plates and connecting conduits
    for door in game['vault_doors']:
        gx1, gy1, gx2, gy2 = door['gate']
        gcx, gcy = (gx1 + gx2) * 0.5, (gy1 + gy2) * 0.5
        col = (0.98, 0.78, 0.24) if door['pressed'] else (0.48, 0.36, 0.14)
        draw_ribbon(door['switch_x'], door['switch_y'], gcx, door['switch_y'], 5.5, 0.95, col)
        draw_ribbon(gcx, door['switch_y'], gcx, gcy, 5.5, 0.95, col)
        draw_flat_quad(door['switch_x'] - 42.0, door['switch_y'] - 42.0, door['switch_x'] + 42.0, door['switch_y'] + 42.0, 1.0, (0.18, 0.16, 0.18))
        draw_flat_quad(door['switch_x'] - 32.0, door['switch_y'] - 32.0, door['switch_x'] + 32.0, door['switch_y'] + 32.0, 1.2, col)

    # floor spike grates
    for spike in game['spikes']:
        rim = (0.96, 0.22, 0.18) if spike['active'] else ((0.96, 0.58, 0.14) if spike['warning'] else (0.28, 0.25, 0.28))
        draw_flat_quad(spike['x'] - 36.0, spike['y'] - 36.0, spike['x'] + 36.0, spike['y'] + 36.0, 1.0, rim)
        draw_flat_quad(spike['x'] - 28.0, spike['y'] - 28.0, spike['x'] + 28.0, spike['y'] + 28.0, 1.15, (0.12, 0.11, 0.14))

    # enemy attack telegraphs
    for enemy in game['enemies']:
        if not enemy['alive']:
            continue
        if enemy['kind'] == 'lancer' and enemy['state'] == 'windup':
            rad = math.radians(enemy['angle'])
            draw_ribbon(enemy['x'], enemy['y'], enemy['x'] - math.sin(rad) * 240.0, enemy['y'] + math.cos(rad) * 240.0, 10.0, 1.45, (1.0, 0.44, 0.12))
        elif enemy['kind'] == 'golem' and enemy['state'] == 'windup':
            ring_r = 90.0 * (0.45 + 0.55 * enemy['windup_prog'])
            draw_diamond(enemy['x'], enemy['y'], 1.45, ring_r, ring_r, (0.94, 0.28, 0.14))
        elif enemy['is_boss'] and enemy['slam_timer'] > 0.0:
            prog = 1.0 - enemy['slam_timer'] / 0.85
            draw_diamond(enemy['x'], enemy['y'], 1.45, 225.0, 225.0, (0.48, 0.12, 0.12))
            draw_diamond(enemy['x'], enemy['y'], 1.50, 225.0 * (0.25 + 0.75 * prog), 225.0 * (0.25 + 0.75 * prog), (0.98, 0.26, 0.14))

    # expanding shockwave rings
    for wave in game['shockwaves']:
        rad, col = wave['radius'], wave['color']
        for k in range(16):
            a0, a1 = k * (math.tau / 16.0), (k + 1) * (math.tau / 16.0)
            glColor3f(*col)
            glVertex3f(wave['x'] + math.cos(a0) * max(4.0, rad - 15.0), wave['y'] + math.sin(a0) * max(4.0, rad - 15.0), 1.65)
            glVertex3f(wave['x'] + math.cos(a0) * rad, wave['y'] + math.sin(a0) * rad, 1.65)
            glVertex3f(wave['x'] + math.cos(a1) * rad, wave['y'] + math.sin(a1) * rad, 1.65)
            glVertex3f(wave['x'] + math.cos(a1) * max(4.0, rad - 15.0), wave['y'] + math.sin(a1) * max(4.0, rad - 15.0), 1.65)

    # boss shield pillar tethers
    for pillar in game['boss_pillars']:
        if pillar['alive']:
            for enemy in game['enemies']:
                if enemy['alive'] and enemy['is_boss']:
                    draw_ribbon(pillar['x'], pillar['y'], enemy['x'], enemy['y'], 5.0, 1.55, (0.98, 0.78, 0.20))

    # smoothed player and clone floor trails
    trail_sets = [(smooth_path(game['trail_buffer'], 30.0), 2.8, 1.70, (0.20, 0.44, 0.50))]
    for clone in game['clones']:
        trail_sets.append((smooth_path(clone['frames'], 26.0, clone['offset_x'], clone['offset_y']), 4.2, 1.85, (0.26, 0.90, 0.94)))
    for pts, hw, z_pos, col in trail_sets:
        for i in range(len(pts) - 1):
            draw_ribbon(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], hw, z_pos, col)
            draw_diamond(pts[i + 1][0], pts[i + 1][1], z_pos, hw * 1.15, hw * 1.15, col)

    for clone in game['clones']:
        draw_diamond(clone['x'], clone['y'], 1.95, 28.0, 28.0, (0.28, 0.92, 0.96))
        draw_diamond(clone['x'], clone['y'], 2.00, 19.0, 19.0, (0.10, 0.22, 0.26))

    # crystal pickup rings and exit guide arrows
    for crystal in game['crystals']:
        if crystal['alive']:
            ring_r = 44.0 + 6.0 * math.sin(elapsed * 5.0 + crystal['phase'])
            draw_diamond(crystal['x'], crystal['y'], 1.90, ring_r, ring_r, scale_color(crystal['color'], 0.74))
            draw_diamond(crystal['x'], crystal['y'], 1.95, ring_r - 6.0, ring_r - 6.0, theme['floor_a'])

    if game['portal_open']:
        arrow_col = scale_color((0.32, 0.92, 0.96), 0.7 + 0.3 * math.sin(elapsed * 6.0))
        for k in range(3):
            cy = 210.0 + k * 95.0 + ((elapsed * 70.0) % 95.0)
            if cy < L - 90.0:
                draw_ribbon(-28.0, cy - 18.0, 0.0, cy + 8.0, 5.0, 2.0, arrow_col)
                draw_ribbon(28.0, cy - 18.0, 0.0, cy + 8.0, 5.0, 2.0, arrow_col)

    # ground contact shadows and shield/combo markers
    shadow = (0.09, 0.07, 0.08)
    player = game['player']
    if player['has_shield']:
        draw_diamond(player['x'], player['y'], 2.08, 31.0, 31.0, (0.96, 0.78, 0.24))
    draw_diamond(player['x'], player['y'], 2.15, 23.0, 23.0, shadow)
    for enemy in game['enemies']:
        if enemy['alive']:
            if enemy['echo_mark'] > 0.0:
                draw_diamond(enemy['x'], enemy['y'], 2.10, enemy['radius'] * 1.15 + 9.0, enemy['radius'] * 1.15 + 9.0, (0.28, 0.94, 0.98))
            draw_diamond(enemy['x'], enemy['y'], 2.15, enemy['radius'] * 1.15, enemy['radius'] * 1.15, shadow)
    glEnd()

    # ambient rising fireflies around the floating island
    glPointSize(4.0)
    glBegin(GL_POINTS)
    glColor3f(*theme['accent'])
    for fx, fy, z0, phase in game['fireflies']:
        glVertex3f(fx + math.sin(elapsed * 1.3 + phase) * 20.0, fy + math.cos(elapsed * 1.1 + phase) * 20.0, -180.0 + ((z0 + elapsed * 28.0) % 320.0))
    glEnd()


# queue 3d temple walls, pillars, doors, traps, and crystals into the depth sorter
def queue_temple_world(game, draw_queue, eye, fwd):
    theme, elapsed, L = game['theme'], game['elapsed'], ARENA_HALF

    # walls and stone caps
    for x1, y1, x2, y2 in game['wall_chunks']:
        cx, cy, hx, hy = (x1 + x2) * 0.5, (y1 + y2) * 0.5, (x2 - x1) * 0.5, (y2 - y1) * 0.5
        add_draw_item(draw_queue, eye, fwd, 0, cx, cy, WALL_HEIGHT * 0.5, (cx, cy, WALL_HEIGHT * 0.5, hx, hy, WALL_HEIGHT * 0.5, 0.0, theme['wall'], False))
        add_draw_item(draw_queue, eye, fwd, 0, cx, cy, WALL_HEIGHT + 6.0, (cx, cy, WALL_HEIGHT + 6.0, hx + 3.0, hy + 3.0, 6.0, 0.0, theme['trim'], False), -4.0)

    # pillars
    for px, py in game['pillars']:
        add_draw_item(draw_queue, eye, fwd, 0, px, py, 12.0, (px, py, 12.0, PILLAR_RADIUS + 6, PILLAR_RADIUS + 6, 12.0, 0.0, theme['trim'], False))
        add_draw_item(draw_queue, eye, fwd, 0, px, py, 66.0, (px, py, 66.0, PILLAR_RADIUS - 4, PILLAR_RADIUS - 4, 44.0, 0.0, theme['pillar'], False), -2.0)
        add_draw_item(draw_queue, eye, fwd, 0, px, py, 118.0, (px, py, 118.0, PILLAR_RADIUS + 7, PILLAR_RADIUS + 7, 8.0, 0.0, theme['trim'], False), -5.0)

    # braziers
    for idx, (bx, by) in enumerate(game['braziers']):
        add_draw_item(draw_queue, eye, fwd, 0, bx, by, 18.0, (bx, by, 18.0, 13.0, 13.0, 18.0, 45.0, theme['trim'], False))
        add_draw_item(draw_queue, eye, fwd, 2, bx, by, 52.0, (bx, by, 52.0, 11.0 + 2.5 * math.sin(elapsed * 14.0 + idx), theme['flame']), -3.0)

    # sliding vault doors
    for door in game['vault_doors']:
        if door['open_amt'] < 0.95:
            gx1, gy1, gx2, gy2 = door['gate']
            cx, cy, hx, hy = (gx1 + gx2) * 0.5, (gy1 + gy2) * 0.5, (gx2 - gx1) * 0.5, (gy2 - gy1) * 0.5
            col = (0.96, 0.78, 0.24) if door['pressed'] else (0.36, 0.32, 0.34)
            slide = door['open_amt'] * hx * 0.92
            add_draw_item(draw_queue, eye, fwd, 0, cx - hx * 0.5 - slide, cy, 48.0, (cx - hx * 0.5 - slide, cy, 48.0, hx * 0.48, hy, 48.0, 0.0, col, False))
            add_draw_item(draw_queue, eye, fwd, 0, cx + hx * 0.5 + slide, cy, 48.0, (cx + hx * 0.5 + slide, cy, 48.0, hx * 0.48, hy, 48.0, 0.0, col, False))

    # north exit archway and sliding seal
    add_draw_item(draw_queue, eye, fwd, 0, -96.0, L - 16.0, 74.0, (-96.0, L - 16.0, 74.0, 24.0, 24.0, 74.0, 0.0, theme['trim'], False))
    add_draw_item(draw_queue, eye, fwd, 0, 96.0, L - 16.0, 74.0, (96.0, L - 16.0, 74.0, 24.0, 24.0, 74.0, 0.0, theme['trim'], False))
    add_draw_item(draw_queue, eye, fwd, 0, 0.0, L - 16.0, 152.0, (0.0, L - 16.0, 152.0, 126.0, 26.0, 16.0, 0.0, theme['wall'], False), -4.0)
    for k in range(3):
        lit = k < game['crystals_collected'] or game['portal_open']
        add_draw_item(draw_queue, eye, fwd, 0, -48.0 + k * 48.0, L - 40.0, 152.0, (-48.0 + k * 48.0, L - 40.0, 152.0, 10.0, 5.0, 10.0, 45.0, theme['accent'] if lit else (0.24, 0.22, 0.24), lit), -6.0)

    open_amt = game['portal_amt']
    if open_amt < 0.95:
        slide = open_amt * 70.0
        add_draw_item(draw_queue, eye, fwd, 0, -36.0 - slide, L - 14.0, 66.0, (-36.0 - slide, L - 14.0, 66.0, 35.0, 12.0, 66.0, 0.0, (0.28, 0.25, 0.27), False))
        add_draw_item(draw_queue, eye, fwd, 0, 36.0 + slide, L - 14.0, 66.0, (36.0 + slide, L - 14.0, 66.0, 35.0, 12.0, 66.0, 0.0, (0.28, 0.25, 0.27), False))
    if open_amt > 0.15:
        add_draw_item(draw_queue, eye, fwd, 2, 0.0, L - 10.0, 68.0, (0.0, L - 10.0, 68.0, 34.0 * open_amt, (0.24, 0.92, 0.96)), -4.0)

    # pop-up floor spikes
    for spike in game['spikes']:
        if spike['height'] > 1.0:
            for ix in (-16.0, 0.0, 16.0):
                for iy in (-16.0, 0.0, 16.0):
                    add_draw_item(draw_queue, eye, fwd, 3, spike['x'] + ix, spike['y'] + iy, spike['height'] * 0.5, (spike['x'] + ix, spike['y'] + iy, 2.0, spike['x'] + ix, spike['y'] + iy, 2.0 + spike['height'], 4.8, 0.2, (0.88, 0.90, 0.94)))

    # crystal pedestals and light spires
    for crystal in game['crystals']:
        add_draw_item(draw_queue, eye, fwd, 0, crystal['x'], crystal['y'], 10.0, (crystal['x'], crystal['y'], 10.0, 22.0, 22.0, 10.0, 45.0, theme['trim'], False))
        if crystal['alive']:
            bob = 56.0 + 8.0 * math.sin(elapsed * 3.6 + crystal['phase'])
            add_draw_item(draw_queue, eye, fwd, 1, crystal['x'], crystal['y'], bob, (crystal['x'], crystal['y'], bob, 19.0, 31.0, (elapsed * 95.0 + crystal['phase'] * 60.0) % 360.0, crystal['color']), -3.0)
            add_draw_item(draw_queue, eye, fwd, 3, crystal['x'], crystal['y'], bob + 100.0, (crystal['x'], crystal['y'], bob + 28.0, crystal['x'], crystal['y'], bob + 190.0, 3.0, 0.5, scale_color(crystal['color'], 0.85)), -4.0)

    # boss shield pillars
    for pillar in game['boss_pillars']:
        if pillar['alive']:
            add_draw_item(draw_queue, eye, fwd, 0, pillar['x'], pillar['y'], 36.0, (pillar['x'], pillar['y'], 36.0, 16.0, 16.0, 36.0, 45.0, (0.24, 0.20, 0.24), False))
            gem_col = (1.0, 1.0, 1.0) if pillar['hit_flash'] > 0 else (0.98, 0.80, 0.22)
            add_draw_item(draw_queue, eye, fwd, 1, pillar['x'], pillar['y'], 88.0, (pillar['x'], pillar['y'], 88.0, 15.0, 24.0, (elapsed * 140.0) % 360.0, gem_col), -3.0)


# project mouse coordinates onto the arena floor plane for aiming
def screen_to_floor(game, mouse_x, mouse_y):
    eye, target, fov = game['cam_eye'], game['cam_target'], game['cam_fov']
    win_w, win_h = game['win_w'], game['win_h']
    fwd, right, up = camera_basis(eye, target)
    ndc_x = (2.0 * mouse_x / float(win_w)) - 1.0
    ndc_y = 1.0 - (2.0 * mouse_y / float(win_h))
    tan_half = math.tan(math.radians(fov * 0.5))
    aspect = win_w / float(win_h)
    rx = fwd[0] + right[0] * ndc_x * aspect * tan_half + up[0] * ndc_y * tan_half
    ry = fwd[1] + right[1] * ndc_x * aspect * tan_half + up[1] * ndc_y * tan_half
    rz = fwd[2] + right[2] * ndc_x * aspect * tan_half + up[2] * ndc_y * tan_half
    player = game['player']
    if rz >= -0.02:
        return player['x'] + rx * 260.0, player['y'] + ry * 260.0
    t = (24.0 - eye[2]) / rz
    return max(-ARENA_HALF, min(ARENA_HALF, eye[0] + rx * t)), max(-ARENA_HALF, min(ARENA_HALF, eye[1] + ry * t))


# player damage, shield block, and enemy hit logic
def damage_player(game, amount, src_x, src_y, reason):
    player = game['player']
    if player['invuln_timer'] > 0.0 or player['dash_timer'] > 0.0 or game['rewinding'] or game['mode'] == MODE_GAME_OVER:
        return False
    if player['has_shield']:
        player['has_shield'] = False
        player['invuln_timer'] = 0.85
        game['trauma'] = min(1.0, game['trauma'] + 0.3)
        add_popup(game, 'SHIELDED!', (0.96, 0.80, 0.30))
        spawn_particles(game, player['x'], player['y'], 46.0, (0.98, 0.84, 0.28), 14, 240.0)
        return False

    player['hp'] = max(0, player['hp'] - amount)
    player['invuln_timer'] = INVULN_DURATION
    game['trauma'] = min(1.0, game['trauma'] + 0.55)
    dx, dy = player['x'] - src_x, player['y'] - src_y
    dist = math.hypot(dx, dy)
    dx, dy = (0.0, -1.0) if dist < 1e-4 else (dx / dist, dy / dist)
    player['knock_vx'], player['knock_vy'], player['knock_timer'] = dx * 340.0, dy * 340.0, 0.16
    spawn_particles(game, player['x'], player['y'], 46.0, (0.96, 0.24, 0.20), 14, 240.0)
    if player['hp'] <= 0:
        game['mode'] = MODE_GAME_OVER
        game['game_over_reason'] = reason
        record_best_score(game)
    else:
        add_popup(game, '-1 HP', (0.96, 0.28, 0.26))
    return True


def kill_enemy(game, enemy):
    if not enemy['alive']:
        return
    enemy['alive'] = False
    game['kills'] += 1
    game['score'] += 800 if enemy['is_boss'] else 150
    game['trauma'] = min(1.0, game['trauma'] + (0.7 if enemy['is_boss'] else 0.32))
    game['player']['clone_charges'] = min(float(MAX_CLONES), game['player']['clone_charges'] + 0.35)
    spawn_particles(game, enemy['x'], enemy['y'], 46.0, (0.98, 0.72, 0.24), 22 if enemy['is_boss'] else 12, 290.0, 8.0)
    if enemy['is_boss']:
        for pillar in game['boss_pillars']:
            pillar['alive'] = False
        add_popup(game, 'BOSS DEFEATED!', (0.98, 0.82, 0.34), enemy['x'], enemy['y'], 130.0)


def hit_enemy(game, enemy, dmg, src_x, src_y, knock, from_clone=False, is_parry=False, tag=None):
    if not enemy['alive']:
        return False

    # golem front shield blocks frontal attacks; hitting from behind stuns for bonus damage
    if enemy['kind'] == 'golem' and not is_parry and enemy['stun_timer'] <= 0.0:
        to_attacker = angle_to(enemy['x'], enemy['y'], src_x, src_y)
        if abs(angle_diff(enemy['angle'], to_attacker)) < 68.0:
            spawn_particles(game, enemy['x'], enemy['y'], 52.0, (1.0, 0.86, 0.40), 7, 240.0, 5.0)
            if not from_clone:
                add_popup(game, 'BLOCKED', (0.96, 0.78, 0.32), enemy['x'], enemy['y'], 106.0)
            return False
        if abs(angle_diff(enemy['angle'], to_attacker)) > 110.0:
            dmg *= 1.65
            enemy['stun_timer'] = max(enemy['stun_timer'], 0.75)
            tag = tag or 'BACK HIT!'

    # shielded boss takes reduced damage until all 3 pillars are broken
    if enemy['is_boss'] and enemy['shielded']:
        dmg *= 0.20
        if not from_clone:
            add_popup(game, 'SHIELDED', (0.34, 0.88, 0.94), enemy['x'], enemy['y'], 150.0)

    # bonus damage when player and clone hit the same enemy back-to-back
    combo_hit = False
    if from_clone:
        enemy['echo_mark'] = COMBO_WINDOW
        if enemy['player_mark'] > 0.0:
            combo_hit = True
            enemy['player_mark'] = 0.0
    else:
        enemy['player_mark'] = COMBO_WINDOW
        if enemy['echo_mark'] > 0.0:
            combo_hit = True
            enemy['echo_mark'] = 0.0

    if combo_hit:
        dmg *= COMBO_MULTIPLIER
        game['trauma'] = min(1.0, game['trauma'] + 0.42)
        game['score'] += 140
        add_popup(game, f'COMBO {int(dmg)}!', (0.32, 0.92, 0.96), enemy['x'], enemy['y'], 108.0)
        spawn_particles(game, enemy['x'], enemy['y'], 52.0, (0.28, 0.94, 0.98), 16, 300.0, 7.5)
    elif tag:
        add_popup(game, tag, (0.98, 0.82, 0.34), enemy['x'], enemy['y'], 102.0)

    enemy['hp'] -= dmg
    enemy['hit_flash'] = 0.13
    if not from_clone:
        game['player']['clone_charges'] = min(float(MAX_CLONES), game['player']['clone_charges'] + 0.12)
    game['score'] += 30

    # knockback scaled by enemy weight
    dx, dy = enemy['x'] - src_x, enemy['y'] - src_y
    dist = math.hypot(dx, dy)
    if dist > 1e-4 and knock > 0.0:
        resist = 0.20 if enemy['is_boss'] else (0.50 if enemy['kind'] == 'golem' else 1.0)
        enemy['knock_vx'] = (dx / dist) * knock * resist
        enemy['knock_vy'] = (dy / dist) * knock * resist
        enemy['knock_timer'] = 0.16 if resist > 0.3 else 0.08
    spawn_particles(game, enemy['x'], enemy['y'], 46.0, (1.0, 0.62, 0.22), 7, 200.0)
    if enemy['hp'] <= 0.0:
        kill_enemy(game, enemy)
    return True


def hit_boss_pillar(game, pillar, dmg):
    if not pillar['alive']:
        return
    pillar['hp'] -= dmg
    pillar['hit_flash'] = 0.14
    spawn_particles(game, pillar['x'], pillar['y'], 60.0, (0.98, 0.80, 0.22), 8, 220.0)
    if pillar['hp'] <= 0.0:
        pillar['alive'] = False
        game['trauma'] = min(1.0, game['trauma'] + 0.38)
        game['score'] += 200
        spawn_particles(game, pillar['x'], pillar['y'], 60.0, (0.98, 0.84, 0.26), 18, 280.0, 7.5)
        left = sum(1 for item in game['boss_pillars'] if item['alive'])
        if left == 0:
            for enemy in game['enemies']:
                if enemy['is_boss']:
                    enemy['shielded'] = False
            add_popup(game, 'SHIELD BROKEN!', (0.98, 0.84, 0.30), pillar['x'], pillar['y'], 112.0)
        else:
            add_popup(game, f'{left} LEFT', (0.98, 0.82, 0.30), pillar['x'], pillar['y'], 106.0)


# sword combo, fireball parry, throwing disc, and dash
def perform_slash(game, ox, oy, ang, step, from_clone=False):
    bonus = game['upgrades'].get('strong_sword', 0)
    reach = SLASH_RANGES[step]
    arc = SLASH_ARCS[step]
    dmg = SLASH_DAMAGES[step] * (1.0 + 0.35 * bonus)
    knock = SLASH_KNOCKBACK[step]
    col = (0.28, 0.94, 0.98) if from_clone else ((1.00, 0.42, 0.16) if step == 2 else (0.98, 0.82, 0.28))
    game['slashes'].append({'x': ox, 'y': oy, 'angle': ang, 'reach': reach, 'arc': arc, 'color': col, 'life': 0.15, 'max_life': 0.15})

    # boomerang throwing discs bounce off walls and return to the player
    boxes = get_solid_boxes(game)
    half_arc = arc * 0.52
    for enemy in game['enemies']:
        if not enemy['alive']:
            continue
        dist = math.hypot(enemy['x'] - ox, enemy['y'] - oy)
        if dist <= reach + enemy['radius'] and (abs(angle_diff(ang, angle_to(ox, oy, enemy['x'], enemy['y']))) <= half_arc or dist < enemy['radius'] + 24.0):
            if has_line_of_sight(ox, oy, enemy['x'], enemy['y'], boxes):
                hit_enemy(game, enemy, dmg, ox, oy, knock, from_clone=from_clone)

    for crystal in game['crystals']:
        if crystal['alive'] and math.hypot(crystal['x'] - ox, crystal['y'] - oy) <= reach + 24.0:
            if abs(angle_diff(ang, angle_to(ox, oy, crystal['x'], crystal['y']))) <= half_arc + 12.0 and has_line_of_sight(ox, oy, crystal['x'], crystal['y'], boxes):
                collect_crystal(game, crystal)

    for pillar in game['boss_pillars']:
        if pillar['alive'] and math.hypot(pillar['x'] - ox, pillar['y'] - oy) <= reach + 26.0:
            if abs(angle_diff(ang, angle_to(ox, oy, pillar['x'], pillar['y']))) <= half_arc + 12.0 and has_line_of_sight(ox, oy, pillar['x'], pillar['y'], boxes):
                hit_boss_pillar(game, pillar, dmg)

    # parry incoming enemy fireballs back toward enemies
    for orb in game['orbs']:
        if not orb['parried'] and math.hypot(orb['x'] - ox, orb['y'] - oy) <= reach + orb['radius'] + 16.0:
            orb['parried'] = True
            rad = math.radians(ang)
            spd = math.hypot(orb['vx'], orb['vy']) * 1.85
            orb['vx'], orb['vy'], orb['life'] = -math.sin(rad) * spd, math.cos(rad) * spd, 2.5
            game['trauma'] = min(1.0, game['trauma'] + 0.30)
            game['score'] += 160
            add_popup(game, 'PARRY!', (0.32, 0.94, 0.96), orb['x'], orb['y'], 82.0)
            spawn_particles(game, orb['x'], orb['y'], 44.0, (0.34, 0.96, 0.96), 10, 240.0)


def player_slash(game, target_x, target_y):
    player = game['player']
    if player['slash_cd'] > 0.0 or game['rewinding']:
        return
    ang = angle_to(player['x'], player['y'], target_x, target_y)
    player['angle'] = ang
    step = player['combo_step']
    player['combo_step'] = (step + 1) % 3
    player['combo_timer'] = 0.6
    player['slash_cd'] = SLASH_COOLDOWNS[step]
    player['slash_anim'] = 0.18
    rad = math.radians(ang)
    player['x'], player['y'] = move_circle(game, player['x'], player['y'], -math.sin(rad) * 52.0, math.cos(rad) * 52.0, PLAYER_RADIUS)
    perform_slash(game, player['x'], player['y'], ang, step, from_clone=False)
    game['pending_actions'].append(('slash', ang, step))


def spawn_disc(game, ox, oy, ang, from_clone=False):
    rad = math.radians(ang)
    dx, dy = -math.sin(rad), math.cos(rad)
    game['discs'].append({
        'x': ox + dx * 22.0, 'y': oy + dy * 22.0, 'dx': dx, 'dy': dy,
        'dist': 0.0, 'returning': False, 'from_clone': from_clone, 'hits': set(), 'life': 2.3,
    })


def player_throw_disc(game, target_x, target_y):
    player = game['player']
    if player['disc_cd'] > 0.0 or game['rewinding']:
        return
    ang = angle_to(player['x'], player['y'], target_x, target_y)
    player['angle'] = ang
    player['disc_cd'] = DISC_COOLDOWN
    spawn_disc(game, player['x'], player['y'], ang, from_clone=False)
    game['pending_actions'].append(('disc', ang, 0))


def player_dash(game):
    player = game['player']
    if player['dash_timer'] > 0.0 or player['dash_cd'] > 0.0 or game['rewinding']:
        return
    if math.hypot(player['vx'], player['vy']) > 20.0:
        spd = math.hypot(player['vx'], player['vy'])
        dx, dy = player['vx'] / spd, player['vy'] / spd
        player['angle'] = math.degrees(math.atan2(-dx, dy)) % 360.0
    else:
        rad = math.radians(player['angle'])
        dx, dy = -math.sin(rad), math.cos(rad)
    player['dash_dx'], player['dash_dy'] = dx, dy
    player['dash_timer'], player['dash_cd'], player['afterimage_acc'] = DASH_DURATION, DASH_COOLDOWN, 0.0
    game['fov_kick'] = 7.0
    spawn_particles(game, player['x'], player['y'], 22.0, (0.32, 0.92, 0.96), 7, 160.0, 5.0)


# 5-second trail recording, time rewind, clone replay, and clone swap
def record_clone_frame(game, dt, force=False):
    if game['rewinding']:
        return
    game['record_acc'] += dt
    actions = game['pending_actions']
    if not force and game['record_acc'] < CLONE_RECORD_STEP and not actions:
        return
    game['record_acc'] = 0.0
    player = game['player']
    now = game['sim_time']
    game['trail_buffer'].append({
        't': now, 'x': player['x'], 'y': player['y'], 'angle': player['angle'],
        'walk_phase': player['walk_phase'], 'dashing': player['dash_timer'] > 0.0, 'actions': list(actions),
    })
    actions.clear()
    cutoff = now - CLONE_BUFFER_SEC
    while len(game['trail_buffer']) > 2 and game['trail_buffer'][1]['t'] < cutoff:
        game['trail_buffer'].pop(0)


def sample_clip(frames, play_time):
    if play_time <= 0.0:
        f = frames[0]
        return f['x'], f['y'], f['angle'], f['walk_phase'], f['dashing']
    if play_time >= frames[-1]['t']:
        f = frames[-1]
        return f['x'], f['y'], f['angle'], 0.0, False
    lo, hi = 0, len(frames) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if frames[mid]['t'] <= play_time: lo = mid
        else: hi = mid
    f0, f1 = frames[lo], frames[hi]
    u = (play_time - f0['t']) / max(1e-5, f1['t'] - f0['t'])
    return (
        f0['x'] + (f1['x'] - f0['x']) * u,
        f0['y'] + (f1['y'] - f0['y']) * u,
        lerp_angle(f0['angle'], f1['angle'], u),
        f0['walk_phase'] + (f1['walk_phase'] - f0['walk_phase']) * u,
        f0['dashing'] or f1['dashing'],
    )


def trigger_rewind(game):
    player = game['player']
    if game['rewinding'] or len(game['trail_buffer']) < 4:
        return
    if player['clone_charges'] < 1.0:
        add_popup(game, 'NO CHARGE', (0.90, 0.36, 0.32))
        return
    player['clone_charges'] -= 1.0
    record_clone_frame(game, 0.0, force=True)
    t0 = game['trail_buffer'][0]['t']
    game['rewind_frames'] = [
        {'t': f['t'] - t0, 'x': f['x'], 'y': f['y'], 'angle': f['angle'], 'walk_phase': f['walk_phase'], 'dashing': f['dashing'], 'actions': list(f['actions'])}
        for f in game['trail_buffer']
    ]
    game['rewinding'], game['rewind_timer'] = True, 0.0
    game['fov_kick'] = -8.0
    player['dash_timer'] = 0.0
    player['invuln_timer'] = max(player['invuln_timer'], REWIND_DURATION + 0.35)
    add_popup(game, 'CLONE!', (0.30, 0.90, 0.94))


def update_rewind(game, dt):
    game['rewind_timer'] += dt
    prog = min(1.0, game['rewind_timer'] / REWIND_DURATION)
    frames = game['rewind_frames']
    player = game['player']
    player['x'], player['y'], player['angle'], player['walk_phase'], _ = sample_clip(frames, frames[-1]['t'] * (1.0 - prog))
    spawn_particles(game, player['x'], player['y'], 36.0, (0.28, 0.92, 0.96), 2, 100.0, 4.5)
    if prog >= 1.0:
        game['rewinding'] = False
        game['clones'].append({
            'frames': frames, 'play_time': 0.0, 'duration': max(0.3, frames[-1]['t']),
            'hold_left': CLONE_HOLD_SEC, 'next_action': 0,
            'x': frames[0]['x'], 'y': frames[0]['y'], 'angle': frames[0]['angle'],
            'walk_phase': 0.0, 'dashing': False, 'slash_anim': 0.0, 'offset_x': 0.0, 'offset_y': 0.0,
        })
        if len(game['clones']) > MAX_CLONES:
            game['clones'].pop(0)
        game['trail_buffer'] = []
        record_clone_frame(game, 0.0, force=True)
        spawn_particles(game, player['x'], player['y'], 40.0, (0.34, 0.96, 0.98), 12, 220.0)


def update_clones(game, dt):
    active_clones = []
    for clone in game['clones']:
        clone['play_time'] += dt
        clone['slash_anim'] = max(0.0, clone['slash_anim'] - dt)
        frames = clone['frames']
        while clone['next_action'] < len(frames) and frames[clone['next_action']]['t'] <= clone['play_time']:
            frame = frames[clone['next_action']]
            clone['next_action'] += 1
            for kind, ang, arg in frame['actions']:
                if kind == 'slash':
                    clone['slash_anim'] = 0.16
                    perform_slash(game, frame['x'] + clone['offset_x'], frame['y'] + clone['offset_y'], ang, arg, from_clone=True)
                elif kind == 'disc':
                    spawn_disc(game, frame['x'] + clone['offset_x'], frame['y'] + clone['offset_y'], ang, from_clone=True)

        sx, sy, clone['angle'], clone['walk_phase'], clone['dashing'] = sample_clip(frames, clone['play_time'])
        clone['x'], clone['y'] = sx + clone['offset_x'], sy + clone['offset_y']

        if clone['play_time'] >= clone['duration']:
            clone['hold_left'] -= dt
            if clone['hold_left'] <= 0.0:
                spawn_particles(game, clone['x'], clone['y'], 42.0, (0.28, 0.94, 0.98), 12, 220.0)
                if game['upgrades'].get('clone_bomb', 0) > 0:
                    game['shockwaves'].append({'x': clone['x'], 'y': clone['y'], 'radius': 18.0, 'max_radius': 170.0, 'speed': 440.0, 'color': (0.28, 0.94, 0.98), 'friendly': True})
                    add_popup(game, 'CLONE BOMB!', (0.30, 0.94, 0.98), clone['x'], clone['y'], 96.0)
                    for enemy in game['enemies']:
                        if enemy['alive'] and math.hypot(enemy['x'] - clone['x'], enemy['y'] - clone['y']) < 170.0 + enemy['radius']:
                            enemy['stun_timer'] = max(enemy['stun_timer'], 1.3)
                            hit_enemy(game, enemy, 42.0, clone['x'], clone['y'], 320.0, from_clone=True)
                continue
        active_clones.append(clone)
    game['clones'] = active_clones


def trigger_swap(game):
    player = game['player']
    if game['rewinding'] or player['swap_cd'] > 0.0 or not game['clones']:
        return
    clone = game['clones'][-1]
    px, py, cx, cy = player['x'], player['y'], clone['x'], clone['y']
    player['x'], player['y'] = cx, cy
    clone['offset_x'] += px - cx
    clone['offset_y'] += py - cy
    clone['x'], clone['y'] = px, py
    player['swap_cd'], player['invuln_timer'] = SWAP_COOLDOWN, max(player['invuln_timer'], 0.35)
    game['trauma'] = min(1.0, game['trauma'] + 0.3)
    add_popup(game, 'SWAP!', (0.32, 0.94, 0.96))
    for bx, by, is_clone in ((px, py, True), (cx, cy, False)):
        spawn_particles(game, bx, by, 44.0, (0.32, 0.94, 0.98), 14, 240.0)
        game['slashes'].append({'x': bx, 'y': by, 'angle': 0.0, 'reach': SWAP_RADIUS, 'arc': 350.0, 'color': (0.32, 0.94, 0.96), 'life': 0.16, 'max_life': 0.16})
        for enemy in game['enemies']:
            if enemy['alive'] and math.hypot(enemy['x'] - bx, enemy['y'] - by) <= SWAP_RADIUS + enemy['radius']:
                hit_enemy(game, enemy, SWAP_DAMAGE, bx, by, 260.0, from_clone=is_clone)


# player movement, dash, boomerang discs, and transient effects
def update_player_combat(game, dt):
    player = game['player']
    for key in ('invuln_timer', 'dash_cd', 'slash_cd', 'slash_anim', 'disc_cd', 'swap_cd'):
        player[key] = max(0.0, player[key] - dt)
    if player['combo_timer'] > 0.0:
        player['combo_timer'] -= dt
        if player['combo_timer'] <= 0.0:
            player['combo_step'] = 0
    player['clone_charges'] = min(float(MAX_CLONES), player['clone_charges'] + dt * 0.15)

    # camera-relative 8-way movement from real key-down state
    keys = game['keys_down']
    fwd, right, _ = camera_basis(game['cam_eye'], game['cam_target'])
    fwd_len = math.hypot(fwd[0], fwd[1])
    cfx, cfy = (fwd[0] / fwd_len, fwd[1] / fwd_len) if fwd_len > 1e-4 else (0.0, 1.0)
    move_fwd = (1.0 if 'w' in keys else 0.0) - (1.0 if 's' in keys else 0.0)
    move_right = (1.0 if 'd' in keys else 0.0) - (1.0 if 'a' in keys else 0.0)
    mx, my = cfx * move_fwd + right[0] * move_right, cfy * move_fwd + right[1] * move_right
    move_len = math.hypot(mx, my)
    if move_len > 1e-4:
        mx, my = mx / move_len, my / move_len

    # apply knockback, dash, or normal acceleration
    if player['knock_timer'] > 0.0:
        step = min(player['knock_timer'], dt)
        player['knock_timer'] -= step
        player['x'], player['y'] = move_circle(game, player['x'], player['y'], player['knock_vx'] * step, player['knock_vy'] * step, PLAYER_RADIUS)
    elif player['dash_timer'] > 0.0:
        step = min(player['dash_timer'], dt)
        player['dash_timer'] -= step
        player['x'], player['y'] = move_circle(game, player['x'], player['y'], player['dash_dx'] * DASH_SPEED * step, player['dash_dy'] * DASH_SPEED * step, PLAYER_RADIUS)
        player['walk_phase'] += dt * 20.0
        player['afterimage_acc'] += step
        if player['afterimage_acc'] >= 0.04:
            player['afterimage_acc'] = 0.0
            game['afterimages'].append({'x': player['x'], 'y': player['y'], 'angle': player['angle'], 'life': 0.22, 'max_life': 0.22})
        if game['upgrades'].get('shock_dash', 0) > 0:
            for enemy in game['enemies']:
                if enemy['alive'] and enemy['shock_cd'] <= 0.0 and math.hypot(enemy['x'] - player['x'], enemy['y'] - player['y']) < enemy['radius'] + 52.0:
                    enemy['shock_cd'] = 0.45
                    enemy['stun_timer'] = max(enemy['stun_timer'], 0.9)
                    hit_enemy(game, enemy, 24.0, player['x'], player['y'], 260.0, tag='STUNNED!')
    else:
        blend = min(1.0, dt * (20.0 if move_len > 0.0 else 16.0))
        player['vx'] += (mx * PLAYER_SPEED - player['vx']) * blend
        player['vy'] += (my * PLAYER_SPEED - player['vy']) * blend
        spd = math.hypot(player['vx'], player['vy'])
        if spd > 6.0:
            player['x'], player['y'] = move_circle(game, player['x'], player['y'], player['vx'] * dt, player['vy'] * dt, PLAYER_RADIUS)
            player['walk_phase'] += dt * (spd / 25.0)
            if player['slash_anim'] <= 0.0:
                player['angle'] = lerp_angle(player['angle'], math.degrees(math.atan2(-player['vx'], player['vy'])) % 360.0, min(1.0, dt * 18.0))
        else:
            player['vx'], player['vy'] = 0.0, 0.0

    # boomerang throwing discs bounce off walls and return to the player
    boxes = get_solid_boxes(game)
    disc_dmg = DISC_DAMAGE * (1.0 + 0.35 * game['upgrades'].get('strong_sword', 0))
    kept_discs = []
    for disc in game['discs']:
        disc['life'] -= dt
        if disc['life'] <= 0.0:
            continue
        if disc['returning']:
            dx, dy = player['x'] - disc['x'], player['y'] - disc['y']
            dist = math.hypot(dx, dy)
            if dist < 32.0:
                if not disc['from_clone']:
                    player['disc_cd'] = min(player['disc_cd'], 0.14)
                continue
            disc['dx'], disc['dy'] = dx / dist, dy / dist
        nx, ny = disc['x'] + disc['dx'] * DISC_SPEED * dt, disc['y'] + disc['dy'] * DISC_SPEED * dt
        disc['dist'] += DISC_SPEED * dt
        hit_wall = abs(nx) > ARENA_HALF - 16.0 or abs(ny) > ARENA_HALF - 16.0 or any(segment_box_hit(disc['x'], disc['y'], nx, ny, box) is not None for box in boxes)
        if hit_wall and not disc['returning']:
            disc['returning'] = True
            disc['hits'].clear()
            spawn_particles(game, disc['x'], disc['y'], 42.0, (0.98, 0.84, 0.28), 6, 160.0, 4.5)
        else:
            disc['x'], disc['y'] = nx, ny
        if not disc['returning'] and disc['dist'] >= DISC_MAX_DIST:
            disc['returning'] = True
            disc['hits'].clear()

        for enemy in game['enemies']:
            if enemy['alive'] and id(enemy) not in disc['hits'] and math.hypot(enemy['x'] - disc['x'], enemy['y'] - disc['y']) < enemy['radius'] + 22.0:
                disc['hits'].add(id(enemy))
                hit_enemy(game, enemy, disc_dmg, disc['x'] - disc['dx'] * 24.0, disc['y'] - disc['dy'] * 24.0, 170.0, from_clone=disc['from_clone'])
        for crystal in game['crystals']:
            if crystal['alive'] and id(crystal) not in disc['hits'] and math.hypot(crystal['x'] - disc['x'], crystal['y'] - disc['y']) < 34.0:
                disc['hits'].add(id(crystal))
                collect_crystal(game, crystal)
        for pillar in game['boss_pillars']:
            if pillar['alive'] and id(pillar) not in disc['hits'] and math.hypot(pillar['x'] - disc['x'], pillar['y'] - disc['y']) < 34.0:
                disc['hits'].add(id(pillar))
                hit_boss_pillar(game, pillar, disc_dmg)
        kept_discs.append(disc)
    game['discs'] = kept_discs

    # fade slashes, dash afterimages, floating popups, and bouncing particles
    game['slashes'] = [item for item in game['slashes'] if _tick_life(item, dt)]
    game['afterimages'] = [item for item in game['afterimages'] if _tick_life(item, dt)]
    kept_popups = []
    for pop in game['popups']:
        pop['life'] -= dt
        pop['z'] += dt * 40.0
        if pop['life'] > 0.0:
            kept_popups.append(pop)
    game['popups'] = kept_popups

    kept_pts = []
    for pt in game['particles']:
        pt['life'] -= dt
        if pt['life'] <= 0.0:
            continue
        pt['x'] += pt['vx'] * dt
        pt['y'] += pt['vy'] * dt
        pt['z'] += pt['vz'] * dt
        pt['vz'] -= 420.0 * dt
        if pt['z'] < 3.0:
            pt['z'] = 3.0
            pt['vz'] *= -0.35
            pt['vx'] *= 0.65
            pt['vy'] *= 0.65
        kept_pts.append(pt)
    game['particles'] = kept_pts


def _tick_life(item, dt):
    item['life'] -= dt
    return item['life'] > 0.0


# articulated 3d explorer and clone model
def queue_explorer(draw_queue, eye, fwd, x, y, ang, walk_phase, dashing, slash_anim, is_clone=False, hurt=False):
    if is_clone:
        cloak, trim, skin, blade, bright = (0.14, 0.78, 0.94), (0.58, 0.98, 1.00), (0.48, 0.96, 1.00), (0.40, 0.98, 1.00), True
    elif hurt:
        cloak, trim, skin, blade, bright = (1.00, 0.30, 0.24), (1.00, 0.78, 0.64), (1.00, 0.56, 0.44), (1.00, 0.92, 0.58), True
    else:
        cloak, trim, skin, blade, bright = (0.14, 0.22, 0.34), (0.94, 0.72, 0.24), (0.86, 0.68, 0.52), (0.98, 0.84, 0.30), False

    # legs
    swing, bob = math.sin(walk_phase) * 9.0, abs(math.sin(walk_phase)) * 3.0
    for side, off in ((-7.0, swing), (7.0, -swing)):
        px, py, pz = local_to_world(x, y, 0.0, ang, side, off * 0.6, 14.0)
        add_draw_item(draw_queue, eye, fwd, 0, px, py, pz, (px, py, pz, 4.8, 5.2, 14.0, ang, scale_color(cloak, 0.78), bright))
    # cloak torso and flowing scarf
    add_draw_item(draw_queue, eye, fwd, 0, x, y, 42.0 + bob, (x, y, 42.0 + bob, 13.5, 9.5, 16.5, ang, cloak, bright))
    sx, sy, sz = local_to_world(x, y, 0.0, ang, 0.0, -16.0 if not dashing else -24.0, 46.0 + bob)
    add_draw_item(draw_queue, eye, fwd, 0, sx, sy, sz, (sx, sy, sz, 5.5, 10.0 if not dashing else 15.0, 4.5, ang, (0.90, 0.24, 0.20) if not is_clone else trim, bright))
    # curved sword
    bx, by, bz = local_to_world(x, y, 0.0, ang, 20.0, 17.0 if slash_anim > 0 else 8.0, 42.0 + bob)
    add_draw_item(draw_queue, eye, fwd, 0, bx, by, bz, (bx, by, bz, 3.2, 22.0, 4.0, ang + (55.0 if slash_anim > 0 else -18.0), blade, True), -2.0)
    # hood and face
    add_draw_item(draw_queue, eye, fwd, 0, x, y, 66.0 + bob, (x, y, 66.0 + bob, 9.5, 9.5, 9.5, ang, cloak, bright))
    fx, fy, fz = local_to_world(x, y, 0.0, ang, 0.0, 8.0, 65.0 + bob)
    add_draw_item(draw_queue, eye, fwd, 0, fx, fy, fz, (fx, fy, fz, 6.2, 2.5, 4.2, ang, skin, is_clone), -1.0)


# queue player, active clones, orbiting crystals, discs, slashes, and particles
def queue_player_and_clones(game, draw_queue, eye, fwd):
    elapsed, player = game['elapsed'], game['player']
    for clone in game['clones']:
        queue_explorer(draw_queue, eye, fwd, clone['x'], clone['y'], clone['angle'], clone['walk_phase'], clone['dashing'], clone['slash_anim'], is_clone=True)
    hurt = player['invuln_timer'] > 0.0 and int(player['invuln_timer'] * 16.0) % 2 == 0
    queue_explorer(draw_queue, eye, fwd, player['x'], player['y'], player['angle'], player['walk_phase'], player['dash_timer'] > 0.0, player['slash_anim'], hurt=hurt)

    collected = [crystal for crystal in game['crystals'] if not crystal['alive']]
    for idx, crystal in enumerate(collected):
        ang = elapsed * (4.4 if len(collected) >= 3 else 2.8) + idx * (math.tau / len(collected))
        ox = player['x'] + math.cos(ang) * 42.0
        oy = player['y'] + math.sin(ang) * 42.0
        oz = 56.0 + 5.0 * math.sin(elapsed * 6.0 + idx)
        add_draw_item(draw_queue, eye, fwd, 1, ox, oy, oz, (ox, oy, oz, 7.5, 12.0, (elapsed * 180.0) % 360.0, crystal['color']), -4.0)

    for disc in game['discs']:
        col = (0.34, 0.98, 1.00) if disc['from_clone'] else (0.98, 0.82, 0.24)
        spin = (elapsed * 700.0) % 360.0
        add_draw_item(draw_queue, eye, fwd, 0, disc['x'], disc['y'], 42.0, (disc['x'], disc['y'], 42.0, 19.0, 5.5, 3.0, spin, col, True), -3.0)
        add_draw_item(draw_queue, eye, fwd, 0, disc['x'], disc['y'], 42.0, (disc['x'], disc['y'], 42.0, 5.5, 19.0, 3.0, spin, col, True), -3.5)

    for slash in game['slashes']:
        frac = slash['life'] / slash['max_life']
        rad = slash['reach'] * (0.70 + 0.30 * (1.0 - frac))
        half_arc = math.radians(slash['arc'] * 0.5)
        base_rad = math.radians(slash['angle'])
        col = scale_color(slash['color'], 0.55 + 0.45 * frac)
        for k in range(6):
            ang = base_rad - half_arc + ((k + 0.5) / 6.0) * half_arc * 2.0
            sx, sy = slash['x'] - math.sin(ang) * rad * 0.78, slash['y'] + math.cos(ang) * rad * 0.78
            add_draw_item(draw_queue, eye, fwd, 0, sx, sy, 44.0, (sx, sy, 44.0, 17.0 * frac + 4.0, 6.0 * frac + 2.0, 4.0, math.degrees(ang), col, True), -8.0)

    for ghost in game['afterimages']:
        frac = ghost['life'] / ghost['max_life']
        add_draw_item(draw_queue, eye, fwd, 0, ghost['x'], ghost['y'], 42.0, (ghost['x'], ghost['y'], 42.0, 10.0 * frac, 8.0 * frac, 22.0 * frac, ghost['angle'], scale_color((0.28, 0.92, 0.98), frac), True))

    for pt in game['particles']:
        frac = pt['life'] / pt['max_life']
        sz = pt['size'] * (0.35 + 0.65 * frac)
        add_draw_item(draw_queue, eye, fwd, 0, pt['x'], pt['y'], pt['z'], (pt['x'], pt['y'], pt['z'], sz, sz, sz, pt['yaw'], scale_color(pt['color'], 0.5 + 0.5 * frac), True), -5.0)


# ui color palette and menu button regions
COL_UMBER = (0.11, 0.08, 0.07)
COL_SAND = (0.18, 0.13, 0.10)
COL_SAND_HI = (0.27, 0.20, 0.15)
COL_GOLD = (0.95, 0.77, 0.36)
COL_GOLD_DIM = (0.62, 0.45, 0.24)
COL_TERRA = (0.78, 0.42, 0.24)
COL_IVORY = (0.95, 0.90, 0.80)
COL_DUST = (0.68, 0.59, 0.50)
COL_RED = (0.86, 0.24, 0.22)
COL_RED_HI = (1.00, 0.48, 0.34)
COL_TEAL = (0.30, 0.86, 0.88)
COL_SHADOW = (0.04, 0.02, 0.02)

TITLE_ITEMS = ('PLAY', 'CONTROLS', 'CREDITS', 'QUIT')
PAUSE_ITEMS = ('RESUME', 'FULLSCREEN', 'CONTROLS', 'RESTART', 'MAIN MENU')
GAME_OVER_ITEMS = ('PLAY AGAIN', 'MAIN MENU')
VICTORY_ITEMS = ('ENDLESS MODE', 'MAIN MENU')
PAUSE_BTN = (WINDOW_W - 60, WINDOW_H - 58, WINDOW_W - 22, WINDOW_H - 22)
BACK_BTN = (WINDOW_W // 2 - 115, 58, WINDOW_W // 2 + 115, 104)

# 5x7 geometric stroke font drawn with GL_QUADS
FONT_STROKES = {
    'A': [(0,0,1.2,7),(3.8,0,5,7),(0,5.8,5,7),(0,2.8,5,4)],
    'B': [(0,0,1.2,7),(0,5.8,4.4,7),(0,3,4.4,4.1),(0,0,4.6,1.2),(3.6,3.8,4.8,6.2),(3.8,0.8,5,3.4)],
    'C': [(0,0.6,1.2,6.4),(0.6,5.8,5,7),(0.6,0,5,1.2)],
    'D': [(0,0,1.2,7),(0,5.8,4,7),(0,0,4,1.2),(3.8,0.8,5,6.2)],
    'E': [(0,0,1.2,7),(0,5.8,4.8,7),(0,3,3.9,4.1),(0,0,4.8,1.2)],
    'F': [(0,0,1.2,7),(0,5.8,4.8,7),(0,3.1,3.9,4.2)],
    'G': [(0,0.6,1.2,6.4),(0.6,5.8,4.8,7),(0.6,0,5,1.2),(3.8,0,5,3.8),(2.5,2.8,5,3.9)],
    'H': [(0,0,1.2,7),(3.8,0,5,7),(0,3,5,4.1)],
    'I': [(1.2,0,2.4,7),(0.2,5.9,3.4,7),(0.2,0,3.4,1.1)],
    'J': [(3.6,0.8,4.8,7),(1.2,5.9,4.8,7),(0.4,0,4.2,1.2),(0,0.6,1.2,2.4)],
    'K': [(0,0,1.2,7),(1.2,3.1,2.6,4.2),(2.4,4.1,3.8,5.6),(3.6,5.5,5,7),(2.4,1.6,3.8,3.2),(3.6,0,5,1.7)],
    'L': [(0,0,1.2,7),(0,0,4.6,1.2)],
    'M': [(0,0,1.2,7),(4.8,0,6,7),(1.2,4.4,2.4,6.4),(2.4,2.8,3.6,4.8),(3.6,4.4,4.8,6.4)],
    'N': [(0,0,1.2,7),(3.8,0,5,7),(1.2,4.2,2.5,6.4),(2.4,1.8,3.8,4.4)],
    'O': [(0,0.6,1.2,6.4),(3.8,0.6,5,6.4),(0.6,5.8,4.4,7),(0.6,0,4.4,1.2)],
    'P': [(0,0,1.2,7),(0,5.8,4.4,7),(0,3,4.4,4.1),(3.8,3.6,5,6.4)],
    'Q': [(0,0.6,1.2,6.4),(3.8,0.6,5,6.4),(0.6,5.8,4.4,7),(0.6,0,4.4,1.2),(3,-0.6,5.2,1.8)],
    'R': [(0,0,1.2,7),(0,5.8,4.4,7),(0,3,4.4,4.1),(3.8,3.6,5,6.4),(2.6,1.6,4,3.1),(3.6,0,5,1.7)],
    'S': [(0.4,5.8,4.8,7),(0,3.6,1.2,6.4),(0.4,3,4.4,4.1),(3.6,0.6,4.8,3.4),(0,0,4.4,1.2)],
    'T': [(0,5.8,5,7),(1.9,0,3.1,7)],
    'U': [(0,0.6,1.2,7),(3.8,0.6,5,7),(0.6,0,4.4,1.2)],
    'V': [(0,3.2,1.2,7),(3.8,3.2,5,7),(0.9,1.2,2.1,3.5),(2.9,1.2,4.1,3.5),(1.8,0,3.2,1.6)],
    'W': [(0,0.6,1.2,7),(4.8,0.6,6,7),(1.2,0,2.4,2.8),(2.4,2.4,3.6,4.6),(3.6,0,4.8,2.8)],
    'X': [(0,5.2,1.4,7),(3.6,5.2,5,7),(1.2,3.8,2.5,5.4),(2.5,3.8,3.8,5.4),(1.8,2.6,3.2,4.4),(1.2,1.4,2.5,3),(2.5,1.4,3.8,3),(0,0,1.4,1.8),(3.6,0,5,1.8)],
    'Y': [(0,4.2,1.2,7),(3.8,4.2,5,7),(1.1,2.8,3.9,4.4),(1.9,0,3.1,3.4)],
    'Z': [(0,5.8,4.8,7),(0,0,4.8,1.2),(3.1,4.2,4.6,5.8),(1.6,2.6,3.2,4.4),(0.2,1.2,1.8,2.8)],
    '0': [(0,0.6,1.2,6.4),(3.6,0.6,4.8,6.4),(0.6,5.8,4.2,7),(0.6,0,4.2,1.2),(1.8,2.6,3,4.2)],
    '1': [(1.5,0,2.7,7),(0.4,0,3.8,1.1),(0.5,5.2,2,6.4)],
    '2': [(0.4,5.8,4.4,7),(3.6,3.6,4.8,6.4),(0.4,3,4.4,4.1),(0,0,1.2,3.4),(0,0,4.8,1.2)],
    '3': [(0.2,5.8,4.4,7),(3.6,0.6,4.8,6.4),(1.2,3,4.4,4.1),(0.2,0,4.4,1.2)],
    '4': [(0,3,1.2,7),(0,2.6,4.8,3.8),(3.4,0,4.6,7)],
    '5': [(0,5.8,4.8,7),(0,3.4,1.2,7),(0,3.2,4.4,4.3),(3.6,0.6,4.8,3.6),(0,0,4.4,1.2)],
    '6': [(0,0.6,1.2,6.4),(0.6,5.8,4.6,7),(0.6,3.2,4.4,4.3),(3.6,0.6,4.8,3.6),(0.6,0,4.4,1.2)],
    '7': [(0,5.8,4.8,7),(3.3,3.8,4.6,6),(2.2,1.8,3.5,4),(1.2,0,2.5,2)],
    '8': [(0,0.6,1.2,6.4),(3.6,0.6,4.8,6.4),(0.6,5.8,4.2,7),(0.6,3,4.2,4.1),(0.6,0,4.2,1.2)],
    '9': [(3.6,0.6,4.8,6.4),(0,3.4,1.2,6.4),(0.6,5.8,4.2,7),(0.6,3.2,4.4,4.3),(0.4,0,4.2,1.2)],
    ' ': [], '-': [(0.4,3,3.2,4.1)], '+': [(0.4,3,3.8,4.1),(1.6,1.4,2.6,5.6)], '.': [(0.5,0,1.7,1.2)],
    '!': [(0.5,2.2,1.7,7),(0.5,0,1.7,1.2)], '/': [(0.2,0,1.4,2.4),(1.3,2.2,2.5,4.8),(2.4,4.6,3.6,7)],
    '&': [(0.3,0.6,1.4,3.4),(0.6,3.8,1.7,6.4),(0.8,5.8,3.6,7),(0.8,3.2,3.8,4.2),(0.8,0,4,1.1),(2.8,3.8,3.8,6.4),(3.4,0,4.6,2.4)],
    '%': [(0.2,4.8,1.8,6.6),(3,0.4,4.6,2.2),(0.4,0,1.5,2.2),(1.8,2.2,3,4.6),(3.2,4.6,4.4,7)],
    '*': [(0.8,2.8,2.2,4.2)],
}


def char_width(ch):
    if ch in ('M', 'W'): return 6.0
    if ch == 'I': return 3.6
    if ch in (' ', '-', '+'): return 3.2
    if ch in ('.', '!', '*'): return 2.4
    if ch == '/': return 3.8
    return 5.0


def draw_vector_text(x, y, text, scale=2.0, color=COL_IVORY, tracking=1.4, shadow=None, align='left'):
    upper = text.upper()
    total_w = sum((char_width(ch) + tracking) * scale for ch in upper) - tracking * scale if upper else 0.0
    start_x = x - total_w * 0.5 if align == 'center' else (x - total_w if align == 'right' else x)
    passes = [(start_x + max(1.5, scale * 0.8), y - max(1.5, scale * 0.8), shadow), (start_x, y, color)] if shadow else [(start_x, y, color)]
    for px, py, col in passes:
        glColor3f(*col)
        cursor_x = px
        for ch in upper:
            for x1, y1, x2, y2 in FONT_STROKES.get(ch, ()):
                glVertex3f(cursor_x + x1 * scale, py + y1 * scale, 0.0)
                glVertex3f(cursor_x + x2 * scale, py + y1 * scale, 0.0)
                glVertex3f(cursor_x + x2 * scale, py + y2 * scale, 0.0)
                glVertex3f(cursor_x + x1 * scale, py + y2 * scale, 0.0)
            cursor_x += (char_width(ch) + tracking) * scale


# clickable menu button rectangles
def title_rect(idx):
    x1 = WINDOW_W * 0.5 - 430.0 + idx * 215.0 + 10.0
    return (x1, 74.0, x1 + 195.0, 130.0)


def pause_rect(idx):
    cx = WINDOW_W * 0.5
    top_y = 466.0 - idx * 54.0
    return (cx - 150.0, top_y - 40.0, cx + 150.0, top_y)


def end_rect(idx):
    cx = WINDOW_W * 0.5
    top_y = 282.0 - idx * 60.0
    return (cx - 155.0, top_y - 44.0, cx + 155.0, top_y)


def upgrade_rect(idx):
    cx = WINDOW_W * 0.5
    top_y = 472.0 - idx * 108.0
    return (cx - 420.0, top_y - 84.0, cx + 420.0, top_y)


def portfolio_rect():
    cx = WINDOW_W * 0.5
    name = CREDITS[0]
    name_w = sum((char_width(ch) + 2.4) * 2.7 for ch in name) - 2.4 * 2.7
    y = WINDOW_H - 318
    return (cx - name_w * 0.5 - 10.0, y - 8.0, cx + name_w * 0.5 + 34.0, y + 26.0)


# enemy spawning and ai (lancers, shield golems, laser turrets, and montu)
def make_enemy(kind, x, y, hp, radius, **extra):
    enemy = {
        'kind': kind, 'x': x, 'y': y, 'angle': 180.0, 'hp': hp, 'max_hp': hp, 'radius': radius,
        'alive': True, 'is_boss': False, 'state': 'chase', 'timer': random.uniform(0.7, 1.5),
        'windup_prog': 0.0, 'anim': 0.0, 'hit_flash': 0.0, 'stun_timer': 0.0,
        'knock_vx': 0.0, 'knock_vy': 0.0, 'knock_timer': 0.0,
        'echo_mark': 0.0, 'player_mark': 0.0, 'shock_cd': 0.0, 'spike_cd': 0.0,
        'charge_dx': 0.0, 'charge_dy': -1.0,
        'shielded': False, 'phase2': False, 'attack_cd': 1.4,
        'beam_timer': 0.0, 'beam_angle': 180.0, 'slam_timer': 0.0,
    }
    enemy.update(extra)
    return enemy


def setup_enemies(game):
    floor = game['floor']
    game['enemies'], game['boss_pillars'], game['beams'], game['orbs'], game['shockwaves'] = [], [], [], [], []
    if game['is_boss']:
        boss_hp = 430.0 * (1.0 + 0.20 * max(0, floor // 3 - 1))
        game['enemies'].append(make_enemy('boss', 0.0, 180.0, boss_hp, 46.0, is_boss=True))
        return

    boxes = get_solid_boxes(game)
    hp_scale = 1.0 + (floor - 1) * 0.14

    def find_spot(min_y=-120.0):
        for _ in range(25):
            x, y = random.uniform(-410.0, 410.0), random.uniform(min_y, 350.0)
            if math.hypot(x - game['spawn'][0], y - game['spawn'][1]) < 240.0:
                continue
            if all(not (bx1 - 38 <= x <= bx2 + 38 and by1 - 38 <= y <= by2 + 38) for bx1, by1, bx2, by2 in boxes):
                return x, y
        return random.uniform(-200.0, 200.0), 120.0

    for _ in range(min(4, 1 + floor)):
        x, y = find_spot()
        game['enemies'].append(make_enemy('lancer', x, y, 54.0 * hp_scale, 20.0))
    for _ in range(min(2, 1 + floor // 3)):
        x, y = find_spot(-20.0)
        game['enemies'].append(make_enemy('golem', x, y, 105.0 * hp_scale, 28.0))
    if floor >= 2:
        for idx, (tx, ty) in enumerate(((-360.0, -320.0), (360.0, -320.0))[:min(2, floor - 1)]):
            game['enemies'].append(make_enemy('turret', tx, ty, 64.0 * hp_scale, 24.0, base_angle=320.0 if tx < 0 else 40.0, offset=idx * 2.1, orb_cd=2.6 + idx * 0.7))


# enemies slightly prefer chasing nearby clones so players can flank them
def pick_enemy_target(game, ex, ey):
    player = game['player']
    best_x, best_y = player['x'], player['y']
    best_dist = math.hypot(best_x - ex, best_y - ey)
    for clone in game['clones']:
        dist = math.hypot(clone['x'] - ex, clone['y'] - ey) * 0.82
        if dist < best_dist:
            best_x, best_y, best_dist = clone['x'], clone['y'], dist
    return best_x, best_y


def spawn_fire_orb(game, ox, oy, ang, speed=280.0):
    rad = math.radians(ang)
    game['orbs'].append({
        'x': ox - math.sin(rad) * 26.0, 'y': oy + math.cos(rad) * 26.0,
        'vx': -math.sin(rad) * speed, 'vy': math.cos(rad) * speed,
        'radius': 11.0, 'parried': False, 'life': 3.4,
    })


def update_enemies(game, dt):
    player = game['player']
    boxes = get_solid_boxes(game)
    game['beams'] = []

    for pillar in game['boss_pillars']:
        pillar['hit_flash'] = max(0.0, pillar['hit_flash'] - dt)

    for enemy in game['enemies']:
        if not enemy['alive']:
            continue
        for key in ('hit_flash', 'stun_timer', 'echo_mark', 'player_mark', 'shock_cd', 'spike_cd'):
            enemy[key] = max(0.0, enemy[key] - dt)
        if enemy['knock_timer'] > 0.0:
            step = min(enemy['knock_timer'], dt)
            enemy['knock_timer'] -= step
            enemy['x'], enemy['y'] = move_circle(game, enemy['x'], enemy['y'], enemy['knock_vx'] * step, enemy['knock_vy'] * step, enemy['radius'], boxes)
        if enemy['stun_timer'] > 0.0:
            continue

        tx, ty = pick_enemy_target(game, enemy['x'], enemy['y'])
        dist = math.hypot(tx - enemy['x'], ty - enemy['y'])
        ang_target = angle_to(enemy['x'], enemy['y'], tx, ty)

        if enemy['is_boss']:
            # phase 2 triggers below 55% hp and raises 3 shield pillars
            if not enemy['phase2'] and enemy['hp'] <= enemy['max_hp'] * 0.55:
                enemy['phase2'] = True
                game['boss_pillars'] = [
                    {'x': px, 'y': py, 'hp': 48.0, 'alive': True, 'hit_flash': 0.0}
                    for px, py in ((-330.0, -250.0), (330.0, -250.0), (0.0, 340.0))
                ]
                game['intro_timer'], game['intro_max'] = 2.2, 2.2
                game['intro_title'], game['intro_sub'], game['intro_color'] = 'BOSS SHIELDED', 'BREAK THE 3 PILLARS', COL_GOLD
            enemy['shielded'] = any(p['alive'] for p in game['boss_pillars'])

            if enemy['beam_timer'] > 0.0:
                enemy['beam_timer'] -= dt
                enemy['beam_angle'] = (enemy['beam_angle'] + dt * 50.0) % 360.0
                enemy['angle'] = enemy['beam_angle']
                for offset in (-32.0, 32.0):
                    rad = math.radians(enemy['beam_angle'] + offset)
                    hx, hy = cast_ray(enemy['x'], enemy['y'], -math.sin(rad), math.cos(rad), boxes)
                    game['beams'].append((enemy['x'], enemy['y'], hx, hy, 58.0, 6.2))
                    if point_segment_dist(player['x'], player['y'], enemy['x'], enemy['y'], hx, hy) < PLAYER_RADIUS + 4.0:
                        damage_player(game, 1, enemy['x'], enemy['y'], 'Hit by Montu Beams')
                continue

            if enemy['slam_timer'] > 0.0:
                enemy['slam_timer'] -= dt
                if enemy['slam_timer'] <= 0.0:
                    game['shockwaves'].append({'x': enemy['x'], 'y': enemy['y'], 'radius': 36.0, 'max_radius': 410.0, 'speed': 380.0, 'color': (0.98, 0.28, 0.14), 'friendly': False})
                    game['trauma'] = min(1.0, game['trauma'] + 0.45)
                continue

            enemy['angle'] = (enemy['angle'] + angle_diff(enemy['angle'], ang_target) * min(1.0, dt * 4.5)) % 360.0
            if dist > 95.0:
                enemy['x'], enemy['y'] = move_circle(game, enemy['x'], enemy['y'], ((tx - enemy['x']) / dist) * 108.0 * dt, ((ty - enemy['y']) / dist) * 108.0 * dt, enemy['radius'], boxes)
                enemy['anim'] += dt * 5.0

            enemy['attack_cd'] -= dt
            if enemy['attack_cd'] <= 0.0:
                roll = random.random()
                if roll < 0.36:
                    enemy['slam_timer'], enemy['attack_cd'] = 0.85, 2.4
                elif roll < 0.70:
                    for offset in (-30.0, -15.0, 0.0, 15.0, 30.0):
                        spawn_fire_orb(game, enemy['x'], enemy['y'], ang_target + offset, 300.0)
                    enemy['attack_cd'] = 2.1
                else:
                    enemy['beam_timer'], enemy['beam_angle'], enemy['attack_cd'] = 2.5, ang_target - 45.0, 2.6

        elif enemy['kind'] == 'lancer':
            # chase player, telegraph a line, then dash forward
            if enemy['state'] == 'chase':
                enemy['angle'] = (enemy['angle'] + angle_diff(enemy['angle'], ang_target) * min(1.0, dt * 8.0)) % 360.0
                if dist > 45.0:
                    enemy['x'], enemy['y'] = move_circle(game, enemy['x'], enemy['y'], ((tx - enemy['x']) / dist) * 152.0 * dt, ((ty - enemy['y']) / dist) * 152.0 * dt, enemy['radius'], boxes)
                    enemy['anim'] += dt * 8.0
                enemy['timer'] -= dt
                if dist < 265.0 and enemy['timer'] <= 0.0:
                    enemy['state'], enemy['angle'], enemy['timer'] = 'windup', ang_target, 0.48
                    rad = math.radians(ang_target)
                    enemy['charge_dx'], enemy['charge_dy'] = -math.sin(rad), math.cos(rad)
            elif enemy['state'] == 'windup':
                enemy['timer'] -= dt
                if enemy['timer'] <= 0.0:
                    enemy['state'], enemy['timer'] = 'charge', 0.34
            else:
                enemy['timer'] -= dt
                enemy['x'], enemy['y'] = move_circle(game, enemy['x'], enemy['y'], enemy['charge_dx'] * 520.0 * dt, enemy['charge_dy'] * 520.0 * dt, enemy['radius'], boxes)
                if enemy['timer'] <= 0.0:
                    enemy['state'], enemy['timer'] = 'chase', random.uniform(1.3, 2.0)

        elif enemy['kind'] == 'golem':
            # slow armored pursuer with heavy close-range ground slam
            if enemy['state'] == 'windup':
                enemy['timer'] -= dt
                enemy['windup_prog'] = 1.0 - max(0.0, enemy['timer'] / 0.72)
                if enemy['timer'] <= 0.0:
                    enemy['state'], enemy['timer'] = 'chase', 2.0
                    spawn_particles(game, enemy['x'], enemy['y'], 16.0, (1.0, 0.54, 0.16), 12, 220.0)
                    if math.hypot(player['x'] - enemy['x'], player['y'] - enemy['y']) < 100.0:
                        damage_player(game, 1, enemy['x'], enemy['y'], 'Crushed by a Shield Golem')
            else:
                enemy['angle'] = (enemy['angle'] + angle_diff(enemy['angle'], ang_target) * min(1.0, dt * 2.4)) % 360.0
                if dist > 68.0:
                    enemy['x'], enemy['y'] = move_circle(game, enemy['x'], enemy['y'], ((tx - enemy['x']) / dist) * 92.0 * dt, ((ty - enemy['y']) / dist) * 92.0 * dt, enemy['radius'], boxes)
                    enemy['anim'] += dt * 4.5
                enemy['timer'] -= dt
                if dist < 112.0 and enemy['timer'] <= 0.0:
                    enemy['state'], enemy['timer'], enemy['windup_prog'] = 'windup', 0.72, 0.0

        elif enemy['kind'] == 'turret':
            # periodic sweeping laser beam plus parryable fireballs
            phase = (game['sim_time'] + enemy['offset']) % LASER_CYCLE
            enemy['angle'] = (enemy['base_angle'] + math.sin(game['sim_time'] * 0.75) * 28.0) % 360.0
            if phase >= 2.8:
                rad = math.radians(enemy['angle'])
                hx, hy = cast_ray(enemy['x'], enemy['y'], -math.sin(rad), math.cos(rad), boxes)
                game['beams'].append((enemy['x'], enemy['y'], hx, hy, 46.0, 4.0))
                if point_segment_dist(player['x'], player['y'], enemy['x'], enemy['y'], hx, hy) < PLAYER_RADIUS + 2.0:
                    damage_player(game, 1, enemy['x'], enemy['y'], 'Hit by a Laser Turret')
            enemy['orb_cd'] -= dt
            if enemy['orb_cd'] <= 0.0:
                enemy['orb_cd'] = 3.1
                spawn_fire_orb(game, enemy['x'], enemy['y'], angle_to(enemy['x'], enemy['y'], player['x'], player['y']), 265.0)

        if enemy['kind'] != 'turret' and math.hypot(player['x'] - enemy['x'], player['y'] - enemy['y']) < PLAYER_RADIUS + enemy['radius'] - 4.0:
            damage_player(game, 1, enemy['x'], enemy['y'], 'Defeated by Montu' if enemy['is_boss'] else 'Defeated by a Guardian')

    # update fireballs and parried reflections
    kept_orbs = []
    for orb in game['orbs']:
        orb['life'] -= dt
        if orb['life'] <= 0.0:
            continue
        nx, ny = orb['x'] + orb['vx'] * dt, orb['y'] + orb['vy'] * dt
        if abs(nx) > ARENA_HALF - 14.0 or abs(ny) > ARENA_HALF - 14.0 or any(bx1 <= nx <= bx2 and by1 <= ny <= by2 for bx1, by1, bx2, by2 in boxes):
            spawn_particles(game, orb['x'], orb['y'], 44.0, (1.0, 0.50, 0.16), 5, 140.0)
            continue
        orb['x'], orb['y'] = nx, ny
        if orb['parried']:
            hit = False
            for enemy in game['enemies']:
                if enemy['alive'] and math.hypot(enemy['x'] - nx, enemy['y'] - ny) < enemy['radius'] + orb['radius'] + 6.0:
                    hit_enemy(game, enemy, 56.0, nx - orb['vx'], ny - orb['vy'], 300.0, is_parry=True, tag='PARRY!')
                    hit = True
                    break
            if hit:
                continue
        elif math.hypot(player['x'] - nx, player['y'] - ny) < PLAYER_RADIUS + orb['radius'] - 2.0:
            if damage_player(game, 1, nx, ny, 'Hit by a Fireball'):
                continue
        kept_orbs.append(orb)
    game['orbs'] = kept_orbs

    # expand shockwave rings from boss slams and clone bombs
    kept_waves = []
    for wave in game['shockwaves']:
        wave['radius'] += wave['speed'] * dt
        if wave['radius'] >= wave['max_radius']:
            continue
        if not wave['friendly'] and abs(math.hypot(player['x'] - wave['x'], player['y'] - wave['y']) - wave['radius']) < 17.0:
            damage_player(game, 1, wave['x'], wave['y'], 'Hit by Boss Shockwave')
        kept_waves.append(wave)
    game['shockwaves'] = kept_waves


# queue 3d enemy models, beams, and fireballs
def queue_enemies(game, draw_queue, eye, fwd):
    for enemy in game['enemies']:
        if not enemy['alive']:
            continue
        x, y, ang = enemy['x'], enemy['y'], enemy['angle']
        flash, stunned = enemy['hit_flash'] > 0.0, enemy['stun_timer'] > 0.0
        bob = abs(math.sin(enemy['anim'])) * 4.0

        if enemy['kind'] == 'lancer':
            col = (1, 0.94, 0.85) if flash else ((0.35, 0.85, 1.0) if stunned else (0.72, 0.28, 0.20))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 15.0, (x, y, 15.0, 9.0, 9.0, 15.0, ang, scale_color(col, 0.72), flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 42.0 + bob, (x, y, 42.0 + bob, 13.0, 10.0, 16.0, ang, col, flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 66.0 + bob, (x, y, 66.0 + bob, 8.5, 8.5, 8.5, ang, COL_GOLD, flash))
            sx, sy, sz = local_to_world(x, y, 0.0, ang, 14.0, 28.0, 42.0 + bob)
            add_draw_item(draw_queue, eye, fwd, 0, sx, sy, sz, (sx, sy, sz, 3.0, 26.0, 3.0, ang, (1.0, 0.56, 0.14) if enemy['state'] == 'windup' else COL_IVORY, True))
        elif enemy['kind'] == 'golem':
            col = (1, 0.94, 0.86) if flash else ((0.40, 0.82, 0.96) if stunned else (0.36, 0.34, 0.40))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 52.0 + bob, (x, y, 52.0 + bob, 21.0, 15.0, 22.0, ang, col, flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 83.0 + bob, (x, y, 83.0 + bob, 12.0, 12.0, 11.0, ang, scale_color(col, 0.85), flash))
            shx, shy, shz = local_to_world(x, y, 0.0, ang, 0.0, 23.0, 48.0 + bob)
            add_draw_item(draw_queue, eye, fwd, 0, shx, shy, shz, (shx, shy, shz, 26.0, 5.5, 30.0, ang, (0.86, 0.62, 0.22), flash))
            cx, cy, cz = local_to_world(x, y, 0.0, ang, 0.0, -18.0, 54.0 + bob)
            add_draw_item(draw_queue, eye, fwd, 2, cx, cy, cz, (cx, cy, cz, 10.5, (1.0, 0.68, 0.14)), -2.0)
        elif enemy['kind'] == 'turret':
            col = (1, 0.92, 0.84) if flash else (0.34, 0.30, 0.36)
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 26.0, (x, y, 26.0, 20.0, 20.0, 26.0, 0.0, col, flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 62.0, (x, y, 62.0, 14.0, 14.0, 14.0, ang, scale_color(col, 1.2), flash))
            add_draw_item(draw_queue, eye, fwd, 2, x, y, 82.0, (x, y, 82.0, 11.5, (1.0, 0.34, 0.14)), -2.0)
        elif enemy['is_boss']:
            armor = (1, 0.92, 0.85) if flash else (0.18, 0.15, 0.20)
            for side in (-20.0, 20.0):
                lx, ly, lz = local_to_world(x, y, 0.0, ang, side, 0.0, 24.0)
                add_draw_item(draw_queue, eye, fwd, 0, lx, ly, lz, (lx, ly, lz, 12.0, 14.0, 24.0, ang, armor, flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 74.0 + bob, (x, y, 74.0 + bob, 34.0, 22.0, 32.0, ang, armor, flash))
            for side in (-42.0, 42.0):
                px, py, pz = local_to_world(x, y, 0.0, ang, side, 0.0, 96.0 + bob)
                add_draw_item(draw_queue, eye, fwd, 0, px, py, pz, (px, py, pz, 14.0, 18.0, 14.0, ang, COL_RED, flash))
            add_draw_item(draw_queue, eye, fwd, 0, x, y, 120.0 + bob, (x, y, 120.0 + bob, 19.0, 18.0, 18.0, ang, armor, flash))
            vx, vy, vz = local_to_world(x, y, 0.0, ang, 0.0, 19.0, 122.0 + bob)
            add_draw_item(draw_queue, eye, fwd, 0, vx, vy, vz, (vx, vy, vz, 15.0, 3.0, 5.5, ang, (1.0, 0.18, 0.14), True), -2.0)
            cx, cy, cz = local_to_world(x, y, 0.0, ang, 0.0, 22.0, 76.0 + bob)
            add_draw_item(draw_queue, eye, fwd, 2, cx, cy, cz, (cx, cy, cz, 14.0, COL_TEAL if enemy['shielded'] else (1.0, 0.34, 0.14)), -3.0)

    for x1, y1, x2, y2, z, rad in game['beams']:
        add_draw_item(draw_queue, eye, fwd, 3, (x1 + x2) * 0.5, (y1 + y2) * 0.5, z, (x1, y1, z, x2, y2, z, rad, rad, (1.0, 0.18, 0.14)), -5.0)
    for orb in game['orbs']:
        add_draw_item(draw_queue, eye, fwd, 2, orb['x'], orb['y'], 44.0, (orb['x'], orb['y'], 44.0, orb['radius'], COL_TEAL if orb['parried'] else (1.0, 0.36, 0.14)), -3.0)


# camera (title orbit, map overview, or smooth action follow)
def get_camera(game):
    elapsed = game['elapsed']
    if game['mode'] in (MODE_TITLE, MODE_CREDITS) or (game['mode'] == MODE_CONTROLS and game['controls_return'] == MODE_TITLE):
        return (math.sin(elapsed * 0.22) * 145.0, -830.0, 445.0), (0.0, 45.0, 40.0), FOV_Y

    shake = game['trauma'] * game['trauma'] * 16.0
    jx, jy = math.sin(elapsed * 38.0) * shake, math.sin(elapsed * 47.0 + 1.1) * shake
    if game['cam_mode'] == 1:
        yaw_rad, pitch_rad = math.radians(game['cam_yaw']), math.radians(76.0)
        horiz = 1320.0 * math.cos(pitch_rad)
        return (math.sin(yaw_rad) * horiz + jx, -25.0 - math.cos(yaw_rad) * horiz + jy, 1320.0 * math.sin(pitch_rad)), (0.0, -25.0, 0.0), FOV_Y

    yaw_rad = math.radians(game['cam_yaw'])
    pitch_rad = math.radians(max(44.0, min(72.0, game['cam_pitch'])))
    horiz = 745.0 * math.cos(pitch_rad)
    fx, fy = game['cam_follow_x'], game['cam_follow_y']
    return (fx + math.sin(yaw_rad) * horiz + jx, fy - math.cos(yaw_rad) * horiz + jy, 44.0 + 745.0 * math.sin(pitch_rad)), (fx, fy + 10.0, 18.0), FOV_Y + game['fov_kick']


def _ui_quad(x1, y1, x2, y2, color):
    glColor3f(*color); glVertex3f(x1, y1, 0); glVertex3f(x2, y1, 0); glVertex3f(x2, y2, 0); glVertex3f(x1, y2, 0)


def _ui_diamond(cx, cy, rx, ry, color):
    glColor3f(*color); glVertex3f(cx, cy + ry, 0); glVertex3f(cx + rx, cy, 0); glVertex3f(cx, cy - ry, 0); glVertex3f(cx - rx, cy, 0)


def _ui_divider(cx, y, half_w, line_col=COL_GOLD_DIM, gem_col=COL_GOLD):
    _ui_quad(cx - half_w, y - 1, cx - 14, y + 1, line_col)
    _ui_quad(cx + 14, y - 1, cx + half_w, y + 1, line_col)
    _ui_diamond(cx, y, 6.5, 6.5, gem_col)


def _ui_ext_link_icon(x, y, size, color):
    t = max(1.6, size * 0.16)
    # open square frame (bottom, left, partial top, partial right)
    _ui_quad(x, y, x + size * 0.78, y + t, color)
    _ui_quad(x, y, x + t, y + size * 0.78, color)
    _ui_quad(x, y + size * 0.78 - t, x + size * 0.42, y + size * 0.78, color)
    _ui_quad(x + size * 0.78 - t, y, x + size * 0.78, y + size * 0.42, color)
    # top-right arrowhead and diagonal shaft
    _ui_quad(x + size * 0.50, y + size - t, x + size, y + size, color)
    _ui_quad(x + size - t, y + size * 0.50, x + size, y + size, color)
    for step in range(4):
        frac = step / 4.0
        px = x + size * (0.42 + frac * 0.42)
        py = y + size * (0.42 + frac * 0.42)
        _ui_quad(px, py, px + t * 1.1, py + t * 1.1, color)


def to_roman(num):
    out = ''
    for val, sym in ((10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while num >= val:
            out += sym
            num -= val
    return out


# 2d menus and overlays
def draw_ui(game):
    mode = game['mode']
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glBegin(GL_QUADS)

    if mode == MODE_TITLE:
        cx, sel = WINDOW_W * 0.5, game['menu_idx'] % len(TITLE_ITEMS)
        _ui_quad(cx - 84, WINDOW_H - 73, cx - 24, WINDOW_H - 71, COL_GOLD_DIM)
        _ui_quad(cx + 24, WINDOW_H - 73, cx + 84, WINDOW_H - 71, COL_GOLD_DIM)
        _ui_diamond(cx, WINDOW_H - 72, 16, 16, COL_TERRA)
        _ui_diamond(cx, WINDOW_H - 72, 10, 10, COL_GOLD)
        _ui_diamond(cx, WINDOW_H - 72, 4.5, 4.5, COL_TEAL)
        draw_vector_text(cx, WINDOW_H - 166, 'ECHOES', 8.0, COL_GOLD, 3.0, COL_SHADOW, 'center')
        _ui_divider(cx, WINDOW_H - 184, 240, COL_GOLD_DIM, COL_TERRA)
        draw_vector_text(cx, WINDOW_H - 220, 'OF THE LOST TEMPLE', 2.4, COL_IVORY, 3.2, COL_SHADOW, 'center')
        _ui_quad(cx - 445, 68, cx + 445, 136, COL_UMBER)
        _ui_quad(cx - 445, 134, cx + 445, 137, COL_GOLD_DIM)
        _ui_quad(cx - 445, 67, cx + 445, 70, COL_TERRA)
        for idx, label in enumerate(TITLE_ITEMS):
            x1, y1, x2, y2 = title_rect(idx)
            mx = (x1 + x2) * 0.5
            if idx == sel:
                _ui_quad(x1, y1, x2, y2, COL_SAND_HI); _ui_quad(x1, y1, x2, y1 + 2.5, COL_GOLD); _ui_diamond(mx, y2 + 4, 5.5, 5.5, COL_GOLD)
                draw_vector_text(mx, y1 + 20, label, 2.1, COL_GOLD, 2.0, COL_SHADOW, 'center')
            else:
                draw_vector_text(mx, y1 + 20, label, 1.95, COL_IVORY, 1.8, COL_SHADOW, 'center')

    elif mode == MODE_CREDITS:
        cx = WINDOW_W * 0.5
        _ui_quad(cx - 340, 44, cx + 340, WINDOW_H - 44, COL_UMBER)
        _ui_quad(cx - 340, WINDOW_H - 47, cx + 340, WINDOW_H - 43, COL_GOLD)
        _ui_quad(cx - 340, 43, cx + 340, 46, COL_TERRA)
        draw_vector_text(cx, WINDOW_H - 124, 'CREDITS', 3.8, COL_GOLD, 3.0, COL_SHADOW, 'center')
        _ui_divider(cx, WINDOW_H - 148, 200)
        draw_vector_text(cx, WINDOW_H - 216, 'CREATED BY', 1.8, COL_DUST, 2.8, align='center')
        for idx, name in enumerate(CREDITS):
            y = WINDOW_H - 318 - idx * 82
            if idx == 0:
                px1, py1, px2, py2 = portfolio_rect()
                hovered = inside_rect(game['mouse_x'], game['mouse_y'], (px1, py1, px2, py2))
                icon_col = (0.50, 1.00, 1.00) if hovered else COL_TEAL
                name_col = icon_col if hovered else COL_IVORY
                draw_vector_text(cx, y, name, 2.7, name_col, 2.4, COL_SHADOW, 'center')
                name_w = sum((char_width(ch) + 2.4) * 2.7 for ch in name) - 2.4 * 2.7
                _ui_ext_link_icon(cx + name_w * 0.5 + 12.0, y + 2.0, 15.0, icon_col)
                if hovered:
                    _ui_quad(cx - name_w * 0.5, y - 5.0, cx + name_w * 0.5, y - 3.0, icon_col)
            else:
                draw_vector_text(cx, y, name, 2.7, COL_IVORY, 2.4, COL_SHADOW, 'center')
            if idx < len(CREDITS) - 1:
                _ui_diamond(cx, y - 34, 4, 4, COL_GOLD_DIM)
        bx1, by1, bx2, by2 = BACK_BTN
        _ui_quad(bx1, by1, bx2, by2, COL_SAND_HI); _ui_quad(bx1, by1, bx2, by1 + 2.5, COL_GOLD)
        draw_vector_text((bx1 + bx2) * 0.5, by1 + 15, 'BACK', 2.1, COL_GOLD, 2.2, align='center')

    elif mode == MODE_CONTROLS:
        if game['controls_return'] == MODE_PAUSE:
            _draw_hud(game)
        cx = WINDOW_W * 0.5
        _ui_quad(cx - 420, 44, cx + 420, WINDOW_H - 44, COL_UMBER)
        _ui_quad(cx - 420, WINDOW_H - 47, cx + 420, WINDOW_H - 43, COL_GOLD)
        _ui_quad(cx - 420, 43, cx + 420, 46, COL_TERRA)
        draw_vector_text(cx, WINDOW_H - 114, 'CONTROLS', 3.6, COL_GOLD, 3.0, COL_SHADOW, 'center')
        _ui_divider(cx, WINDOW_H - 136, 230)
        rows = (
            ('W A S D', 'MOVE'), ('L-CLICK', 'SWORD & PARRY'),
            ('R-CLICK', 'THROW DISC'), ('SPACE', 'DASH'),
            ('T', 'TIME CLONE'), ('Q', 'CLONE SWAP'),
            ('C', 'MAP VIEW'), ('ESC / P', 'PAUSE'),
        )
        for idx, (key_lbl, action_lbl) in enumerate(rows):
            bx, by = cx - 355 + (idx % 2) * 380, WINDOW_H - 222 - (idx // 2) * 72
            _ui_quad(bx, by, bx + 132, by + 40, COL_SAND); _ui_quad(bx, by, bx + 132, by + 2.5, COL_GOLD_DIM)
            draw_vector_text(bx + 66, by + 13, key_lbl, 1.7, COL_GOLD, 1.4, align='center')
            draw_vector_text(bx + 152, by + 13, action_lbl, 1.85, COL_IVORY, 1.5)
        _ui_divider(cx, 206, 290)
        _ui_diamond(cx - 310, 164, 8, 10, CRYSTAL_COLORS[0])
        draw_vector_text(cx - 286, 158, 'USE YOUR CLONE TO HOLD SWITCHES & GRAB CRYSTALS', 1.45, COL_IVORY, 1.3)
        _ui_diamond(cx - 310, 130, 8, 10, COL_TEAL)
        draw_vector_text(cx - 286, 124, 'HIT WITH YOUR CLONE FOR 2X COMBO DAMAGE', 1.45, COL_TEAL, 1.3)
        bx1, by1, bx2, by2 = BACK_BTN
        _ui_quad(bx1, by1, bx2, by2, COL_SAND_HI); _ui_quad(bx1, by1, bx2, by1 + 2.5, COL_GOLD)
        draw_vector_text((bx1 + bx2) * 0.5, by1 + 15, 'BACK', 2.1, COL_GOLD, 2.2, align='center')

    else:
        _draw_hud(game)
        cx = WINDOW_W * 0.5
        if mode == MODE_PAUSE:
            sel = game['menu_idx'] % len(PAUSE_ITEMS)
            _ui_quad(cx - 220, 165, cx + 220, 590, COL_UMBER)
            _ui_quad(cx - 220, 587, cx + 220, 591, COL_GOLD)
            _ui_quad(cx - 220, 164, cx + 220, 167, COL_TERRA)
            draw_vector_text(cx, 520, 'PAUSED', 3.5, COL_GOLD, 2.8, COL_SHADOW, 'center')
            _ui_divider(cx, 498, 145)
            for idx, label in enumerate(PAUSE_ITEMS):
                if label == 'FULLSCREEN' and game['fullscreen']:
                    label = 'WINDOWED'
                x1, y1, x2, y2 = pause_rect(idx)
                if idx == sel:
                    _ui_quad(x1, y1, x2, y2, COL_SAND_HI); _ui_quad(x1, y1, x2, y1 + 2, COL_GOLD)
                    draw_vector_text(cx, y1 + 12, label, 2.0, COL_GOLD, 2.0, align='center')
                else:
                    draw_vector_text(cx, y1 + 12, label, 1.85, COL_IVORY, 1.8, align='center')
        elif mode == MODE_UPGRADE:
            _ui_quad(cx - 470, 118, cx + 470, WINDOW_H - 118, COL_UMBER)
            _ui_quad(cx - 470, WINDOW_H - 121, cx + 470, WINDOW_H - 117, COL_GOLD)
            _ui_quad(cx - 470, 117, cx + 470, 120, COL_TERRA)
            draw_vector_text(cx, WINDOW_H - 182, 'CHOOSE AN UPGRADE', 3.2, COL_GOLD, 2.6, COL_SHADOW, 'center')
            _ui_divider(cx, WINDOW_H - 204, 230)
            for idx, item in enumerate(game['upgrade_choices']):
                x1, y1, x2, y2 = upgrade_rect(idx)
                mid_y = (y1 + y2) * 0.5
                _ui_quad(x1, y1, x2, y2, COL_SAND); _ui_quad(x1, y1, x1 + 6, y2, item['color']); _ui_quad(x1, y1, x2, y1 + 1.5, COL_GOLD_DIM)
                _ui_quad(x1 + 22, mid_y - 18, x1 + 66, mid_y + 18, COL_UMBER)
                draw_vector_text(x1 + 44, mid_y - 7, f'{idx + 1}', 2.1, COL_GOLD, 1.4, align='center')
                _ui_diamond(x1 + 106, mid_y, 16, 20, item['color']); _ui_diamond(x1 + 106, mid_y, 6.5, 8.5, COL_IVORY)
                draw_vector_text(x1 + 148, mid_y + 8, item['name'], 2.3, COL_GOLD, 1.8, COL_SHADOW)
                draw_vector_text(x1 + 148, mid_y - 20, item['desc'], 1.6, COL_IVORY, 1.4)
        elif mode in (MODE_GAME_OVER, MODE_VICTORY):
            won = (mode == MODE_VICTORY)
            items = VICTORY_ITEMS if won else GAME_OVER_ITEMS
            sel = game['menu_idx'] % len(items)
            _ui_quad(cx - 295, 145, cx + 295, 570, COL_UMBER)
            _ui_quad(cx - 295, 567, cx + 295, 571, COL_GOLD if won else COL_RED)
            _ui_quad(cx - 295, 144, cx + 295, 147, COL_TERRA)
            draw_vector_text(cx, 492, 'VICTORY' if won else 'GAME OVER', 3.8, COL_GOLD if won else COL_RED, 3.0, COL_SHADOW, 'center')
            _ui_divider(cx, 468, 185, COL_GOLD_DIM if won else (0.5, 0.2, 0.18), COL_GOLD if won else COL_RED)
            sub = 'YOU CLEARED THE TEMPLE' if won else f"{to_roman(game['floor'])} * {game['theme']['name']}"
            draw_vector_text(cx, 424, sub, 1.75, COL_IVORY, 1.8, align='center')
            if not won and game['game_over_reason']:
                draw_vector_text(cx, 394, game['game_over_reason'], 1.35, COL_DUST, 1.5, align='center')
            draw_vector_text(cx, 352, f"SCORE  {game['score']}", 2.2, COL_GOLD, 2.0, align='center')
            draw_vector_text(cx, 318, f"BEST  {game['best_score']}", 1.6, COL_DUST, 1.8, align='center')
            for idx, label in enumerate(items):
                x1, y1, x2, y2 = end_rect(idx)
                if idx == sel:
                    _ui_quad(x1, y1, x2, y2, COL_SAND_HI); _ui_quad(x1, y1, x2, y1 + 2, COL_GOLD)
                    draw_vector_text(cx, y1 + 14, label, 2.0, COL_GOLD, 2.0, align='center')
                else:
                    draw_vector_text(cx, y1 + 14, label, 1.85, COL_IVORY, 1.8, align='center')

    glEnd()
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)


# minimalist in-game hud (hearts, clone charges, crystals, score, banners, boss bar)
def _draw_hud(game):
    player, eye, target, fov = game['player'], game['cam_eye'], game['cam_target'], game['cam_fov']
    aspect = game['win_w'] / float(game['win_h'])

    # world-space health bars above damaged enemies
    for enemy in game['enemies']:
        if enemy['alive'] and not enemy['is_boss'] and enemy['hp'] < enemy['max_hp'] - 0.5:
            pt = project_2d(enemy['x'], enemy['y'], 102.0, eye, target, fov, aspect)
            if pt:
                sx, sy = pt
                ratio = max(0.0, enemy['hp'] / enemy['max_hp'])
                _ui_quad(sx - 22, sy - 4, sx + 22, sy + 4, COL_UMBER)
                _ui_quad(sx - 20, sy - 2.5, sx + 20, sy + 2.5, (0.24, 0.12, 0.12))
                if ratio > 0.01:
                    _ui_quad(sx - 20, sy - 2.5, sx - 20 + 40 * ratio, sy + 2.5, COL_RED)

    # floating combat callouts
    for pop in game['popups']:
        pt = project_2d(pop['x'], pop['y'], pop['z'], eye, target, fov, aspect)
        if pt:
            frac = max(0.0, pop['life'] / pop['max_life'])
            draw_vector_text(pt[0], pt[1], pop['text'], 1.75, scale_color(pop['color'], 0.45 + 0.55 * frac), 1.5, COL_SHADOW, 'center')

    # health gems and shield indicator
    for i in range(player['max_hp']):
        hx, hy = 40.0 + i * 28.0, WINDOW_H - 38.0
        _ui_diamond(hx + 1.5, hy - 1.5, 11, 12.5, COL_SHADOW)
        if i < player['hp']:
            _ui_diamond(hx, hy, 10, 11.5, COL_RED); _ui_diamond(hx - 2, hy + 3, 3.8, 4.5, COL_RED_HI)
        else:
            _ui_diamond(hx, hy, 9.5, 11, (0.28, 0.21, 0.19)); _ui_diamond(hx, hy, 6.8, 8.2, COL_UMBER)

    if player['has_shield']:
        sx = 40.0 + player['max_hp'] * 28.0 + 8.0
        _ui_diamond(sx, WINDOW_H - 38.0, 10, 11.5, COL_GOLD); _ui_diamond(sx, WINDOW_H - 38.0, 5, 6.2, COL_UMBER)

    # time clone charge segments
    for i in range(MAX_CLONES):
        x1, y1 = 30.0 + i * 54.0, WINDOW_H - 68.0
        _ui_quad(x1 - 1.5, y1 - 1.5, x1 + 47.5, y1 + 8.5, COL_SHADOW)
        _ui_quad(x1, y1, x1 + 46, y1 + 7, (0.16, 0.18, 0.20))
        fill = max(0.0, min(1.0, player['clone_charges'] - i))
        if fill > 0.01:
            _ui_quad(x1, y1, x1 + 46 * fill, y1 + 7, COL_TEAL if fill >= 0.999 else (0.18, 0.48, 0.54))

    # crystal counters and dash / swap cooldown bars
    bar_x = 30.0
    if game['crystals']:
        for i in range(3):
            gx, gy = 40.0 + i * 24.0, WINDOW_H - 92.0
            got = i < game['crystals_collected'] or game['portal_open']
            _ui_diamond(gx + 1.5, gy - 1.5, 8.5, 10.5, COL_SHADOW)
            _ui_diamond(gx, gy, 8, 10, CRYSTAL_COLORS[i] if got else (0.30, 0.25, 0.23))
            _ui_diamond(gx, gy, 3.5 if got else 5, 4.5 if got else 6.5, COL_IVORY if got else COL_UMBER)
        bar_x = 124.0

    dash_r = 1.0 if player['dash_cd'] <= 0 else max(0.0, 1.0 - player['dash_cd'] / 0.55)
    swap_r = 1.0 if (player['swap_cd'] <= 0 and game['clones']) else (0.0 if not game['clones'] else max(0.0, 1.0 - player['swap_cd'] / 1.5))
    _ui_quad(bar_x, WINDOW_H - 96, bar_x + 50, WINDOW_H - 91, COL_SHADOW)
    _ui_quad(bar_x + 1, WINDOW_H - 95, bar_x + 1 + 48 * dash_r, WINDOW_H - 92, COL_GOLD if dash_r >= 0.99 else COL_GOLD_DIM)
    _ui_quad(bar_x + 60, WINDOW_H - 96, bar_x + 110, WINDOW_H - 91, COL_SHADOW)
    _ui_quad(bar_x + 61, WINDOW_H - 95, bar_x + 61 + 48 * swap_r, WINDOW_H - 92, COL_TEAL if swap_r >= 0.99 else (0.18, 0.32, 0.34))

    # score and pause button
    px1, py1, px2, py2 = PAUSE_BTN
    for k in range(3):
        ly = py1 + 9.0 + k * 9.0
        _ui_quad(px1 + 7, ly - 1.5, px2 - 7, ly + 1.5, COL_SHADOW); _ui_quad(px1 + 6, ly - 1, px2 - 8, ly + 1.5, COL_IVORY)
    draw_vector_text(px1 - 18, WINDOW_H - 46, f"{game['score']:05d}", 2.2, COL_IVORY, 1.8, COL_SHADOW, 'right')

    # animated floor / event title banner
    if game['mode'] == MODE_PLAY and game['intro_timer'] > 0.0 and game['intro_title']:
        tot, rem = max(0.1, game['intro_max']), game['intro_timer']
        age = tot - rem
        in_t = min(1.0, age / 0.35)
        out_t = min(1.0, rem / 0.35)
        ease_in = 1.0 - (1.0 - in_t) ** 2
        slide_out = (1.0 - out_t) ** 2
        cx = WINDOW_W * 0.5
        cy = WINDOW_H - 138.0 + (1.0 - ease_in) * 24.0 + slide_out * 185.0
        line_w = 200.0 * ease_in * out_t
        if line_w > 18.0:
            _ui_divider(cx, cy - 10, line_w, COL_GOLD_DIM, game['intro_color'])
        draw_vector_text(cx, cy + 4, game['intro_title'], 3.2, game['intro_color'], 2.4, COL_SHADOW, 'center')
        if game['intro_sub']:
            draw_vector_text(cx, cy - 34, game['intro_sub'], 1.55, COL_IVORY, 2.4, COL_SHADOW, 'center')

    # bottom-center boss health bar
    bosses = [enemy for enemy in game['enemies'] if enemy['is_boss'] and enemy['alive']]
    if game['is_boss'] and bosses and game['mode'] not in (MODE_VICTORY, MODE_GAME_OVER):
        boss = bosses[0]
        ratio = max(0.0, boss['hp'] / boss['max_hp'])
        cx, bar_w = WINDOW_W * 0.5, 540.0
        _ui_quad(cx - bar_w * 0.5 - 3, 31, cx + bar_w * 0.5 + 3, 49, COL_UMBER)
        _ui_quad(cx - bar_w * 0.5, 34, cx + bar_w * 0.5, 46, (0.24, 0.10, 0.09))
        if ratio > 0.005:
            _ui_quad(cx - bar_w * 0.5, 34, cx - bar_w * 0.5 + bar_w * ratio, 46, COL_RED)
            _ui_quad(cx - bar_w * 0.5, 43, cx - bar_w * 0.5 + bar_w * ratio, 46, COL_RED_HI)
        _ui_diamond(cx - bar_w * 0.5 - 4, 40, 6, 6, COL_GOLD); _ui_diamond(cx + bar_w * 0.5 + 4, 40, 6, 6, COL_GOLD)
        pillars_left = sum(1 for pillar in game['boss_pillars'] if pillar['alive'])
        title = f'MONTU  *  {pillars_left} PILLARS' if pillars_left > 0 else 'MONTU'
        draw_vector_text(cx, 58, title, 2.05, COL_GOLD, 2.2, COL_SHADOW, 'center')


game = {}
_last_frame_time = 0.0


def inside_rect(mx, my, rect):
    return rect[0] <= mx <= rect[2] and rect[1] <= my <= rect[3]


# persistent high score storage (cross-platform user data directory)
def get_save_path():
    if os.name == 'nt':
        base = os.environ.get('APPDATA') or os.path.expanduser('~')
        return os.path.join(base, 'EchoesOfTheLostTemple', 'save.json')
    base = os.environ.get('XDG_DATA_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'share')
    return os.path.join(base, 'echoes_of_the_lost_temple', 'save.json')


def load_best_score():
    try:
        with open(get_save_path(), 'r', encoding='utf-8') as f:
            data = json.load(f)
        return max(0, int(data.get('best_score', 0)))
    except (OSError, ValueError, TypeError):
        return 0


def save_best_score(best_score):
    path = get_save_path()
    tmp_path = path + '.tmp'
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump({'best_score': int(best_score)}, f)
        os.replace(tmp_path, path)
    except OSError:
        pass


def record_best_score(state):
    if state['score'] > state['best_score']:
        state['best_score'] = state['score']
        save_best_score(state['best_score'])


# game state and floor transitions
def make_game_state():
    return {
        'mode': MODE_TITLE, 'controls_return': MODE_TITLE, 'menu_idx': 0, 'endless': False,
        'floor': 1, 'theme': THEMES[0], 'is_boss': False,
        'elapsed': 0.0, 'sim_time': 0.0, 'score': 0, 'best_score': game['best_score'] if 'best_score' in game else load_best_score(), 'kills': 0,
        'cam_mode': 0, 'cam_yaw': 0.0, 'cam_pitch': 56.0, 'cam_follow_x': 0.0, 'cam_follow_y': -360.0,
        'cam_eye': (0.0, -760.0, 620.0), 'cam_target': (0.0, -340.0, 20.0), 'cam_fov': FOV_Y,
        'trauma': 0.0, 'fov_kick': 0.0, 'keys_down': set(), 'special_down': set(),
        'win_w': game.get('win_w', WINDOW_W), 'win_h': game.get('win_h', WINDOW_H),
        'fullscreen': game.get('fullscreen', False),
        'mouse_x': 0.0, 'mouse_y': 0.0,
        'player': {
            'x': 0.0, 'y': -405.0, 'angle': 0.0, 'vx': 0.0, 'vy': 0.0, 'hp': MAX_HP, 'max_hp': MAX_HP,
            'invuln_timer': 0.0, 'dash_timer': 0.0, 'dash_cd': 0.0, 'dash_dx': 0.0, 'dash_dy': 1.0,
            'afterimage_acc': 0.0, 'combo_step': 0, 'combo_timer': 0.0,
            'slash_cd': 0.0, 'slash_anim': 0.0, 'disc_cd': 0.0, 'swap_cd': 0.0,
            'walk_phase': 0.0, 'clone_charges': float(MAX_CLONES), 'has_shield': False,
            'knock_vx': 0.0, 'knock_vy': 0.0, 'knock_timer': 0.0,
        },
        'spawn': (0.0, -405.0), 'walls': [], 'wall_chunks': [], 'pillars': [], 'braziers': [], 'fireflies': [],
        'vault_doors': [], 'crystals': [], 'crystals_collected': 0, 'spikes': [], 'portal_open': False, 'portal_amt': 0.0,
        'enemies': [], 'boss_pillars': [], 'beams': [], 'orbs': [], 'shockwaves': [],
        'discs': [], 'slashes': [], 'afterimages': [], 'particles': [], 'popups': [],
        'trail_buffer': [], 'record_acc': 0.0, 'pending_actions': [], 'clones': [],
        'rewinding': False, 'rewind_frames': [], 'rewind_timer': 0.0,
        'upgrades': {}, 'upgrade_choices': [],
        'intro_title': '', 'intro_sub': '', 'intro_timer': 0.0, 'intro_max': 2.2,
        'intro_color': (0.95, 0.77, 0.36), 'game_over_reason': '',
    }


def start_floor(state, floor_num):
    build_floor(state, floor_num)
    setup_enemies(state)
    player = state['player']
    player['x'], player['y'] = state['spawn']
    player['angle'], player['vx'], player['vy'] = 0.0, 0.0, 0.0
    player['dash_timer'], player['knock_timer'], player['invuln_timer'] = 0.0, 0.0, 0.7
    player['clone_charges'] = float(MAX_CLONES)
    if state['upgrades'].get('shield', 0) > 0:
        player['has_shield'] = True

    state['cam_follow_x'], state['cam_follow_y'] = player['x'] * 0.78, player['y'] * 0.90
    state['cam_eye'], state['cam_target'], state['cam_fov'] = get_camera(state)
    state['trail_buffer'], state['pending_actions'], state['clones'], state['rewinding'] = [], [], [], False
    state['discs'], state['slashes'], state['afterimages'], state['particles'], state['popups'] = [], [], [], [], []
    record_clone_frame(state, 0.0, force=True)

    if state['is_boss']:
        state['intro_title'] = 'MONTU'
        state['intro_sub'] = state['theme']['name'].upper()
        state['intro_timer'], state['intro_max'] = 2.5, 2.5
        state['intro_color'] = (0.94, 0.34, 0.24)
    else:
        state['intro_title'] = f"{to_roman(floor_num)} * {state['theme']['name'].upper()}"
        state['intro_sub'] = state['theme']['region'].upper()
        state['intro_timer'], state['intro_max'] = 2.1, 2.1
        state['intro_color'] = (0.95, 0.77, 0.36)


def start_run():
    global game
    best = game['best_score'] if 'best_score' in game else load_best_score()
    game = make_game_state()
    game['best_score'] = best
    game['mode'] = MODE_PLAY
    start_floor(game, 1)


def init_title():
    global game
    best = game['best_score'] if 'best_score' in game else load_best_score()
    game = make_game_state()
    game['best_score'] = best
    game['mode'] = MODE_TITLE
    build_floor(game, 1)
    setup_enemies(game)


def on_portal_enter(state):
    record_best_score(state)
    if state['floor'] == 3 and not state['endless']:
        state['endless'] = True
        state['menu_idx'] = 0
        state['mode'] = MODE_VICTORY
        return
    open_upgrade_screen(state)


def on_next_floor(state):
    start_floor(state, state['floor'] + 1)


def on_enemy_hazard(state, enemy, dmg, tag):
    hit_enemy(state, enemy, dmg, enemy['x'], enemy['y'], 0.0, is_parry=True, tag=tag)


def quit_game():
    if 'score' in game and 'best_score' in game:
        record_best_score(game)
    if bool(glutLeaveMainLoop):
        glutLeaveMainLoop()
    else:
        os._exit(0)


def select_title_option(idx):
    choice = TITLE_ITEMS[idx % len(TITLE_ITEMS)]
    if choice == 'PLAY': start_run()
    elif choice == 'CONTROLS': game['controls_return'] = MODE_TITLE; game['mode'] = MODE_CONTROLS
    elif choice == 'CREDITS': game['mode'] = MODE_CREDITS
    else: quit_game()


def select_pause_option(idx):
    choice = PAUSE_ITEMS[idx % len(PAUSE_ITEMS)]
    if choice == 'RESUME': game['mode'] = MODE_PLAY
    elif choice == 'FULLSCREEN': toggle_fullscreen(game)
    elif choice == 'CONTROLS': game['controls_return'] = MODE_PAUSE; game['mode'] = MODE_CONTROLS
    elif choice == 'RESTART': start_run()
    else: init_title()


def select_end_option(idx, won=False):
    items = VICTORY_ITEMS if won else GAME_OVER_ITEMS
    choice = items[idx % len(items)]
    if choice == 'ENDLESS MODE': open_upgrade_screen(game)
    elif choice == 'PLAY AGAIN': start_run()
    else: init_title()


# main simulation tick
def update_game(state, dt):
    state['elapsed'] += dt
    state['trauma'] = max(0.0, state['trauma'] - dt * 1.9)
    state['fov_kick'] += (0.0 - state['fov_kick']) * min(1.0, dt * 10.0)
    if state['mode'] != MODE_PLAY:
        state['keys_down'].clear()
        state['special_down'].clear()
        return

    # smooth continuous camera orbit while arrow keys are held
    special = state['special_down']
    if GLUT_KEY_LEFT in special: state['cam_yaw'] = (state['cam_yaw'] - 115.0 * dt) % 360.0
    if GLUT_KEY_RIGHT in special: state['cam_yaw'] = (state['cam_yaw'] + 115.0 * dt) % 360.0
    if GLUT_KEY_UP in special: state['cam_pitch'] = min(72.0, state['cam_pitch'] + 55.0 * dt)
    if GLUT_KEY_DOWN in special: state['cam_pitch'] = max(44.0, state['cam_pitch'] - 55.0 * dt)

    state['intro_timer'] = max(0.0, state['intro_timer'] - dt)
    state['sim_time'] += dt
    player = state['player']
    state['cam_follow_x'] += (player['x'] * 0.78 - state['cam_follow_x']) * min(1.0, dt * 8.0)
    state['cam_follow_y'] += (player['y'] * 0.90 - state['cam_follow_y']) * min(1.0, dt * 8.0)

    if state['rewinding']:
        update_rewind(state, dt)
    else:
        update_player_combat(state, dt)
        record_clone_frame(state, dt)
    update_clones(state, dt)
    update_enemies(state, dt)
    update_world(state, dt, on_portal_enter, damage_player, on_enemy_hazard)
    record_best_score(state)


def _get_win32_hwnd():
    if os.name != 'nt':
        return None
    try:
        hwnd = ctypes.windll.user32.FindWindowW(None, "Echoes of the Lost Temple")
        return hwnd if hwnd else None
    except Exception:
        return None


def _apply_window_icon():
    if os.name != 'nt':
        return
    try:
        base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base, 'assets', 'icon.ico')
        if not os.path.exists(icon_path):
            return
        hwnd = _get_win32_hwnd()
        if not hwnd:
            return
        user32 = ctypes.windll.user32
        # IMAGE_ICON=1, LR_LOADFROMFILE=0x10, WM_SETICON=0x80
        hicon_big = user32.LoadImageW(None, icon_path, 1, 64, 64, 0x10)
        hicon_small = user32.LoadImageW(None, icon_path, 1, 16, 16, 0x10)
        if hicon_big:
            user32.SendMessageW(hwnd, 0x80, 1, hicon_big)
        if hicon_small:
            user32.SendMessageW(hwnd, 0x80, 0, hicon_small)
    except Exception:
        pass


def toggle_fullscreen(state):
    state['fullscreen'] = not state['fullscreen']
    if bool(glutFullScreenToggle):
        glutFullScreenToggle()
    elif state['fullscreen']:
        glutFullScreen()
    else:
        glutReshapeWindow(WINDOW_W, WINDOW_H)
        glutPositionWindow(40, 20)


def reshape_listener(width, height):
    if os.name == 'nt' and not game['fullscreen']:
        hwnd = _get_win32_hwnd()
        if hwnd and ctypes.windll.user32.IsZoomed(hwnd):
            # intercept Windows maximize button and enter true borderless fullscreen instead
            ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            toggle_fullscreen(game)
            return
    game['win_w'] = max(1, width)
    game['win_h'] = max(1, height)
    glViewport(0, 0, game['win_w'], game['win_h'])


# keyboard, arrow key, and mouse input handlers
def keyboard_listener(key, x, y):
    key = key.lower()
    mode = game['mode']

    if key == b'f':
        toggle_fullscreen(game)
        return

    if mode == MODE_TITLE:
        if key in (b'a', b'w'): game['menu_idx'] = (game['menu_idx'] - 1) % len(TITLE_ITEMS)
        elif key in (b'd', b's'): game['menu_idx'] = (game['menu_idx'] + 1) % len(TITLE_ITEMS)
        elif key in (b'\r', b'\n', b' '): select_title_option(game['menu_idx'])
        return
    if mode == MODE_CONTROLS:
        if key in (b'\x1b', b'\r', b'\n', b' ', b'p'): game['mode'] = game['controls_return']
        return
    if mode == MODE_CREDITS:
        if key in (b'\x1b', b'\r', b'\n', b' '): game['mode'] = MODE_TITLE
        return
    if mode == MODE_PAUSE:
        if key in (b'\x1b', b'p'): game['mode'] = MODE_PLAY
        elif key == b'w': game['menu_idx'] = (game['menu_idx'] - 1) % len(PAUSE_ITEMS)
        elif key == b's': game['menu_idx'] = (game['menu_idx'] + 1) % len(PAUSE_ITEMS)
        elif key in (b'\r', b'\n', b' '): select_pause_option(game['menu_idx'])
        return
    if mode == MODE_UPGRADE:
        if key in (b'1', b'2', b'3'): pick_upgrade(game, int(key.decode('ascii')) - 1, on_next_floor)
        return
    if mode in (MODE_GAME_OVER, MODE_VICTORY):
        won = (mode == MODE_VICTORY)
        count = len(VICTORY_ITEMS if won else GAME_OVER_ITEMS)
        if key == b'w': game['menu_idx'] = (game['menu_idx'] - 1) % count
        elif key == b's': game['menu_idx'] = (game['menu_idx'] + 1) % count
        elif key in (b'\r', b'\n', b' '): select_end_option(game['menu_idx'], won)
        elif key == b'r': start_run()
        return

    if key in (b'\x1b', b'p'): game['menu_idx'] = 0; game['mode'] = MODE_PAUSE; return
    if key == b'r': start_run(); return
    if key == b'c': game['cam_mode'] = (game['cam_mode'] + 1) % 2; return

    if key in (b'w', b'a', b's', b'd'):
        game['keys_down'].add(key.decode('ascii'))
    elif key == b' ': player_dash(game)
    elif key == b't': trigger_rewind(game)
    elif key == b'q': trigger_swap(game)


def keyboard_up_listener(key, x, y):
    ch = key.lower().decode('ascii', errors='ignore')
    game['keys_down'].discard(ch)


def special_key_listener(key, x, y):
    if key == GLUT_KEY_F11:
        toggle_fullscreen(game)
        return
    mode = game['mode']
    if mode == MODE_TITLE:
        if key in (GLUT_KEY_LEFT, GLUT_KEY_UP): game['menu_idx'] = (game['menu_idx'] - 1) % len(TITLE_ITEMS)
        elif key in (GLUT_KEY_RIGHT, GLUT_KEY_DOWN): game['menu_idx'] = (game['menu_idx'] + 1) % len(TITLE_ITEMS)
        return
    if mode in (MODE_PAUSE, MODE_GAME_OVER, MODE_VICTORY):
        count = len(PAUSE_ITEMS if mode == MODE_PAUSE else (VICTORY_ITEMS if mode == MODE_VICTORY else GAME_OVER_ITEMS))
        if key == GLUT_KEY_UP: game['menu_idx'] = (game['menu_idx'] - 1) % count
        elif key == GLUT_KEY_DOWN: game['menu_idx'] = (game['menu_idx'] + 1) % count
        return

    if key in (GLUT_KEY_LEFT, GLUT_KEY_RIGHT, GLUT_KEY_UP, GLUT_KEY_DOWN):
        game['special_down'].add(key)


def special_key_up_listener(key, x, y):
    game['special_down'].discard(key)


def passive_motion_listener(x, y):
    win_w, win_h = game['win_w'], game['win_h']
    game['mouse_x'] = x * (WINDOW_W / float(win_w))
    game['mouse_y'] = WINDOW_H - y * (WINDOW_H / float(win_h))


def mouse_listener(button, state, x, y):
    if state != GLUT_DOWN:
        return
    win_w, win_h = game['win_w'], game['win_h']
    ux = x * (WINDOW_W / float(win_w))
    uy = WINDOW_H - y * (WINDOW_H / float(win_h))
    game['mouse_x'], game['mouse_y'] = ux, uy
    mode = game['mode']

    if button == GLUT_LEFT_BUTTON:
        if mode == MODE_TITLE:
            for idx in range(len(TITLE_ITEMS)):
                if inside_rect(ux, uy, title_rect(idx)): game['menu_idx'] = idx; select_title_option(idx); return
            return
        if mode == MODE_CONTROLS and inside_rect(ux, uy, BACK_BTN): game['mode'] = game['controls_return']; return
        if mode == MODE_CREDITS:
            if inside_rect(ux, uy, portfolio_rect()):
                webbrowser.open(PORTFOLIO_URL)
                return
            if inside_rect(ux, uy, BACK_BTN): game['mode'] = MODE_TITLE; return
            return
        if mode == MODE_PAUSE:
            for idx in range(len(PAUSE_ITEMS)):
                if inside_rect(ux, uy, pause_rect(idx)): game['menu_idx'] = idx; select_pause_option(idx); return
            return
        if mode == MODE_UPGRADE:
            for idx in range(len(game['upgrade_choices'])):
                if inside_rect(ux, uy, upgrade_rect(idx)): pick_upgrade(game, idx, on_next_floor); return
            return
        if mode in (MODE_GAME_OVER, MODE_VICTORY):
            for idx in range(2):
                if inside_rect(ux, uy, end_rect(idx)): game['menu_idx'] = idx; select_end_option(idx, mode == MODE_VICTORY); return
            return
        if mode == MODE_PLAY and inside_rect(ux, uy, PAUSE_BTN): game['menu_idx'] = 0; game['mode'] = MODE_PAUSE; return

    if mode != MODE_PLAY:
        return
    wx, wy = screen_to_floor(game, x, y)
    if button == GLUT_LEFT_BUTTON: player_slash(game, wx, wy)
    elif button == GLUT_RIGHT_BUTTON: player_throw_disc(game, wx, wy)


# display and glut entry point
def show_screen():
    win_w, win_h = game['win_w'], game['win_h']
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, win_w, win_h)

    eye, target, fov = get_camera(game)
    game['cam_eye'], game['cam_target'], game['cam_fov'] = eye, target, fov
    fwd, _, _ = camera_basis(eye, target)

    glMatrixMode(GL_PROJECTION); glLoadIdentity(); gluPerspective(fov, win_w / float(win_h), 2.0, 5000.0)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity(); gluLookAt(*eye, *target, 0.0, 0.0, 1.0)

    draw_sky_and_floor(game, eye)
    draw_queue = []
    queue_temple_world(game, draw_queue, eye, fwd)
    queue_enemies(game, draw_queue, eye, fwd)
    queue_player_and_clones(game, draw_queue, eye, fwd)
    render_draw_queue(draw_queue, eye)
    draw_ui(game)

    glutSwapBuffers()


def idle():
    global _last_frame_time
    now = time.perf_counter()
    if _last_frame_time == 0.0:
        _last_frame_time = now
    dt = min(0.05, max(0.0, now - _last_frame_time))
    _last_frame_time = now
    update_game(game, dt)
    glutPostRedisplay()


def run_game():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(40, 20)
    glutCreateWindow(b"Echoes of the Lost Temple")
    _apply_window_icon()

    init_title()

    if bool(glutSetKeyRepeat):
        glutSetKeyRepeat(GLUT_KEY_REPEAT_OFF)
    glutDisplayFunc(show_screen)
    glutReshapeFunc(reshape_listener)
    glutKeyboardFunc(keyboard_listener)
    glutKeyboardUpFunc(keyboard_up_listener)
    glutSpecialFunc(special_key_listener)
    glutSpecialUpFunc(special_key_up_listener)
    glutMouseFunc(mouse_listener)
    glutPassiveMotionFunc(passive_motion_listener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == '__main__':
    run_game()
