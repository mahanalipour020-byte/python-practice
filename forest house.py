import math
import random

import pygame

pygame.init()
W, H = 900, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Forest House Chimney")
clock = pygame.time.Clock()

# ---------- chimney ----------
CHIMNEY = pygame.Rect(500, 225, 36, 75)
CAP = pygame.Rect(494, 217, 48, 10)
CLICK_AREA = CHIMNEY.union(CAP)  # only this area reacts to mouse clicks
SMOKE_ORIGIN = (518, 212)

SMOKE_COLOR = (205, 205, 205)  # light gray, like a real fireplace
SMOKE_DURATION = 5.0  # seconds of smoke per click


# ---------- Static background ----------
def pine(surface, x, base_y, h, shade):
    w = h * 0.45
    pygame.draw.rect(surface, (80, 50, 25), (x - 4, base_y - 12, 8, 12))
    for i in range(3):
        top = base_y - h + i * h * 0.22
        bottom = base_y - 10 - (2 - i) * h * 0.2
        half = w / 2 + i * 4 + 6
        pygame.draw.polygon(surface, shade, [(x, top), (x - half, bottom), (x + half, bottom)])


def build_background():
    bg = pygame.Surface((W, H))
    # sky gradient
    for y in range(H):
         t = y / H
         c = (int(120 + 90 * t), int(170 + 60 * t), int(235 - 10 * t))
         pygame.draw.line(bg, c, (0, y), (W, y))
    # sun
    pygame.draw.circle(bg, (255, 240, 170), (780, 90), 40)
    # far hills
    pygame.draw.ellipse(bg, (70, 130, 90), (-150, 380, 700, 300))
    pygame.draw.ellipse(bg, (60, 120, 80), (350, 400, 800, 300))
    # ground
    pygame.draw.rect(bg, (50, 105, 55), (0, 480, W, H - 480))

    random.seed(7)
    # back trees
    for x in range(-10, W + 40, 55):
        pine(bg, x + random.randint(-10, 10), 470, random.randint(150, 210), (30, 90, 55))

    # house body
    pygame.draw.rect(bg, (170, 120, 75), (330, 330, 240, 150))
    for y in range(340, 480, 14):  # wooden planks
        pygame.draw.line(bg, (145, 100, 62), (330, y), (570, y), 2)
    # chimney (drawn before roof so it looks like it comes out of it)
    pygame.draw.rect(bg, (150, 70, 60), CHIMNEY)
    for y in range(CHIMNEY.top + 8, CHIMNEY.bottom, 12):
        pygame.draw.line(bg, (110, 50, 45), (CHIMNEY.left, y), (CHIMNEY.right, y), 2)
    pygame.draw.rect(bg, (120, 60, 55), CAP)
    # roof
    pygame.draw.polygon(bg, (110, 45, 40), [(305, 335), (595, 335), (450, 225)])
    pygame.draw.polygon(bg, (85, 35, 32), [(305, 335), (595, 335), (450, 225)], 4)
    # door
    pygame.draw.rect(bg, (90, 55, 30), (430, 400, 50, 80))
    pygame.draw.circle(bg, (230, 200, 90), (470, 442), 4)
    # windows
    for wx in (350, 515):
        pygame.draw.rect(bg, (250, 220, 130), (wx, 375, 40, 40))
        pygame.draw.rect(bg, (90, 55, 30), (wx, 375, 40, 40), 4)
        pygame.draw.line(bg, (90, 55, 30), (wx + 20, 375), (wx + 20, 415), 3)
        pygame.draw.line(bg, (90, 55, 30), (wx, 395), (wx + 40, 395), 3)

    # front trees
    for x, h in [(60, 260), (150, 200), (790, 250), (860, 190), (700, 170)]:
        pine(bg, x, 520, h, (20, 75, 45))
    # path
    pygame.draw.polygon(bg, (150, 125, 90), [(430, 480), (480, 480), (540, H), (380, H)])
    return bg


background = build_background()


# ---------- Smoke ----------
class Puff:
    def __init__(self):
        self.x, self.y = SMOKE_ORIGIN
        self.x += random.uniform(-6, 6)
        self.r = random.uniform(5, 9)
        self.age = 0.0
        self.life = random.uniform(3.0, 4.5)
        self.vy = random.uniform(35, 55)
        self.drift = random.uniform(8, 22)  # light wind to the right
        self.phase = random.uniform(0, math.tau)
        self.max_alpha = random.randint(120, 170)

    def update(self, dt):
        self.age += dt
        self.y -= self.vy * dt
        self.x += (self.drift + 12 * math.sin(self.age * 2 + self.phase)) * dt
        self.r += 14 * dt
        self.vy *= 1 - 0.1 * dt

    @property
    def alive(self):
        return self.age < self.life

    def draw(self, surface):
        t = self.age / self.life
        alpha = int(self.max_alpha * (1 - t) ** 1.5 * min(1, self.age * 5))
        size = int(self.r * 2)
        puff = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(puff, (*SMOKE_COLOR, alpha), (size // 2, size // 2), int(self.r))
        surface.blit(puff, (self.x - self.r, self.y - self.r))


puffs = []
smoke_time = 0.0
spawn_acc = 0.0

# ---------- Main loop ----------
running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if CLICK_AREA.collidepoint(event.pos):
                smoke_time = SMOKE_DURATION

    # hand cursor over the chimney
    if CLICK_AREA.collidepoint(pygame.mouse.get_pos()):
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
    else:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    # emit smoke
    if smoke_time > 0:
        smoke_time -= dt
        spawn_acc += dt
        while spawn_acc > 0.06:
            spawn_acc -= 0.06
            puffs.append(Puff())

    for p in puffs:
        p.update(dt)
    puffs = [p for p in puffs if p.alive]

    screen.blit(background, (0, 0))
    for p in puffs:
        p.draw(screen)
    pygame.display.flip()

pygame.quit()     