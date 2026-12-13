from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import time


# window and basic arena settings
WINDOW_W = 1280
WINDOW_H = 760
FOV_Y = 56.0
ARENA_HALF = 560.0

# simple camera state for testing the 3d viewport
cam_yaw = 0.0
cam_pitch = 56.0
last_time = 0.0


def setup_camera():
    """Set up perspective projection and look at the center of the arena."""
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, WINDOW_W / float(WINDOW_H), 2.0, 4200.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    yaw_rad = math.radians(cam_yaw)
    pitch_rad = math.radians(cam_pitch)
    dist = 745.0
    horiz = dist * math.cos(pitch_rad)
    eye_x = math.sin(yaw_rad) * horiz
    eye_y = -math.cos(yaw_rad) * horiz
    eye_z = 44.0 + dist * math.sin(pitch_rad)

    gluLookAt(
        eye_x, eye_y, eye_z,
        0.0, 0.0, 0.0,
        0.0, 0.0, 1.0,
    )


def draw_floor():
    """Draw a placeholder tiled floor so we can check scale and camera angle."""
    tile = 80.0
    half = int(ARENA_HALF // tile)

    glBegin(GL_QUADS)
    for ix in range(-half, half):
        for iy in range(-half, half):
            if (ix + iy) % 2 == 0:
                glColor3f(0.48, 0.34, 0.25)
            else:
                glColor3f(0.38, 0.27, 0.20)
            x0, y0 = ix * tile, iy * tile
            glVertex3f(x0, y0, 0.0)
            glVertex3f(x0 + tile, y0, 0.0)
            glVertex3f(x0 + tile, y0 + tile, 0.0)
            glVertex3f(x0, y0 + tile, 0.0)
    glEnd()


def on_keyboard(key, x, y):
    if key == b'\x1b':  # esc to close window
        glutLeaveMainLoop()


def on_special(key, x, y):
    global cam_yaw, cam_pitch
    if key == GLUT_KEY_LEFT:
        cam_yaw -= 5.0
    elif key == GLUT_KEY_RIGHT:
        cam_yaw += 5.0
    elif key == GLUT_KEY_UP:
        cam_pitch = min(72.0, cam_pitch + 3.0)
    elif key == GLUT_KEY_DOWN:
        cam_pitch = max(44.0, cam_pitch - 3.0)


def on_mouse(button, state, x, y):
    pass


def on_idle():
    global last_time
    now = time.perf_counter()
    if last_time == 0.0:
        last_time = now
    last_time = now
    glutPostRedisplay()


def on_display():
    glClearColor(0.08, 0.06, 0.10, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WINDOW_W, WINDOW_H)

    setup_camera()
    draw_floor()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(80, 40)
    glutCreateWindow(b"Echoes of the Lost Temple")

    glEnable(GL_DEPTH_TEST)

    glutDisplayFunc(on_display)
    glutKeyboardFunc(on_keyboard)
    glutSpecialFunc(on_special)
    glutMouseFunc(on_mouse)
    glutIdleFunc(on_idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
