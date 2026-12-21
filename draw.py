# 3D 점을 글자 칸에 그리는 파일
import numpy as np
import pygame

from settings import CELL_H, CELL_W, COLS, LETTERS, ROWS
from tree import build_tree

POS, NORMAL, COLOR, BIRTH, TWINKLE = build_tree()
LIGHT = np.array([-0.45, 0.60, -0.66])       # 빛이 오는 방향 (왼쪽 위 앞)
TILT = 0.20                                  # 카메라가 내려다보는 각도


def rotate(v, angle):
    """y축으로 돌린 다음, 카메라 각도만큼 앞으로 기울인다."""
    c, s = np.cos(angle), np.sin(angle)
    x = v[:, 0] * c - v[:, 2] * s
    z = v[:, 0] * s + v[:, 2] * c
    y = v[:, 1]
    c, s = np.cos(TILT), np.sin(TILT)
    return x, y * c + z * s, z * c - y * s


def draw_cells(time, angle):
    """모든 칸의 색을 계산해서 돌려준다. 결과 모양은 (ROWS, COLS, 3)."""
    grid = np.zeros((ROWS, COLS, 3))
    on = BIRTH <= time
    x, y, z = rotate(POS[on] - [0, 0.45, 0], angle)
    nx, ny, nz = rotate(NORMAL[on], angle)
    twinkle = TWINKLE[on]

    # 밝기 = 기본 밝기 + (면의 방향과 빛 방향이 맞을수록 밝게)
    facing = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1.3)
    light = 0.32 + 0.80 * facing + 0.3 * facing ** 8
    blink = 0.95 + 0.55 * np.sin(time * 3 + twinkle * 5)
    light = np.where(twinkle > 0, blink, light)
    # 갓 생긴 점은 잠깐 하얗게 빛난다
    newborn = np.clip(1 - (time - BIRTH[on]) / 0.5, 0, 1) * (BIRTH[on] > 0)
    color = COLOR[on] * light[:, None] + 0.6 * newborn[:, None]

    # 원근법: 멀수록(z가 클수록) 작게
    scale = 3.0 / (3.0 + z)
    pixels = 0.585 * ROWS * CELL_H
    col = (COLS / 2 + x * scale * pixels / CELL_W).astype(int)
    row = (ROWS * 0.485 - y * scale * pixels / CELL_H).astype(int)
    ok = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS)
    col, row, z, color = col[ok], row[ok], z[ok], color[ok]

    # 먼 점부터 그리면 가까운 점이 위에 덮어써진다
    order = np.argsort(-z)
    grid[row[order], col[order]] = color[order]
    return np.clip(grid, 0, 1)


def make_letter_images(font):
    """글자마다 (CELL_H, CELL_W) 크기의 그림을 미리 만들어 둔다."""
    images = np.zeros((len(LETTERS), CELL_H, CELL_W))
    for i, letter in enumerate(LETTERS):
        cell = pygame.Surface((CELL_W, CELL_H))
        glyph = font.render(letter, True, (255, 255, 255))
        cell.blit(glyph, glyph.get_rect(center=(CELL_W // 2, CELL_H // 2)))
        images[i] = pygame.surfarray.array3d(cell)[:, :, 0].T / 255
    return images


def blur(a, times=3):
    """옆 칸과 평균을 내서 빛이 번지는 효과를 만든다."""
    for step in range(1, times + 1):
        a = (a + np.roll(a, step, 0) + np.roll(a, -step, 0)) / 3
        a = (a + np.roll(a, step, 1) + np.roll(a, -step, 1)) / 3
    return a


def cells_to_picture(grid, letter_images):
    """칸의 밝기로 글자를 고르고, 글자 그림에 색을 입혀 한 장으로 합친다."""
    bright = grid.max(axis=2)
    index = np.ceil(np.sqrt(bright) * (len(LETTERS) - 1)).astype(int)
    masks = letter_images[index]                          # (ROWS, COLS, 높이, 너비)
    strong = grid * (bright > 0.75)[..., None]
    glow = blur(strong) * 0.40 + grid * 0.20 + [0.012, 0.018, 0.045]
    vivid = np.clip(grid * 1.35, 0, 1)
    picture = masks[..., None] * vivid[:, :, None, None] + glow[:, :, None, None]
    picture = picture.transpose(0, 2, 1, 3, 4).reshape(ROWS * CELL_H, COLS * CELL_W, 3)
    return (np.clip(picture, 0, 1) * 255).astype(np.uint8)
