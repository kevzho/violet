
"""
3d flower geo
"""

import math
import random
from dataclasses import dataclass
from geometry import Vector3, create_basis
import config as cfg


# ------ Renderable surface point
@dataclass
class Point:
    position: Vector3
    normal: Vector3
    palette: list
    tone: float = 0.0
    two_sided: bool = True
    character: str = None

    grow_from: Vector3 = None
    delay: float = 0.0
    duration: float = 0.0
    bloom_axis: Vector3 = None

def animate(points, origin, delay, duration, axis=None):
    for point in points:
        point.grow_from = origin
        point.delay = delay
        point.duration = duration
        point.bloom_axis = axis

    return points

# ------ Petal generation
def petal(center, axis, angle, length, width, bend, palette):
    n = axis.normalize()
    u, v = create_basis(n)

    direction = (
        u * math.cos(angle)
        + v * math.sin(angle)
    )
    side = (
        u * -math.sin(angle)
        + v * math.cos(angle)
    )

    points = []

    for i in range(21):
        t = i / 20
        for j in range(15):
            s = j / 14 * 2 - 1
            w = width * math.sin(math.pi * t) ** 0.65

            height = (
                bend * t**2
                + 0.025 * s**2 * math.sin(math.pi * t)
            )

            position = center + direction * (length * t) + side * (w * s) + n * height
            normal = (n - direction * (2 * bend * t / length)).normalize()

            tone = -0.15 * abs(s) + 0.08 * t
            points.append(Point(
                position, normal, palette, tone
            ))

    return points

def flower_center(center, axis, radius, palette):
    n = axis.normalize()
    u, v = create_basis(n)
    points = []

    for i in range(8):
        r = radius * i / 7
        for j in range(24):
            angle = math.tau * j / 24
            position = (
                center
                + u * (r * math.cos(angle))
                + v * (r * math.sin(angle))
                + n * 0.025
            )
            points.append(Point(
                position, n, palette, character="o"
            ))
    return points

def violet(center, axis, size=1.0):
    points = []
    # angle, length, width, curvature.
    specs = [
        (55,  0.20, 0.065, 0.025),
        (125, 0.20, 0.065, 0.025),
        (5,   0.18, 0.075, 0.015),
        (175, 0.18, 0.075, 0.015),
        (270, 0.22, 0.090, 0.035)
    ]

    for angle, length, width, bend in specs:
        points.extend(petal(center, axis, math.radians(angle), length * size, width * size, bend * size, cfg.VIOLETS))

    points.extend(flower_center(center, axis, 0.035 * size, cfg.GOLD_CENTER))
    return points

def daisy(center, axis, size=1.0):
    points = []
    for i in range(12):
        points.extend(petal(
            center,
            axis,
            math.tau * i / 12,
            0.22 * size,
            0.034 * size,
            -0.025 * size,
            cfg.DAISIES
        ))

    points.extend(flower_center(
        center, axis, 0.065 * size, cfg.GOLD_CENTER
    ))

    return points


# ------ Forget-me-not ------

def forget_me_not(center, axis, size=1.0):

    points = []
    for i in range(5):
        points.extend(petal(
            center,
            axis,
            math.tau * i / 5,
            0.105 * size,
            0.045 * size,
            0.012 * size,
            cfg.FORGET_ME_NOTS
        ))

    points.extend(flower_center(center, axis, 0.022 * size, cfg.GOLD_CENTER))

    return points

def tulip(center, axis, size=1.0):

    points = []
    for i in range(6):
        points.extend(petal(center, axis, math.tau * i / 6, 0.13 * size, 0.065 * size, 0.20 * size, cfg.YELLOW_TULIPS))

    return points


# ------ Stems ------

def stem(start, end, samples=80):

    points = []

    for i in range(samples + 1):
        t = i / samples
        position = start.linterp(end, t)

        points.append(Point(
            position,
            Vector3(0, 0, 1),
            cfg.GREENS,
            character="+"
        ))

    return points

def leaf(center, axis, angle, size=1.0):
    return petal(center, axis, angle, 0.32 * size, 0.075 * size, -0.08 * size, cfg.GREENS)

def wrapping():
    points = []
    bottom_y = -0.65
    top_y = 0.20
    bottom_radius = 0.08
    top_radius = 0.46

    slope = (top_radius - bottom_radius) / (top_y - bottom_y)

    for i in range(50):
        t = i / 49
        radius = (
            bottom_radius
            + (top_radius - bottom_radius) * t
        )

        for j in range(90):

            angle = math.tau * j / 90

            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            y = bottom_y + (top_y - bottom_y) * t

            # Slightly uneven paper edge.
            y += 0.04 * t**8 * math.sin(7 * angle)

            normal = Vector3(
                math.cos(angle),
                -slope,
                math.sin(angle)
            ).normalize()

            # Simulate folds in the paper.
            tone = 0.12 * math.cos(8 * angle)

            points.append(Point(
                Vector3(x, y, z),
                normal,
                cfg.PAPER,
                tone,
                two_sided=False
            ))

    return points

def ribbon():
    points = []
    for i in range(8):
        y = -0.55 + i * 0.009
        radius = 0.08 + (y + 0.65) / 0.85 * 0.38 + 0.012
        for j in range(80):
            angle = math.tau * j / 80
            normal = Vector3(math.cos(angle), 0, math.sin(angle))
            position = Vector3(radius * math.cos(angle), y, radius * math.sin(angle))
            points.append(Point(position, normal, cfg.RIBBON))

    return points

def build_bouquet():

    rng = random.Random(cfg.RANDOM_SEED)
    points = []
    base = Vector3(0, -0.60, 0)

    # species, position, facing direction, size.
    flowers = [
        (violet, (-0.25, 0.78, 0.22), (-0.3, 0.8, 0.6), 1.15),
        (violet, (0.27, 0.72, 0.32), (0.3, 0.7, 0.7), 1.0),
        (violet, (0.0, 0.98, -0.12), (0, 1, -0.2), 1.15),

        (daisy, (-0.46, 0.53, -0.10), (-0.8, 0.6, 0), 0.85),
        (daisy, (0.43, 0.66, -0.20), (0.8, 0.7, -0.3), 0.85),

        (forget_me_not, (-0.10, 0.48, 0.42), (0, 0.5, 1), 0.9),
        (forget_me_not, (0.35, 0.43, 0.27), (0.5, 0.6, 1), 0.9),

        (tulip, (-0.29, 0.55, -0.34), (-0.3, 1, -0.3), 0.9),
        (tulip, (0.18, 0.52, -0.40), (0.2, 1, -0.4), 1.0)
    ]

    for i, (species, position, direction, size) in enumerate(flowers):
        center = Vector3(*position)
        axis = Vector3(*direction).normalize()
        points.extend(animate(
            stem(base, center),
            origin=base,
            delay=1.0,
            duration=1.5
        ))

        points.extend(animate(
            species(center, axis, size),
            origin=center,
            delay=2.5 + i * 0.18,
            duration=2.0,
            axis=axis
        ))

    # accents
    for _ in range(35):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(0.25, 0.55)
        position = Vector3(
            radius * math.cos(angle),
            rng.uniform(0.30, 0.85),
            radius * math.sin(angle)
        )

        points.extend(stem(base, position, samples=25))
        points.append(Point(
            position,
            Vector3(0, 1, 0),
            cfg.BABYS_BREATH,
            tone=0.15,
            character="*"
        ))

    # leaves / rose petals
    for i in range(9):
        angle = math.tau * i / 9
        position = Vector3(
            0.22 * math.cos(angle),
            0.20,
            0.22 * math.sin(angle)
        )
        points.extend(leaf(
            position,
            Vector3(0, 1, 0),
            angle,
            size=0.85
        ))

    for i in range(7):
        angle = math.tau * i / 7
        end = Vector3(
            0.045 * math.cos(angle),
            -0.95,
            0.045 * math.sin(angle)
        )
        points.extend(stem(base, end))

    points.extend(animate(
        wrapping(),
        origin=base,
        delay=2.0,
        duration=1.5
    ))

    points.extend(animate(
        ribbon(),
        origin=base,
        delay=6.0,
        duration=0.8
    ))

    return points