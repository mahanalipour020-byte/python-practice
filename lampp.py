import math
import random
import array
import pygame

pygame.mixer.pre_init(44100, -16, 512)
pygame.init()

W, H = 600, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Pull-Cord Lamp")
clock = pygame.time.Clock()

# ---------- Tick sound ----------
def make_tick():
    sr =44100
    n = int(sr*0.07)
    buf = array.array("h")
    channels = pygame.mixer.get_init()[2]
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 80)
        v= (random.uniform(-1, 1) * 0.6 + math.sin(2 * math.pi * 2200 * t) * 0.4) * env
        s = int(v * 28000)
        for _ in range(channels):
            buf.append(s)
    return pygame.mixer.Sound(buffer=buf.tobytes())

tick = make_tick()

# --------- Lamp ----------
LAMP_X = W // 2
SHADE_X = W // 2
SHADE_TOP = 120
SHADE_BOTTOM = 260
BULB_POS = (LAMP_X, SHADE_BOTTOM + 25)

# ---------- Cord (Verlet physics) ----------
ANCHOR = (LAMP_X + 55, SHADE_BOTTOM)
N = 14
SEG = 16
REST = SEG * (N - 1)
points = [[ANCHOR[0], ANCHOR[1] + i * SEG] for i in range(N)]
old = [p[:] for p in points]

dragging = False
pulled = False        # so each pull toggles the lamp only ones
is_on = False
light = 0.0           # for smooth light fade in/out

# ---------- Glow (light halo) ----------
def make_glow(radius=260):
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -4):
        a = int(110 * (1- r / radius) ** 2)
        pygame.draw.circle(surf, (255, 220, 70, a),(radius, radius), r)
    return surf

glow = make_glow()

def lerp (a, b, t):
    return a + (b - a) * t

def lerp_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))

def clamp_to_anchor(pos, max_dist):
    dx, dy = pos[0] - ANCHOR[0], pos[1] - ANCHOR[1]
    d = math.hypot(dx, dy)
    if d > max_dist:
        dx, dy = dx / d * max_dist, dy / d * max_dist
    return ANCHOR[0] + dx, ANCHOR[1] + dy

def update_rope(target):
    # Verlet integration step
    for i in range(1, N):
        x, y = points[i]
        ox, oy = old[i]
        old[i] = [x, y]
        points [i][0] += (x - ox) * 0.985
        points[i][1] += (y - oy) * 0.985 + 0.6

    # Constraint solving (keeps segments at fixed length)
    for _ in range(20):
        points [0][0], points [0][1] = ANCHOR
    if target is not None:
        points[-1][0], points[-1][1] = target
    for i in range(N - 1):
        p1, p2 = points[i], points[i + 1]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        d = math.hypot(dx, dy) or 0.0001
        diff = (d - SEG) / d * 0.5
        if i != 0:
            p1[0] += dx * diff
            p1[1] += dy * diff
        if not (target is not None and i + 1 == N -1):
            p2[0] -= dx * diff
            p2[1] -= dy * diff

running = True
while running:
    mouse = pygame.mouse.get_pos()
    handle = points[-1]

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if math.hypot(mouse[0] - handle[0], mouse[1] - handle[1]) < 30:
                dragging = True
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                dragging = False

    target = None
    if dragging:
        target = clamp_to_anchor(mouse, REST + 70)
        d = math.hypot(target[0] - ANCHOR[0], target[1] - ANCHOR[1])
        # Pulled past the threshold => tick sound and toggle
        if d > REST + 40 and not pulled:
            pulled = True
            is_on = not is_on
            tick.play()
        elif d < REST + 10:
            pulled = False
    else:
        pulled = False

    update_rope(target)

    # Smooth light transition
    light = lerp(light, 1.0 if is_on else 0.0, 0.2)

    # ---------- Drawing ----------
    bg = lerp_color((18, 18, 26), (70, 62, 38), light)
    screen.fill(bg)

    # Ceiling wire
    pygame.draw.line(screen, (60, 60, 60), (LAMP_X, 0), (LAMP_X, SHADE_TOP), 4)

    # Light (cone + halo)
    if light > 0.02:
        cone = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(
            cone,
            (255, 225, 90, int(60 * light)),
            [(LAMP_X - 55, SHADE_BOTTOM), (LAMP_X + 55, SHADE_BOTTOM),
             (LAMP_X + 300, H), (LAMP_X - 300, H)],
        )
        screen.blit(cone, (0, 0))
        g = glow.copy()
        g.set_alpha(int(255 * light))
        screen.blit(g, (BULB_POS[0] - g.get_width() // 2,
                        BULB_POS[1] - g.get_height() // 2))

    # Bulb
    bulb_color = lerp_color((90, 90, 95), (255, 255, 70), light)
    pygame.draw.circle(screen, bulb_color, BULB_POS, 28)
    pygame.draw.circle(screen, (255, 255, 230) if is_on else (120, 120, 125),
                       (BULB_POS[0] - 8, BULB_POS[1]- 8), 6)
  
    # Lamp shade
    pygame.draw.polygon(
        screen, (45, 45, 55),
        [(LAMP_X - 25, SHADE_TOP), (LAMP_X + 25, SHADE_TOP),
         (LAMP_X + 75, SHADE_BOTTOM), (LAMP_X - 75, SHADE_BOTTOM)], 3,
    )
    pygame.draw.polygon(
        screen, (70, 70, 85),
        [(LAMP_X - 25, SHADE_TOP), (LAMP_X + 25, SHADE_TOP),
         (LAMP_X + 75, SHADE_BOTTOM), (LAMP_X - 75, SHADE_BOTTOM)], 3,
    )

    # Cord and handle
    pygame.draw.lines(screen, (200, 200, 205), False, [tuple(p) for p in points], 3)
    hx, hy = points[-1]
    pygame.draw.circle(screen, (200, 190, 180), (int(hx), int(hy)), 11)
    pygame.draw.circle(screen, (120, 100, 30), (int(hx), int(hy)), 11, 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()