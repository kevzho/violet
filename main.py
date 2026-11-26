"""Run the rotating ASCII bouquet in a terminal."""

import os
import shutil
import sys
import time
from pathlib import Path

import config as cfg
from flowers import build_bouquet
from renderer import Renderer

HOME = '\033[H'
CLEAR = '\033[2J'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'
ENTER_ALT = '\033[?1049h'
EXIT_ALT = '\033[?1049l'
RESET = '\033[0m'


def load_message():
    path = Path(__file__).with_name('poem.txt')
    if path.is_file():
        return path.read_text(encoding='utf-8').strip('\n')
    return cfg.MESSAGE


def main():
    if not sys.stdout.isatty():
        raise SystemExit('Run main.py in an interactive terminal.')
    if os.name == 'nt':
        os.system('')

    bouquet = build_bouquet()  # Generate the geometry once.
    renderer = Renderer()
    message = load_message()
    frame_interval = 1 / cfg.FPS
    previous_size = None

    try:
        sys.stdout.write(ENTER_ALT + HIDE_CURSOR + CLEAR + HOME)
        sys.stdout.flush()
        start = time.perf_counter()

        while True:
            frame_start = time.perf_counter()
            elapsed = frame_start - start
            size = shutil.get_terminal_size((80, 30))
            cols = max(1, size.columns - 1)
            rows = max(1, size.lines - 1)

            prefix = HOME
            if (cols, rows) != previous_size:
                prefix = CLEAR + HOME
                previous_size = (cols, rows)

            frame = renderer.render(bouquet, elapsed, cols, rows, message)
            sys.stdout.write(prefix + frame)
            sys.stdout.flush()

            remaining = frame_interval - (time.perf_counter() - frame_start)
            if remaining > 0:
                time.sleep(remaining)

    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(RESET + EXIT_ALT + SHOW_CURSOR)
        sys.stdout.flush()


if __name__ == '__main__':
    main()