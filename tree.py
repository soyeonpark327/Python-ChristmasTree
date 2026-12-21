# 트리를 3D 점(point)으로 만드는 파일
import numpy as np

from settings import NEEDLES, ORNAMENTS

rng = np.random.default_rng(25)   # 숫자를 바꾸면 트리 모양이 달라짐


class Points:
    """점들의 위치, 바라보는 방향(법선), 색, 나타나는 시각, 반짝임을 모아둔다."""

    def __init__(self):
        self.parts = []

    def add(self, pos, normal, color, birth, twinkle=0.0):
        n = len(pos)
        self.parts.append((
            np.asarray(pos, float),
            np.asarray(normal, float),
            np.broadcast_to(np.asarray(color, float), (n, 3)),
            np.broadcast_to(np.asarray(birth, float), (n,)),
            np.broadcast_to(np.asarray(twinkle, float), (n,)),
        ))

    def finish(self):
        return [np.concatenate(column) for column in zip(*self.parts)]


def tree_radius(y):
    """높이 y(0=바닥, 1=꼭대기)에서 트리의 반지름. 층마다 치마처럼 퍼진다."""
    layer = (y * 8) % 1.0
    return 0.40 * (1 - y) ** 0.85 * (1.12 - 0.42 * layer) + 0.012


def ring(radius, y, angle):
    """각도와 반지름을 3D 좌표(x, y, z)로 바꾼다."""
    return np.stack([radius * np.cos(angle),
                     np.broadcast_to(y, np.shape(angle)),
                     radius * np.sin(angle)], axis=-1)


def add_ball(points, center, size, color, birth, count=130):
    """작은 공 하나를 점으로 만든다."""
    normal = rng.normal(size=(count, 3))
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    points.add(center + normal * size, normal, color, birth)


def add_box(points, center, size, color, ribbon, birth, count=900):
    """리본 달린 선물 상자 하나를 점으로 만든다."""
    p = rng.uniform(-1, 1, (count, 3))
    axis = rng.integers(0, 3, count)              # 어느 면에 붙일지
    side = rng.choice([-1.0, 1.0], count)
    rows = np.arange(count)
    p[rows, axis] = side
    normal = np.zeros((count, 3))
    normal[rows, axis] = side
    on_ribbon = ((np.abs(p[:, 0]) < 0.2) & (axis != 0)) | \
                ((np.abs(p[:, 2]) < 0.2) & (axis != 2))
    colors = np.where(on_ribbon[:, None], ribbon, color)
    points.add(center + p * size, normal, colors, birth)


def build_tree():
    points = Points()

    # 눈 쌓인 바닥
    n = 5200
    angle = rng.uniform(0, 2 * np.pi, n)
    radius = 0.78 * np.sqrt(rng.uniform(0.15, 1, n))      # 트리 바로 밑은 비워 둔다
    fade = (1.05 - radius / 0.78)[:, None]
    points.add(ring(radius, -0.07, angle), np.tile([0, 1, 0], (n, 1)),
               np.array([0.34, 0.41, 0.56]) * (0.25 + 0.75 * fade), 0.0)

    # 나무 기둥
    n = 900
    angle = rng.uniform(0, 2 * np.pi, n)
    y = rng.uniform(-0.07, 0.10, n)
    points.add(ring(0.05, y, angle), ring(1.0, 0.0, angle), [0.45, 0.28, 0.15], 0.2)

    # 나뭇잎: 아래쪽이 넓으니 아래에 점을 더 많이 둔다
    y = 1 - np.sqrt(rng.uniform(0, 1, NEEDLES))
    layer = (y * 8) % 1.0                                # 층의 아래쪽은 밝게, 위쪽은 그늘지게
    angle = rng.uniform(0, 2 * np.pi, NEEDLES)
    depth = rng.uniform(0, 1, NEEDLES) ** 2.5            # 0 = 가지 끝, 1 = 안쪽
    radius = tree_radius(y) * (1 - 0.35 * depth) * rng.normal(1, 0.035, NEEDLES)
    normal = ring(1.0, 0.45, angle) + rng.normal(0, 0.28, (NEEDLES, 3))
    shade = (rng.uniform(0.65, 1.15, NEEDLES) * (1 - 0.6 * depth) * (1.2 - 0.75 * layer))[:, None]
    green = np.array([0.13, 0.50, 0.22]) * shade
    snowy = (rng.uniform(0, 1, NEEDLES) < 0.045) & (depth < 0.3)
    green[snowy] = [0.75, 0.85, 0.92]                    # 가지 끝에 쌓인 눈
    points.add(ring(radius, y, angle), normal, green,
               0.5 + 5.0 * y + rng.uniform(0, 0.5, NEEDLES))

    # 금색 줄: 나선으로 감아 올린다
    n = 1500
    t = np.linspace(0, 1, n)
    y = 0.06 + 0.84 * t
    angle = 2 * np.pi * 5.5 * t
    points.add(ring(tree_radius(y) * 1.03, y, angle), ring(1.0, 0.3, angle),
               [1.0, 0.70, 0.22], 5.8 + 2.2 * t)

    # 꼬마전구: 마지막 값(0보다 큰 수)이 반짝이는 박자
    n = 170
    y = 1 - np.sqrt(rng.uniform(0.01, 1, n))
    angle = rng.uniform(0, 2 * np.pi, n)
    bulbs = np.array([[1, .9, .6], [1, .35, .3], [.45, .75, 1], [1, .75, .3]])
    points.add(ring(tree_radius(y) * 1.06, y, angle), ring(1.0, 0.0, angle),
               bulbs[rng.integers(0, 4, n)], 7.0 + 2.0 * y, rng.uniform(1, 7, n))

    # 방울: 황금각(약 137.5도)씩 돌리면 골고루 퍼진다
    ball_colors = np.array([[0.95, 0.14, 0.14], [1.0, 0.68, 0.18], [0.85, 0.10, 0.18]])
    for i in range(ORNAMENTS):
        y = 1 - np.sqrt((i + 0.5) / ORNAMENTS) * 0.97
        center = ring(tree_radius(y) * 1.0, y, np.array(i * 2.39996))
        add_ball(points, center, 0.020 + 0.012 * (1 - y), ball_colors[i % 3],
                 6.2 + 0.05 * i)

    # 꼭대기 별
    for k in range(5):
        a = np.pi / 2 + k * 2 * np.pi / 5
        t = rng.uniform(0, 1, 260)
        wide = (1 - t) * 0.020 * rng.uniform(-1, 1, 260)
        x = 0.085 * t * np.cos(a) - wide * np.sin(a)
        y = 1.045 + 0.085 * t * np.sin(a) + wide * np.cos(a)
        z = rng.uniform(-0.012, 0.012, 260)
        # 어느 쪽에서 봐도 별이 보이게 십자로 두 장을 겹친다
        for pos in (np.stack([x, y, z], 1), np.stack([z, y, x], 1)):
            points.add(pos, np.zeros((260, 3)), [1.0, 0.85, 0.35], 8.6, 0.5)

    # 선물 상자
    red, gold, blue, white, dark_green = ([.80, .12, .14], [1, .74, .25],
                                          [.16, .34, .85], [.9, .9, .95], [.08, .48, .25])
    gifts = [(0.3, red, gold), (1.5, blue, white), (2.7, gold, red),
             (3.9, dark_green, gold), (5.2, white, red)]
    for i, (a, color, ribbon) in enumerate(gifts):
        size = np.array([0.062, 0.048 + 0.012 * (i % 2), 0.062])
        center = ring(0.50, -0.07 + size[1], np.array(a))
        add_box(points, center, size, color, ribbon, 9.2 + 0.35 * i)

    return points.finish()
