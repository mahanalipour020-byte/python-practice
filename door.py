
import pygame
import math
import random
import sys

pygame.init()

# ==========================================
# SETTINGS
# ==========================================

W, H = 1920, 1080
WINDOW_W, WINDOW_H = 1280, 720

window = pygame.display.set_mode(
    (WINDOW_W, WINDOW_H),
    pygame.RESIZABLE
)
pygame.display.set_caption("THE HIDDEN DOOR")

canvas = pygame.Surface((W, H))
clock = pygame.time.Clock()

pygame.font.init()
title_font = pygame.font.SysFont("arial", 38, bold=True)
font = pygame.font.SysFont("arial", 25)
small_font = pygame.font.SysFont("arial", 19)

random.seed(12)

# ==========================================
# COLORS
# ==========================================

COLORS = {
    "ceiling": (202, 190, 169),
    "wall": (170, 151, 126),
    "wall_light": (190, 172, 147),
    "wall_dark": (105, 89, 72),
    "floor": (85, 76, 65),
    "wood": (105, 65, 36),
    "wood_light": (151, 102, 61),
    "wood_dark": (54, 35, 24),
    "metal": (75, 78, 78),
    "gold": (157, 126, 73),
}

# ==========================================
# HELPERS
# ==========================================

def polygon(surface, color, points):
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, tuple(
        min(255, c + 12) for c in color
    ), points, 2)


def gradient_rect(surface, rect, top, bottom):
    x, y, w, h = rect
    for i in range(h):
        t = i / max(1, h)
        color = tuple(
            int(top[j] * (1 - t) + bottom[j] * t)
            for j in range(3)
        )
        pygame.draw.line(surface, color, (x, y+i), (x+w, y+i))


def draw_wood_grain(surface, rect, color, count=35):
    x, y, w, h = rect

    for _ in range(count):
        gx = random.randint(x + 5, x + w - 5)
        gy = random.randint(y + 5, y + h - 5)
        length = random.randint(15, 100)

        pygame.draw.line(
            surface,
            color,
            (gx, gy),
            (min(x+w, gx+length), gy + random.randint(-2, 2)),
            1
        )


def draw_text(surface, text, position, font, color):
    image = font.render(text, True, color)
    surface.blit(image, position)


# ==========================================
# ROOM
# ==========================================

def draw_room(surface):
    surface.fill((32, 29, 27))

    # Ceiling
    polygon(surface, COLORS["ceiling"], [
        (0, 0), (W, 0), (1510, 365), (410, 365)
    ])

    # Ceiling light gradient
    light = pygame.Surface((W, 365), pygame.SRCALPHA)
    for i in range(365):
        alpha = int(35 * (1 - i / 365))
        pygame.draw.line(
            light, (255, 239, 205, alpha),
            (0, i), (W, i)
        )
    surface.blit(light, (0, 0))

    # Left wall
    polygon(surface, COLORS["wall_dark"], [
        (0, 0), (410, 365), (410, 850), (0, H)
    ])

    # Right wall
    polygon(surface, COLORS["wall"], [
        (W, 0), (1510, 365), (1510, 850), (W, H)
    ])

    # Back wall
    gradient_rect(
        surface,
        (410, 365, 1100, 485),
        (190, 170, 144),
        (139, 118, 94)
    )

    # Wall texture
    for _ in range(180):
        x = random.randint(420, 1500)
        y = random.randint(375, 840)
        shade = random.randint(-9, 9)
        pygame.draw.line(
            surface,
            (max(0, 160+shade), max(0, 140+shade),
             max(0, 116+shade)),
            (x, y), (x+random.randint(5, 30), y), 1
        )

    # Baseboards
    pygame.draw.line(
        surface, (75, 55, 40),
        (410, 850), (1510, 850), 15
    )

    # Floor
    polygon(surface, COLORS["floor"], [
        (0, H), (410, 850), (1510, 850), (W, H)
    ])

    # Floor perspective lines
    for i in range(1, 13):
        x = i * W // 13
        pygame.draw.line(
            surface, (105, 94, 80),
            (960 + (x-960)*0.05, 850),
            (x, H), 2
        )

    for y in range(900, H, 35):
        pygame.draw.line(
            surface, (105, 94, 80),
            (0, y), (W, y), 1
        )

    # Wall picture frames
    for x in (535, 1280):
        pygame.draw.rect(
            surface, (68, 45, 30),
            (x, 480, 110, 155), border_radius=3
        )
        pygame.draw.rect(
            surface, (178, 150, 111),
            (x+9, 489, 92, 137)
        )
        pygame.draw.rect(
            surface, (112, 91, 66),
            (x+18, 498, 74, 119), 3
        )

    # Ceiling trim
    pygame.draw.line(
        surface, (115, 99, 79),
        (410, 365), (1510, 365), 8
    )


# ==========================================
# HIDDEN DOOR
# ==========================================

anchor = (960, 245)
handle_x = 960.0
handle_y = 345.0

pull = 0.0
dragging = False
door_open = False

DOOR_CLICK = pygame.Rect(1000, 250, 380, 420)


def draw_hatch(surface):
    # Opening shadow
    pygame.draw.ellipse(
        surface, (30, 25, 20),
        (770, 175, 390, 190)
    )

    # Hatch frame
    pygame.draw.rect(
        surface, COLORS["wood_dark"],
        (770, 180, 390, 150), border_radius=8
    )

    pygame.draw.rect(
        surface, COLORS["wood_light"],
        (790, 195, 350, 120), border_radius=5
    )

    pygame.draw.rect(
        surface, (62, 43, 29),
        (805, 210, 320, 90), 5
    )

    # Wood grain
    for i in range(7):
        y = 220 + i * 12
        pygame.draw.line(
            surface, (105, 70, 44),
            (815, y), (1115, y+2), 2
        )

    # Hinges
    for x in (1035, 1115):
        pygame.draw.rect(
            surface, COLORS["metal"],
            (x, 195, 17, 35), border_radius=3
        )
        pygame.draw.circle(
            surface, COLORS["gold"], (x+8, 212), 4
        )


def draw_door(surface):
    if pull < 0.025:
        return

    # Door opens downward
    amount = pull

    x1, y1 = 1000, 270
    x2 = 1300
    y2 = 270 + 390 * amount

    points = [
        (x1, y1),
        (x2, y1 + 10 * amount),
        (x2 + 20 * amount, y2),
        (x1 - 20 * amount, y2 - 10)
    ]

    # Door shadow
    shadow_points = [
        (x+18, y+22) for x, y in points
    ]
    pygame.draw.polygon(
        surface, (35, 29, 24), shadow_points
    )

    # Door panel
    polygon(surface, COLORS["wood"], points)

    # Door panels
    for i in range(3):
        t = (i + 1) / 4
        left_x = int(x1 + (x1-20*amount-x1)*t)
        right_x = int(x2 + (x2+20*amount-x2)*t)
        top_y = int(y1 + (y2-10-y1)*t)

        pygame.draw.line(
            surface, (65, 42, 27),
            (left_x+20, top_y),
            (right_x-20, top_y), 4
        )

    # Door border
    pygame.draw.polygon(
        surface, (55, 36, 24), points, 8
    )

    # Door handle
    pygame.draw.circle(
        surface, COLORS["gold"],
        (1255, int(340 + 150*amount)), 13
    )
    pygame.draw.circle(
        surface, (210, 184, 125),
        (1255, int(340 + 150*amount)), 5
    )


# ==========================================
# LADDER
# ==========================================

def draw_ladder(surface):
    if pull < 0.02:
        return

    length = 440 * pull

    top = 285
    bottom = top + length

    left = 875
    right = 1045

    # Ladder shadow
    pygame.draw.line(
        surface, (35, 30, 24),
        (left+16, top), (left+16, bottom), 18
    )
    pygame.draw.line(
        surface, (35, 30, 24),
        (right+16, top), (right+16, bottom), 18
    )

    # Rails
    for x in (left, right):
        pygame.draw.line(
            surface, (75, 43, 25),
            (x, top), (x, bottom), 19
        )
        pygame.draw.line(
            surface, (160, 105, 59),
            (x-3, top), (x-3, bottom), 5
        )

    # Rungs
    count = max(1, int(length / 48))

    for i in range(count + 1):
        y = top + i * length / count

        pygame.draw.line(
            surface, (65, 39, 25),
            (left, int(y)), (right, int(y)), 15
        )
        pygame.draw.line(
            surface, (164, 111, 65),
            (left, int(y)-3), (right, int(y)-3), 7
        )


# ==========================================
# ROPE AND HANDLE
# ==========================================

def draw_rope(surface, time):
    global handle_x, handle_y

    if not dragging:
        swing = math.sin(time * 2.0) * 10

        target_x = anchor[0] + swing
        target_y = anchor[1] + 100 + pull * 80

        handle_x += (target_x-handle_x) * 0.12
        handle_y += (target_y-handle_y) * 0.12

    # Rope shadow
    pygame.draw.line(
        surface, (70, 55, 40),
        anchor, (int(handle_x)+3, int(handle_y)+3), 9
    )

    # Rope
    pygame.draw.line(
        surface, (125, 103, 76),
        anchor, (int(handle_x), int(handle_y)), 6
    )

    pygame.draw.line(
        surface, (190, 165, 125),
        anchor, (int(handle_x)-2, int(handle_y)), 2
    )

    # Square metal handle
    rect = pygame.Rect(
        int(handle_x-17),
        int(handle_y-17),
        34, 34
    )

    pygame.draw.rect(
        surface, (35, 35, 34),
        (rect.x+4, rect.y+5, rect.width, rect.height),
        border_radius=4
    )

    pygame.draw.rect(
        surface, (85, 89, 87),
        rect, border_radius=4
    )

    pygame.draw.rect(
        surface, (175, 179, 170),
        rect, 3, border_radius=4
    )

    pygame.draw.line(
        surface, (210, 210, 200),
        (rect.x+6, rect.y+5),
        (rect.right-6, rect.y+5), 2
    )

    return rect


# ==========================================
# LIGHTING
# ==========================================

def draw_lighting(surface):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)

    # Soft ambient light
    pygame.draw.ellipse(
        overlay, (255, 222, 170, 18),
        (350, 100, 1250, 950)
    )

    # Dark edges
    pygame.draw.rect(
        overlay, (0, 0, 0, 45),
        (0, 0, W, H), 65
    )

    surface.blit(overlay, (0, 0))


# ==========================================
# UI
# ==========================================

def draw_ui(surface):
    panel = pygame.Surface((560, 115), pygame.SRCALPHA)
    panel.fill((20, 20, 20, 175))

    surface.blit(panel, (35, 35))

    draw_text(
        surface, "THE HIDDEN DOOR",
        (60, 50), title_font, (235, 224, 203)
    )

    if pull < 0.03:
        message = "HOLD THE SQUARE HANDLE AND PULL DOWN"
    else:
        message = "CLICK THE DOOR TO CLOSE IT"

    draw_text(
        surface, message,
        (62, 105), small_font, (210, 197, 173)
    )


# ==========================================
# MAIN LOOP
# ==========================================

running = True
time = 0.0

while running:
    dt = min(clock.tick(60) / 1000, 0.04)
    time += dt

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            WINDOW_W = max(640, event.w)
            WINDOW_H = max(360, event.h)
            window = pygame.display.set_mode(
                (WINDOW_W, WINDOW_H), pygame.RESIZABLE
            )

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                mx = event.pos[0] * W / WINDOW_W
                my = event.pos[1] * H / WINDOW_H

                handle_rect = pygame.Rect(
                    handle_x-25, handle_y-25, 50, 50
                )

                if door_open and DOOR_CLICK.collidepoint(mx, my):
                    pull = 0.0
                    door_open = False
                    dragging = False

                elif handle_rect.collidepoint(mx, my):
                    dragging = True

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging = False

    # Pull control
    if dragging:
        mx, my = pygame.mouse.get_pos()

        mx = mx * W / WINDOW_W
        my = my * H / WINDOW_H

        handle_x = max(850, min(1070, mx))
        handle_y = max(310, min(620, my))

        pull = max(
            0.0,
            min(1.0, (handle_y - 345) / 275)
        )

        if pull > 0.04:
            door_open = True

    # Render
    draw_room(canvas)
    draw_hatch(canvas)
    draw_door(canvas)
    draw_ladder(canvas)
    draw_rope(canvas, time)
    draw_lighting(canvas)
    draw_ui(canvas)

    # Scale high-resolution image to window
    scaled = pygame.transform.smoothscale(
        canvas, (WINDOW_W, WINDOW_H)
    )

    window.blit(scaled, (0, 0))
    pygame.display.flip()

pygame.quit()
sys.exit()