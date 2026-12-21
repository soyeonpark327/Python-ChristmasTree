# 창을 띄우고 계속 다시 그리는 파일 (이 파일을 실행한다)
import numpy as np
import pygame

from code_panel import draw_panel
from music import start_music, toggle_mute
from draw import cells_to_picture, draw_cells, make_letter_images
from settings import CELL_H, CELL_W, COLS, FONTS, FPS, FULLSCREEN, PANEL_H, ROWS, SPIN
from sky import add_sky


SIZE = (COLS * CELL_W, ROWS * CELL_H + PANEL_H)


def open_window(fullscreen):
    """전체화면(TV)이면 화면 크기에 맞게, 아니면 원래 크기로 창을 연다."""
    pygame.mouse.set_visible(not fullscreen)
    if fullscreen:
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    return pygame.display.set_mode(SIZE)


def show(screen, canvas):
    """그림(canvas)을 비율을 지키며 화면 가운데에 꽉 차게 늘려서 보여준다."""
    sw, sh = screen.get_size()
    scale = min(sw / SIZE[0], sh / SIZE[1])
    w, h = int(SIZE[0] * scale), int(SIZE[1] * scale)
    screen.fill((0, 0, 0))
    if (w, h) == SIZE:
        screen.blit(canvas, ((sw - w) // 2, (sh - h) // 2))
    else:
        screen.blit(pygame.transform.smoothscale(canvas, (w, h)), ((sw - w) // 2, (sh - h) // 2))


def main():
    pygame.mixer.pre_init(44100, -16, 2)
    pygame.init()
    fullscreen = FULLSCREEN
    screen = open_window(fullscreen)
    canvas = pygame.Surface(SIZE)
    music = start_music()
    pygame.display.set_caption("ASCII Christmas Tree")
    letter_images = make_letter_images(
        pygame.font.SysFont(FONTS, 8, bold=True))
    small = pygame.font.SysFont(FONTS, 11)
    clock = pygame.time.Clock()

    time, angle, spin, paused, running = 0.0, 0.0, SPIN, False, True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.1)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    time = angle = 0.0
                elif event.key == pygame.K_RIGHT:
                    spin += 0.2
                elif event.key == pygame.K_LEFT:
                    spin -= 0.2
                elif event.key == pygame.K_f:
                    fullscreen = not fullscreen
                    screen = open_window(fullscreen)
                elif event.key == pygame.K_m:
                    toggle_mute(music)
        if not paused:
            time += dt
            angle += spin * dt

        grid = draw_cells(time, angle)
        letters = int((grid.max(axis=2) > 0).sum())
        add_sky(grid, time)
        picture = cells_to_picture(grid, letter_images)
        canvas.blit(pygame.surfarray.make_surface(picture.transpose(1, 0, 2)), (0, 0))
        info = f"rotation {np.degrees(angle) % 360:5.1f}   letters {letters:,}   {clock.get_fps():.0f} fps"
        canvas.blit(small.render(info, True, (120, 135, 165)), (12, ROWS * CELL_H - 24))
        draw_panel(canvas, small, time)
        show(screen, canvas)
        pygame.display.flip()
    pygame.quit()


main()
