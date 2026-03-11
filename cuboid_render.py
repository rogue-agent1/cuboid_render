#!/usr/bin/env python3
"""ASCII 3D cuboid renderer with rotation.

Renders a wireframe cube in the terminal using ASCII art.
Supports X/Y/Z rotation and perspective projection.

Usage:
    python cuboid_render.py [--animate] [--size 40]
"""

import math
import sys
import time


def rotate_x(point, angle):
    x, y, z = point
    c, s = math.cos(angle), math.sin(angle)
    return (x, y * c - z * s, y * s + z * c)


def rotate_y(point, angle):
    x, y, z = point
    c, s = math.cos(angle), math.sin(angle)
    return (x * c + z * s, y, -x * s + z * c)


def rotate_z(point, angle):
    x, y, z = point
    c, s = math.cos(angle), math.sin(angle)
    return (x * c - y * s, x * s + y * c, z)


def project(point, width, height, fov=20, distance=5):
    x, y, z = point
    factor = fov / (z + distance)
    px = int(x * factor + width / 2)
    py = int(y * factor + height / 2)
    return px, py


def draw_line(buf, w, h, x0, y0, x1, y1, ch='#'):
    """Bresenham line drawing."""
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        if 0 <= x0 < w and 0 <= y0 < h:
            buf[y0][x0] = ch
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def render_cube(ax, ay, az, width=60, height=30):
    """Render a cube at given rotation angles."""
    # Unit cube vertices
    verts = [
        (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
        (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
    ]

    # Edges (vertex index pairs)
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),  # back face
        (4, 5), (5, 6), (6, 7), (7, 4),  # front face
        (0, 4), (1, 5), (2, 6), (3, 7),  # connecting
    ]

    # Transform
    transformed = []
    for v in verts:
        v = rotate_x(v, ax)
        v = rotate_y(v, ay)
        v = rotate_z(v, az)
        transformed.append(v)

    # Project
    projected = [project(v, width, height) for v in transformed]

    # Draw
    buf = [[' '] * width for _ in range(height)]
    edge_chars = ['/', '|', '-', '\\', '#', '+', '*', '.', 'o', 'x', '=', '~']
    for i, (a, b) in enumerate(edges):
        ch = edge_chars[i % len(edge_chars)]
        draw_line(buf, width, height, *projected[a], *projected[b], ch)

    # Mark vertices
    for px, py in projected:
        if 0 <= px < width and 0 <= py < height:
            buf[py][px] = '@'

    return '\n'.join(''.join(row) for row in buf)


def animate(frames=120, fps=15):
    """Animate rotating cube."""
    for i in range(frames):
        t = i * 0.05
        frame = render_cube(t * 0.7, t, t * 0.3)
        sys.stdout.write(f"\033[H\033[J{frame}\n")
        sys.stdout.flush()
        time.sleep(1 / fps)


def test():
    """Run self-tests."""
    print("=== Cuboid Renderer Tests ===\n")

    # Static render
    frame = render_cube(0.5, 0.8, 0.3)
    lines = frame.split('\n')
    assert len(lines) == 30
    assert all(len(l) == 60 for l in lines)
    print(frame)
    print("\n✓ Static frame rendered (60×30)")

    # Multiple angles
    for a in [0, 0.5, 1.0, 1.5, 2.0]:
        f = render_cube(a, a * 0.7, a * 0.3)
        assert '@' in f, "No vertices visible"
    print("✓ Multiple rotation angles OK")

    # Rotation functions
    p = (1, 0, 0)
    r = rotate_y(p, math.pi / 2)
    assert abs(r[0]) < 1e-10, f"Expected ~0, got {r[0]}"
    assert abs(r[2] - (-1)) < 1e-10
    print("✓ Rotation math correct")

    print("\nAll tests passed! ✓")


def main():
    args = sys.argv[1:]
    if "--animate" in args:
        animate()
    elif "--test" in args or not args:
        test()
    else:
        ax = float(args[0]) if len(args) > 0 else 0
        ay = float(args[1]) if len(args) > 1 else 0
        az = float(args[2]) if len(args) > 2 else 0
        print(render_cube(ax, ay, az))


if __name__ == "__main__":
    main()
