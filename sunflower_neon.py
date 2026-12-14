import math
import random
import sys

import pygame

W, H = 900, 700
GROUND = H - 130
T = 50.0
DAY = 0.7
random.seed(5)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Sunflower Neon  -  LEFT/RIGHT arrows move the sun, SPACE speeds up, ESC quits")
clock = pygame.time.Clock()
font = pygame.font.SysFont("segoeui", 22)
small_font = pygame.font.SysFont("segoeui", 16)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bezier(t, p0, p1, p2):
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
    return x, y


def petal_poly(cx, cy, sx, ang, r0, length, width):
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    steps = [(r0 + (i / 8) * length, width * math.sin(math.pi * i / 8) ** 0.8) for i in range(9)]
    poly = [(cx + (dx * r + px * w) * sx, cy + dy * r + py * w) for r, w in steps]
    poly += [(cx + (dx * r - px * w) * sx, cy + dy * r - py * w) for r, w in reversed(steps)]
    return poly


stars = [(random.uniform(0, W), random.uniform(0, GROUND - 100), random.uniform(0, 6.28)) for _ in range(90)]
seeds = [(math.sqrt(i / 220), i * 2.39996) for i in range(220)]
fx = pygame.Surface((W, H))

t_clock = T * 0.03
phi = -0.9
fast = False

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
            fast = not fast

    dt = min(clock.get_time() / 1000, 0.05)
    keys = pygame.key.get_pressed()
    t_clock += dt * (4 if fast else 1)
    if keys[pygame.K_RIGHT]:
        t_clock += dt * 10
    if keys[pygame.K_LEFT]:
        t_clock -= dt * 10
    t = pygame.time.get_ticks() / 1000

    c = (t_clock % T) / T
    if c < DAY:
        s = c / DAY
        h = math.sin(math.pi * s)
        target = -0.9 + 1.8 * s
        s2 = None
    else:
        s2 = (c - DAY) / (1 - DAY)
        h = -0.3 * math.sin(math.pi * s2)
        target = 0.9 - 1.8 * smooth(0.0, 1.0, s2)
        s = None
    phi += (target - phi) * min(1.0, dt * 4)
    bloom = smooth(0.02, 0.4, h)

    # ---------- dark synthwave sky ----------
    k = smooth(-0.1, 0.6, h)
    top = mix((6, 2, 20), (28, 10, 74), k)
    hor = mix((40, 8, 60), (130, 30, 120), k)
    for y in range(0, GROUND, 6):
        pygame.draw.rect(screen, mix(top, hor, (y / GROUND) ** 1.6), (0, y, W, 7))
    pygame.draw.rect(screen, (8, 3, 22), (0, GROUND, W, H - GROUND))

    # ---------- everything neon is drawn on fx, then glowed ----------
    fx.fill((0, 0, 0))

    n_star = clamp(-h / 0.1)
    if n_star > 0:
        for x, y, ph in stars:
            b = int(255 * n_star * (0.5 + 0.5 * math.sin(t * 2 + ph)))
            pygame.draw.circle(fx, (b, b, b), (int(x), int(y)), 1)

    # neon sun / moon
    if s is not None:
        sx_, sy_ = W * (0.08 + 0.84 * s), GROUND + 10 - (GROUND - 110) * math.sin(math.pi * s)
        pygame.draw.circle(fx, (255, 70, 150), (int(sx_), int(sy_)), 42, 3)
        pygame.draw.circle(fx, (255, 150, 40), (int(sx_), int(sy_)), 28, 2)
        for i in range(12):
            a = i * math.pi / 6 + t * 0.4
            pygame.draw.line(fx, (255, 200, 60), (sx_ + 56 * math.cos(a), sy_ + 56 * math.sin(a)), (sx_ + 74 * math.cos(a), sy_ + 74 * math.sin(a)), 2)
    else:
        mx_, my_ = W * (0.1 + 0.8 * s2), GROUND + 10 - (GROUND - 140) * math.sin(math.pi * s2)
        pygame.draw.circle(fx, (130, 200, 255), (int(mx_), int(my_)), 28, 3)

    # grid floor
    pygame.draw.line(fx, (255, 60, 220), (0, GROUND), (W, GROUND), 2)
    for i in range(-14, 15):
        pygame.draw.line(fx, (150, 40, 200), (W / 2 + i * 38, GROUND), (W / 2 + i * 38 * 6, H), 1)
    for i in range(8):
        z = ((i + (t * 0.3) % 1) / 8)
        y = GROUND + (H - GROUND) * z ** 2
        pygame.draw.line(fx, (150, 40, 200), (0, y), (W, y), 1)

    # stem
    droop = 30 * (1 - bloom)
    p0 = (W / 2, GROUND + 10)
    p1 = (W / 2, GROUND - 170)
    p2 = (W / 2 + phi * 45, GROUND - 290 + droop)
    stem_pts = [bezier(i / 40, p0, p1, p2) for i in range(41)]
    pygame.draw.lines(fx, (60, 255, 130), False, stem_pts, 4)

    # leaves
    for f, side in ((0.35, 1), (0.58, -1)):
        bx, by = bezier(f, p0, p1, p2)
        ang = (-0.5 if side > 0 else math.pi + 0.5) + 0.07 * math.sin(t * 0.9 + f * 5)
        pygame.draw.polygon(fx, (40, 255, 170), petal_poly(bx, by, 1, ang, 0, 115, 27), 2)

    # head
    cx, cy = p2[0] + math.sin(phi) * 18, p2[1] - 10
    sx = max(0.3, math.cos(phi))
    R = 58 * (0.72 + 0.28 * bloom)
    rings = (
        (16, 0.0, (40, 255, 200), (255, 60, 210), 62, 16),
        (16, math.pi / 16, (90, 255, 170), (255, 225, 50), 54, 14),
    )
    for n, off, closed, opened, ln, wd in rings:
        col = mix(closed, opened, bloom)
        for j in range(n):
            a = 2 * math.pi * j / n + off + 0.05 * math.sin(t * 1.2 + j)
            pygame.draw.polygon(fx, col, petal_poly(cx, cy, sx, a, R * 0.85, ln * (0.15 + 0.85 * bloom), wd * (0.3 + 0.7 * bloom)), 2)

    pygame.draw.ellipse(fx, (255, 140, 30), (cx - R * sx, cy - R, 2 * R * sx, 2 * R), 3)
    for r, th in seeds:
        col = mix((255, 90, 30), (60, 230, 255), r)
        pygame.draw.circle(fx, col, (int(cx + r * R * 0.92 * math.cos(th) * sx), int(cy + r * R * 0.92 * math.sin(th))), 1)

    # ---------- compose with glow ----------
    screen.blit(fx, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    for size in (3, 8):
        small = pygame.transform.smoothscale(fx, (W // size, H // size))
        screen.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    label = "Night" if s is None else "Sunrise" if s < 0.15 else "Morning" if s < 0.4 else "Noon" if s < 0.6 else "Afternoon" if s < 0.85 else "Sunset"
    for txt, f_, pos, col in (("Sunflower Neon", font, (20, 16), (255, 120, 230)), (label, small_font, (20, 46), (140, 230, 255))):
        screen.blit(f_.render(txt, True, col), pos)

    pygame.display.flip()
    clock.tick(60)
