"""Project and shade 3D bouquet points in an ANSI terminal."""

import math
import random
import config as cfg

RESET = '\033[0m'
SHADE = getattr(cfg, 'SHADE', '.:-=+*#%@') # following theory in config.py

def clamp(value): return max(0.0, min(1.0, value))
def shade_index(brightness, count):return min(count - 1, int(clamp(brightness) * count))
def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t)**3

class Renderer:
    def __init__(self):
        lx, ly, lz = getattr(cfg, 'LIGHT_DIRECTION', (-0.45, 0.6, 0.66))
        length = math.sqrt(lx*lx + ly*ly + lz*lz)
        self.light = (lx / length, ly / length, lz / length)
        self.ambient = getattr(cfg, 'AMBIENT_LIGHT', getattr(cfg, 'AMBIET_LIGHT', 0.25))
        self.diffuse = getattr(cfg, 'DIFFUSE_LIGHT', getattr(cfg, 'DIFFUSE_LIIGHT', 0.75))
        rng = random.Random(cfg.RANDOM_SEED)
        
        self.sparkles = [
            (rng.random(), rng.random(), rng.uniform(0, math.tau), rng.uniform(1.5, 4.0))
            for _ in range(cfg.NUM_SPARKLES)
        ]

    def render(self, points, elapsed, cols, rows, message=''):
        # Reserve the bottom of the frame for the message.
        lines = message.splitlines()[:max(0, rows - 4)]
        view_rows = max(1, rows - len(lines) - 1)
        chars = [[' '] * cols for _ in range(rows)]
        colors = [[0] * cols for _ in range(rows)]
        depth = [[-math.inf] * cols for _ in range(view_rows)]

        # Fit the current bouquet's approximate world-space dimensions.
        aspect = cfg.ASPECT_RATIO
        scale = max(0.1, min((cols - 2) / (1.9 * aspect),
                             (view_rows - 2) / 2.4))
        cx, cy = (cols - 1) / 2, (view_rows - 1) / 2

        spin_start = 7.0
        spin_time = max(0.0, elapsed - spin_start)
        angle = spin_time * cfg.SPIN_SPEED
        ca, sa = math.cos(angle), math.sin(angle)
        ct, st = math.cos(cfg.TILT), math.sin(cfg.TILT)
        pivot_y = getattr(cfg, 'PIVOT_Y', 0.0)
        camera = cfg.CAM_DIST
        lx, ly, lz = self.light

        def transform(x, y, z):
            # Y-axis spin, then X-axis camera tilt.
            xr = x * ca - z * sa
            zr = x * sa + z * ca
            return xr, y * ct - zr * st, y * st + zr * ct

        def plot(col, row, z, char, color):
            if 0 <= col < cols and 0 <= row < view_rows:
                if z > depth[row][col]:
                    depth[row][col] = z
                    chars[row][col] = char
                    colors[row][col] = color

        for x, y, phase, speed in self.sparkles:
            glow = math.sin(elapsed * speed + phase)
            if glow > 0.35:
                plot(int(x * cols), int(y * view_rows), -1e9,
                     '*' if glow > 0.85 else '.',
                     cfg.SPARKLES[shade_index(glow, len(cfg.SPARKLES))])

        for point in points:
            if elapsed < point.delay: continue
            p = point.position

            if (point.grow_from is not None
                and point.duration > 0
                and elapsed < point.delay + point.duration):

                t = (elapsed - point.delay) / point.duration
                growth = smoothstep(t)

                if point.bloom_axis is not None:
                    origin = point.grow_from
                    axis = point.bloom_axis
                    offset = point.position - origin

                    height = offset.dot(axis)
                    radial = offset - axis * height

                    angle = (1 - growth) * math.radians(75)
                    size = 0.25 + 0.75 * growth

                    p = (
                        origin
                        + radial * (math.cos(angle) * size)
                        + axis * (
                            height
                            + radial.magnitude() * math.sin(angle)
                        ) * size
                    )
                else:
                    p = point.grow_from.linterp(point.position, growth)
            x, y, z = transform(p.x, p.y - pivot_y, p.z)

            if camera - z <= 0.01:
                continue
            factor = camera / (camera - z)
            col = round(cx + x * factor * scale * aspect)
            row = round(cy - y * factor * scale)
            if not (0 <= col < cols and 0 <= row < view_rows):
                continue
            if z <= depth[row][col]:
                continue

            n = point.normal
            nx, ny, nz = transform(n.x, n.y, n.z)
            dot = nx*lx + ny*ly + nz*lz
            if point.two_sided and dot < 0:
                dot = -dot * 0.55
            brightness = clamp(self.ambient + self.diffuse * max(0, dot)
                               + point.tone)
            char = point.character or SHADE[shade_index(brightness, len(SHADE))]
            color = point.palette[shade_index(brightness, len(point.palette))]
            plot(col, row, z, char, color)

        reveal_start = 7.0
        characters_per_second = 24

        remaining = max(0, int((elapsed - reveal_start) * characters_per_second))

        for i, line in enumerate(lines):
            row = rows - len(lines) + i
            line = line[:cols]
            start = (cols - len(line)) // 2
            visible = line[:remaining]
            remaining = max(0, remaining - len(line))

            for j, char in enumerate(visible):
                chars[row][start + j] = char
                colors[row][start + j] = cfg.MSG_COLORS[
                    (j + int(elapsed * 3)) % len(cfg.MSG_COLORS)
                ]

        output = []
        for row_chars, row_colors in zip(chars, colors):
            parts = []
            last_color = None
            for char, color in zip(row_chars, row_colors):
                if char != ' ' and color != last_color:
                    parts.append(f'\033[38;5;{color}m')
                    last_color = color
                parts.append(char)
            output.append(''.join(parts) + RESET)
        return '\n'.join(output)