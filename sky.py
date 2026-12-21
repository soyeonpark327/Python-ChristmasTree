# 밤하늘의 별과 내리는 눈을 그리는 파일
import numpy as np

from settings import COLS, ROWS, SNOWFLAKES

rng = np.random.default_rng(7)

STAR_POS = (rng.integers(0, int(ROWS * 0.75), 130), rng.integers(0, COLS, 130))
STAR_PHASE = rng.uniform(0, 6.28, 130)
FLAKE = rng.uniform(0, 1, (SNOWFLAKES, 3))


def add_sky(grid, time):
    empty = grid.max(axis=2) == 0
    sky = np.zeros((ROWS, COLS))
    sky[STAR_POS] = 0.22 + 0.12 * np.sin(time * 2 + STAR_PHASE)
    grid[empty] = (sky[..., None] * [0.8, 0.9, 1.2])[empty]

    fall = 0.06 + 0.08 * FLAKE[:, 2]                      # 눈송이마다 다른 속도
    row = ((FLAKE[:, 1] + time * fall) % 1 * ROWS).astype(int)
    sway = 0.012 * np.sin(time + FLAKE[:, 2] * 20)
    col = ((FLAKE[:, 0] + sway) % 1 * COLS).astype(int)
    white = (0.45 + 0.5 * FLAKE[:, 2])[:, None] * [0.9, 0.95, 1.0]
    grid[row, col] = np.maximum(grid[row, col], white)
