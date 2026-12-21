# 화면 아래에 코드가 타이핑되는 모습을 그리는 파일
import pygame

from settings import CELL_H, CELL_W, COLS, PANEL_H, ROWS

LINE_H = 15                  # 코드 한 줄의 높이(픽셀)
SPEED = 45                   # 1초에 타이핑하는 글자 수
KEYWORDS = ("def", "class", "for", "if", "return", "import", "from", "while")

with open("tree.py", encoding="utf-8") as file:
    CODE = [line.split("#")[0].rstrip() for line in file]       # 주석은 뺀다
CODE = [line for line in CODE if line and '"""' not in line]   # 빈 줄과 설명도 뺀다


def typed_lines(time):
    """지금까지 타이핑된 줄들을 돌려준다. 마지막 줄은 치는 중인 줄이다."""
    left = int(time * SPEED) % sum(len(line) for line in CODE)
    for i, line in enumerate(CODE):
        if left <= len(line):
            return CODE[:i] + [line[:left]]
        left -= len(line)
    return CODE


def line_color(line):
    """키워드로 시작하는 줄과 나머지 줄의 색을 다르게 한다."""
    words = line.split()
    if words and words[0] in KEYWORDS:
        return (205, 145, 225)
    return (190, 205, 225)


def draw_panel(screen, font, time):
    top = ROWS * CELL_H
    width = COLS * CELL_W
    pygame.draw.rect(screen, (14, 15, 20), (0, top, width, PANEL_H))
    pygame.draw.line(screen, (50, 55, 70), (0, top), (width, top))

    lines = typed_lines(time)
    count = (PANEL_H - 20) // LINE_H
    first = max(0, len(lines) - count)
    for i, line in enumerate(lines[first:]):
        y = top + 10 + i * LINE_H
        typing = first + i == len(lines) - 1
        if typing:
            pygame.draw.rect(screen, (58, 20, 28), (0, y, width, LINE_H))
        number = font.render(f"{first + i + 1:>3}", True, (90, 95, 115))
        text = font.render(line, True, line_color(line))
        screen.blit(number, (8, y))
        screen.blit(text, (45, y))
        if typing:
            pygame.draw.rect(screen, (240, 90, 90), (46 + text.get_width(), y + 1, 6, 12))
