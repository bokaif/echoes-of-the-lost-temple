from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random
import time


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
def project_2d(wx, wy, wz, eye, target, fov):
    fwd, right, up = camera_basis(eye, target)
    dx, dy, dz = wx - eye[0], wy - eye[1], wz - eye[2]
    cam_z = dx * fwd[0] + dy * fwd[1] + dz * fwd[2]
    if cam_z < 8.0:
        return None
    cam_x = dx * right[0] + dy * right[1]
    cam_y = dx * up[0] + dy * up[1] + dz * up[2]
    tan_half = math.tan(math.radians(fov * 0.5))
    ndc_x = cam_x / (cam_z * tan_half * (WINDOW_W / WINDOW_H))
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



# preview loop for inspecting generated temple floors and themes
game = {
    'floor': 1, 'theme': THEMES[0], 'is_boss': False,
    'elapsed': 0.0, 'sim_time': 0.0, 'cam_yaw': 0.0, 'cam_pitch': 56.0,
    'walls': [], 'pillars': [], 'braziers': [], 'switches': [], 'doors': [],
    'spikes': [], 'crystals': [], 'boss_pillars': [], 'portal': None,
    'portal_active': False, 'spawn': (0.0, -340.0),
    'enemies': [], 'shockwaves': [], 'clones': [], 'history': [],
    'player': {'x': 0.0, 'y': -340.0},
    'popups': [], 'particles': [],
}
build_floor(game, 1)


def _preview_eye():
    yaw_rad = math.radians(game['cam_yaw'])
    pitch_rad = math.radians(game['cam_pitch'])
    horiz = 840.0 * math.cos(pitch_rad)
    return (math.sin(yaw_rad) * horiz, -math.cos(yaw_rad) * horiz, 44.0 + 840.0 * math.sin(pitch_rad))


def _on_key(key, x, y):
    if key == b'\x1b':
        glutLeaveMainLoop()
    elif key == b'n':
        build_floor(game, game['floor'] + 1)


def _on_special(key, x, y):
    if key == GLUT_KEY_LEFT:
        game['cam_yaw'] -= 5.0
    elif key == GLUT_KEY_RIGHT:
        game['cam_yaw'] += 5.0
    elif key == GLUT_KEY_UP:
        game['cam_pitch'] = min(72.0, game['cam_pitch'] + 3.0)
    elif key == GLUT_KEY_DOWN:
        game['cam_pitch'] = max(44.0, game['cam_pitch'] - 3.0)


def _on_idle():
    game['elapsed'] += 0.016
    game['sim_time'] += 0.016
    glutPostRedisplay()


def _on_display():
    eye = _preview_eye()
    target = (0.0, 0.0, 18.0)
    fwd, _, _ = camera_basis(eye, target)

    glClearColor(0.06, 0.04, 0.08, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WINDOW_W, WINDOW_H)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, WINDOW_W / float(WINDOW_H), 2.0, 4200.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(eye[0], eye[1], eye[2], target[0], target[1], target[2], 0.0, 0.0, 1.0)

    draw_sky_and_floor(game, eye)
    draw_queue = []
    queue_temple_world(game, draw_queue, eye, fwd)
    render_draw_queue(draw_queue, eye)
    glutSwapBuffers()


def run_game():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(80, 40)
    glutCreateWindow(b"Echoes of the Lost Temple")
    glutDisplayFunc(_on_display)
    glutKeyboardFunc(_on_key)
    glutSpecialFunc(_on_special)
    glutIdleFunc(_on_idle)
    glutMainLoop()


if __name__ == "__main__":
    run_game()
