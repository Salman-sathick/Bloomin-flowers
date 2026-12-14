import math
import random
import sys

import pygame

W, H = 900, 700
random.seed(7)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Kyōsuke Bloom  -  SPACE or click to replay, ESC to quit")
clock = pygame.time.Clock()

# ---------- background: night sky with a moon glow ----------
bg = pygame.Surface((W, H))
for y in range(H):
    k = y / H
    pygame.draw.line(bg, (int(4 + 10 * k), int(8 + 16 * k), int(22 + 30 * k)), (0, y), (W, y))
MX, MY = 150, 130
for r in range(260, 0, -4):
    a = (1 - r / 260) ** 2
    tmp = pygame.Surface((r * 2, r * 2))
    pygame.draw.circle(tmp, (int(50 * a), int(80 * a), int(120 * a)), (r, r), r)
    bg.blit(tmp, (MX - r, MY - r), special_flags=pygame.BLEND_RGB_ADD)
pygame.draw.circle(bg, (235, 245, 255), (MX, MY), 26)

# ---------- helpers ----------
def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def bezier(t, p0, p1, p2):
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
    return x, y


def make_shape(n):
    """Random particles inside a leaf/petal shape: (along, across, brightness, phase)."""
    pts = []
    for _ in range(n):
        u = random.random() ** 0.85
        if random.random() < 0.4:
            v = random.choice((-1, 1)) * random.uniform(0.85, 1)  # outline
        else:
            v = random.uniform(-1, 1)
        pts.append((u, v, random.uniform(0.5, 1), random.uniform(0, 6.28)))
    return pts


def draw_shape(fx, base, ang, length, width, pts, col_a, col_b, t):
    cos_a, sin_a = math.cos(ang), math.sin(ang)
    for u, v, b, ph in pts:
        w = width * math.sin(math.pi * u) ** 0.7
        x, y = u * length, v * w
        px = base[0] + x * cos_a - y * sin_a
        py = base[1] + x * sin_a + y * cos_a
        c = lerp(col_a, col_b, u)
        k = (0.7 + 0.3 * math.sin(t * 3 + ph)) * b
        color = (min(255, int(c[0] * k)), min(255, int(c[1] * k)), min(255, int(c[2] * k)))
        pygame.draw.circle(fx, color, (int(px), int(py)), 2 if b > 0.85 else 1)


# ---------- the flower ----------
P0, P1 = (W / 2, H - 80), (W / 2 - 90, H - 220)
N_PETALS = 9
petals = [(-1 + 2 * k / (N_PETALS - 1), make_shape(170)) for k in range(N_PETALS)]
leaf_l, leaf_r = make_shape(120), make_shape(120)
stem = [(random.random(), random.gauss(0, 3), random.uniform(0.5, 1)) for _ in range(260)]
embers = [(W / 2 + random.gauss(0, 90), H - 78 + random.gauss(0, 5), random.uniform(0, 6.28)) for _ in range(110)]
dust = [[random.uniform(0, W), random.uniform(0, H), random.uniform(8, 28), random.uniform(0, 6.28)] for _ in range(70)]

PETAL_A, PETAL_B = (210, 248, 255), (70, 120, 255)
LEAF_A, LEAF_B = (110, 240, 180), (20, 130, 120)

fx = pygame.Surface((W, H))
t0 = pygame.time.get_ticks()

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE):
            t0 = pygame.time.get_ticks()

    dt = clock.get_time() / 1000
    t = (pygame.time.get_ticks() - t0) / 1000
    grow = min(1.0, t / 2.5)                      # stem rises first
    p = max(0.0, min(1.0, (t - 2.5) / 7))         # then the flower blooms
    bloom = p * p * (3 - 2 * p)
    sway = 14 * math.sin(t * 0.9)
    P2 = (W / 2 + sway, H - 340)

    fx.fill((0, 0, 0))

    # stem
    for s, off, b in stem:
        if s <= grow:
            x, y = bezier(s, P0, P1, P2)
            k = (0.6 + 0.4 * math.sin(t * 2 + s * 9)) * b
            pygame.draw.circle(fx, (int(40 * k), int(200 * k), int(150 * k)), (int(x + off), int(y)), 1)

    # leaves
    if grow > 0.5:
        ls = min(1.0, (grow - 0.5) * 2)
        draw_shape(fx, bezier(0.28, P0, P1, P2), -math.pi / 2 - 1.1 + sway * 0.004, 110 * ls, 20 * ls, leaf_l, LEAF_A, LEAF_B, t)
        draw_shape(fx, bezier(0.45, P0, P1, P2), -math.pi / 2 + 1.0 + sway * 0.004, 95 * ls, 18 * ls, leaf_r, LEAF_A, LEAF_B, t)

    # petals
    tip = bezier(grow, P0, P1, P2)
    scale = (0.3 + 0.7 * bloom) * grow ** 3 * (1 + 0.02 * math.sin(t * 1.3))
    for f, pts in petals:
        ang = -math.pi / 2 + f * 1.25 * bloom + sway * 0.004
        length = 165 * (1 - 0.25 * abs(f)) * scale
        draw_shape(fx, tip, ang, length, 34 * scale, pts, PETAL_A, PETAL_B, t)

    # glowing heart of the flower
    if grow > 0.9:
        pygame.draw.circle(fx, (150, 220, 255), (int(tip[0]), int(tip[1])), 5)

    # embers on the ground
    for x, y, ph in embers:
        k = 0.5 + 0.5 * math.sin(t * 2 + ph)
        pygame.draw.circle(fx, (int(255 * k), int(120 * k), int(40 * k)), (int(x), int(y)), 1)

    # floating dust
    for d in dust:
        d[1] -= d[2] * dt
        if d[1] < 0:
            d[1], d[0] = H, random.uniform(0, W)
        k = 0.4 + 0.4 * math.sin(t * 2 + d[3])
        pygame.draw.circle(fx, (int(150 * k), int(190 * k), int(255 * k)), (int(d[0] + 6 * math.sin(t + d[3])), int(d[1])), 1)

    # compose: background + sharp particles + two blurred layers for the glow
    screen.blit(bg, (0, 0))
    screen.blit(fx, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    for size in (3, 8):
        small = pygame.transform.smoothscale(fx, (W // size, H // size))
        screen.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    pygame.display.flip()
    clock.tick(60)
