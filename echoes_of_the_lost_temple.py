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



# temporary preview loop while building out the renderer and floor
cam_yaw = 0.0
cam_pitch = 56.0
preview_time = 0.0


def _preview_eye():
    yaw_rad = math.radians(cam_yaw)
    pitch_rad = math.radians(cam_pitch)
    horiz = 745.0 * math.cos(pitch_rad)
    return (math.sin(yaw_rad) * horiz, -math.cos(yaw_rad) * horiz, 44.0 + 745.0 * math.sin(pitch_rad))


def _on_key(key, x, y):
    if key == b'\x1b':
        glutLeaveMainLoop()


def _on_special(key, x, y):
    global cam_yaw, cam_pitch
    if key == GLUT_KEY_LEFT:
        cam_yaw -= 5.0
    elif key == GLUT_KEY_RIGHT:
        cam_yaw += 5.0
    elif key == GLUT_KEY_UP:
        cam_pitch = min(72.0, cam_pitch + 3.0)
    elif key == GLUT_KEY_DOWN:
        cam_pitch = max(44.0, cam_pitch - 3.0)


def _on_idle():
    global preview_time
    preview_time += 0.016
    glutPostRedisplay()


def _on_display():
    eye = _preview_eye()
    target = (0.0, 0.0, 18.0)
    fwd, _, _ = camera_basis(eye, target)

    glClearColor(0.08, 0.06, 0.10, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WINDOW_W, WINDOW_H)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, WINDOW_W / float(WINDOW_H), 2.0, 4200.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(eye[0], eye[1], eye[2], target[0], target[1], target[2], 0.0, 0.0, 1.0)

    # simple test floor and a couple of depth-sorted blocks + crystal
    draw_flat_quad(-ARENA_HALF, -ARENA_HALF, ARENA_HALF, ARENA_HALF, 0.0, (0.44, 0.31, 0.22))
    draw_queue = []
    add_draw_item(draw_queue, eye, fwd, 0, -140.0, 80.0, 40.0, (-140.0, 80.0, 40.0, 28.0, 28.0, 40.0, 0.0, (0.66, 0.40, 0.27), False))
    add_draw_item(draw_queue, eye, fwd, 0, 140.0, 80.0, 40.0, (140.0, 80.0, 40.0, 28.0, 28.0, 40.0, 0.0, (0.66, 0.40, 0.27), False))
    add_draw_item(draw_queue, eye, fwd, 1, 0.0, 0.0, 56.0, (0.0, 0.0, 56.0, 14.0, 22.0, (preview_time * 90.0) % 360.0, (0.28, 0.88, 0.98)))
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
