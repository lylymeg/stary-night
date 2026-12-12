import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Starry Night Voxel Swirl — Black Cat & Golden Night")
clock = pygame.time.Clock()

# Modes d'ambiance : Nuit Bleue Classique / Nuit Dorée
NIGHT_MODES = [
    {
        "name": "Nuit Bleue",
        "sky": (14, 24, 58),
        "swirl_a": (48, 86, 152),
        "swirl_b": (108, 162, 214),
        "hill": (20, 28, 56),
        "ground": (18, 24, 44),
    },
    {
        "name": "Nuit Dorée",
        "sky": (24, 19, 44),
        "swirl_a": (86, 62, 128),
        "swirl_b": (218, 168, 74),
        "hill": (32, 24, 48),
        "ground": (24, 19, 36),
    },
]

STAR_GOLD = (255, 218, 88)
STAR_HALO = (255, 236, 158)
SUNFLOWER_PETAL = (252, 198, 42)
SUNFLOWER_BRIGHT = (255, 226, 92)
SUNFLOWER_CENTER = (92, 54, 34)
STEM_GREEN = (62, 118, 58)
CYPRESS_DARK = (24, 34, 38)
VILLAGE_WARM = (255, 206, 108)
CAT_BLACK = (28, 28, 42)
CAT_HIGHLIGHT = (56, 56, 78)
CAT_EYE = (255, 224, 96)
OUTLINE = (14, 15, 24)
TEXT_COLOR = (246, 248, 255)
GRAY = (144, 154, 182)

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class VoxelBrushStroke:
    def __init__(self, x, y, color, speed_scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.size = random.choice([6, 8, 10])
        self.speed_scale = speed_scale
        self.phase = random.uniform(0, math.pi * 2)
        self.life = random.randint(140, 240)
        self.max_life = self.life

    def update(self, mouse_pos, ticks):
        self.phase += 0.045
        swirl_x = 480 + math.sin(ticks * 0.0008 + self.y * 0.006) * 140
        swirl_y = 235 + math.cos(ticks * 0.0007 + self.x * 0.005) * 75
        dx = self.x - swirl_x
        dy = self.y - swirl_y
        angle = math.atan2(dy, dx) + math.pi * 0.52

        vx = math.cos(angle) * 1.45 * self.speed_scale
        vy = math.sin(angle) * 1.15 * self.speed_scale

        if mouse_pos[1] > 70:
            mdx = mouse_pos[0] - self.x
            mdy = mouse_pos[1] - self.y
            dist = math.hypot(mdx, mdy)
            if 0 < dist < 130:
                pull = (130 - dist) / 130 * 0.04
                vx += (mdx / dist) * pull * 18
                vy += (mdy / dist) * pull * 18

        self.x += vx
        self.y += vy
        self.life -= 1

        if self.x < 10:
            self.x = WIDTH - 15
        elif self.x > WIDTH - 10:
            self.x = 15
        if self.y < 75:
            self.y = 430
        elif self.y > 445:
            self.y = 85

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(30, min(220, int((self.life / self.max_life) * 220)))
        s = pygame.Surface((self.size + 4, self.size + 4), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha), (2, 2, self.size, self.size))
        surface.blit(s, (int(self.x) - self.size // 2, int(self.y) - self.size // 2))


class VoxelStar:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.phase += 0.06

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pulse = 0.85 + 0.25 * math.sin(self.phase)

        halo_r = int(28 * pulse)
        halo = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
        pygame.draw.rect(halo, (*STAR_HALO, 45), (0, 0, halo_r * 2, halo_r * 2))
        surface.blit(halo, (ix - halo_r, iy - halo_r))

        pygame.draw.rect(surface, OUTLINE, (ix - 9, iy - 5, 18, 10))
        pygame.draw.rect(surface, OUTLINE, (ix - 5, iy - 9, 10, 18))
        pygame.draw.rect(surface, STAR_GOLD, (ix - 7, iy - 3, 14, 6))
        pygame.draw.rect(surface, STAR_GOLD, (ix - 3, iy - 7, 6, 14))
        pygame.draw.rect(surface, (255, 252, 225), (ix - 3, iy - 3, 6, 6))


class FallingStar:
    def __init__(self, x=None, y=None):
        self.x = float(x if x is not None else random.uniform(60, WIDTH - 140))
        self.y = float(y if y is not None else random.uniform(75, 210))
        self.vx = random.uniform(3.2, 5.4)
        self.vy = random.uniform(2.6, 4.4)
        self.life = 55
        self.max_life = 55

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((48, 32), pygame.SRCALPHA)
        pygame.draw.line(s, (*STAR_GOLD, alpha // 2), (2, 28), (38, 6), 2)
        pygame.draw.rect(s, (*STAR_GOLD, alpha), (36, 4, 6, 6))
        pygame.draw.rect(s, (255, 252, 225, alpha), (38, 6, 2, 2))
        surface.blit(s, (int(self.x) - 38, int(self.y) - 6))


class VoxelSunflower:
    def __init__(self, x, y, scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.scale = scale
        self.sway_phase = random.uniform(0, math.pi * 2)

    def draw(self, surface, ticks):
        sway = int(math.sin(ticks * 0.0025 + self.sway_phase) * 2)
        ix, iy = int(self.x), int(self.y)
        s = self.scale

        stem_h = int(34 * s)
        pygame.draw.rect(surface, OUTLINE, (ix - 3, iy - stem_h, 6, stem_h))
        pygame.draw.rect(surface, STEM_GREEN, (ix - 2, iy - stem_h + 1, 4, stem_h - 2))

        fx, fy = ix + sway, iy - stem_h - int(8 * s)
        pw = int(20 * s)
        ph = int(20 * s)
        pygame.draw.rect(surface, OUTLINE, (fx - pw // 2 - 1, fy - ph // 2 - 1, pw + 2, ph + 2))
        pygame.draw.rect(surface, SUNFLOWER_PETAL, (fx - pw // 2, fy - ph // 2, pw, ph))
        pygame.draw.rect(surface, SUNFLOWER_BRIGHT, (fx - pw // 2 + 2, fy - ph // 2 + 2, pw - 4, ph - 4))

        cw = int(10 * s)
        ch = int(10 * s)
        pygame.draw.rect(surface, SUNFLOWER_CENTER, (fx - cw // 2, fy - ch // 2, cw, ch))


class VoxelBlackCat:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = 0.0

    def update(self):
        self.phase += 0.05

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        tail_sway = int(math.sin(self.phase * 1.4) * 4)
        blink = int(math.sin(self.phase * 0.6) * 20) == 10

        # Queue cubique ondulante à droite
        pygame.draw.rect(surface, OUTLINE, (ix + 10, iy - 12 + tail_sway // 2, 12, 6))
        pygame.draw.rect(surface, CAT_BLACK, (ix + 11, iy - 11 + tail_sway // 2, 10, 4))
        pygame.draw.rect(surface, OUTLINE, (ix + 18, iy - 20 + tail_sway, 6, 10))
        pygame.draw.rect(surface, CAT_BLACK, (ix + 19, iy - 19 + tail_sway, 4, 8))

        # Corps assis cubique noir
        pygame.draw.rect(surface, OUTLINE, (ix - 12, iy - 18, 24, 18))
        pygame.draw.rect(surface, CAT_BLACK, (ix - 10, iy - 16, 20, 14))
        pygame.draw.rect(surface, CAT_HIGHLIGHT, (ix - 7, iy - 14, 6, 10))

        # Tête cubique relevée vers le ciel
        pygame.draw.rect(surface, OUTLINE, (ix - 11, iy - 32, 22, 16))
        pygame.draw.rect(surface, CAT_BLACK, (ix - 9, iy - 30, 18, 12))

        # Oreilles pointues cubiques
        pygame.draw.rect(surface, OUTLINE, (ix - 10, iy - 38, 6, 7))
        pygame.draw.rect(surface, CAT_BLACK, (ix - 9, iy - 37, 4, 5))
        pygame.draw.rect(surface, OUTLINE, (ix + 4, iy - 38, 6, 7))
        pygame.draw.rect(surface, CAT_BLACK, (ix + 5, iy - 37, 4, 5))

        # Grands yeux jaunes levés vers les étoiles
        if blink:
            pygame.draw.rect(surface, CAT_EYE, (ix - 6, iy - 25, 4, 1))
            pygame.draw.rect(surface, CAT_EYE, (ix + 2, iy - 25, 4, 1))
        else:
            pygame.draw.rect(surface, CAT_EYE, (ix - 6, iy - 27, 4, 4))
            pygame.draw.rect(surface, CAT_EYE, (ix + 2, iy - 27, 4, 4))
            pygame.draw.rect(surface, OUTLINE, (ix - 5, iy - 26, 2, 3))
            pygame.draw.rect(surface, OUTLINE, (ix + 3, iy - 26, 2, 3))


def draw_van_gogh_voxel_scene(surface, mode, ticks):
    sky_bg = mode["sky"]
    surface.fill(sky_bg)

    # Croissant de lune voxel doré
    mx, my = WIDTH - 145, 118
    halo = pygame.Surface((96, 96), pygame.SRCALPHA)
    pygame.draw.rect(halo, (*STAR_HALO, 42), (0, 0, 96, 96))
    surface.blit(halo, (mx - 48, my - 48))
    pygame.draw.rect(surface, OUTLINE, (mx - 20, my - 20, 40, 40))
    pygame.draw.rect(surface, STAR_GOLD, (mx - 18, my - 18, 36, 36))
    pygame.draw.rect(surface, sky_bg, (mx - 6, my - 16, 26, 26))

    # Collines cubiques à l'horizon
    block = 24
    for bx in range(0, WIDTH + block, block):
        hill_h = int(75 + math.sin(bx * 0.008) * 28 + math.cos(bx * 0.015) * 14)
        top_y = HEIGHT - 155 - hill_h
        for by in range(top_y, HEIGHT - 90, block):
            pygame.draw.rect(surface, mode["hill"], (bx, by, block, block))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block, block), 1)

    # Petit village cubique
    for vx, vw, vh in [(470, 32, 34), (512, 26, 26), (546, 36, 40), (592, 28, 28)]:
        vy = HEIGHT - 135 - vh
        pygame.draw.rect(surface, OUTLINE, (vx, vy, vw, vh))
        pygame.draw.rect(surface, (44, 54, 86), (vx + 2, vy + 2, vw - 4, vh - 4))
        pygame.draw.rect(surface, VILLAGE_WARM, (vx + 7, vy + 9, 5, 5))
        if vw > 30:
            pygame.draw.rect(surface, VILLAGE_WARM, (vx + 18, vy + 9, 5, 5))

    # Cyprès cubique sombre à gauche
    cx = 165
    for seg_i, (sw, sh) in enumerate([(52, 48), (44, 54), (36, 58), (26, 52), (16, 38)]):
        sy = HEIGHT - 135 - (seg_i + 1) * 44
        sx = cx - sw // 2 + int(math.sin(ticks * 0.002 + seg_i) * 2)
        pygame.draw.rect(surface, OUTLINE, (sx - 1, sy - 1, sw + 2, sh + 2))
        pygame.draw.rect(surface, CYPRESS_DARK, (sx, sy, sw, sh))

    # Premier plan voxel sombre en bas
    for bx in range(0, WIDTH + block, block):
        for by in range(HEIGHT - 135, HEIGHT + block, block):
            pygame.draw.rect(surface, mode["ground"], (bx, by, block, block))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block, block), 1)


def create_strokes(mode, count=85):
    strokes = []
    palette = [mode["swirl_a"], mode["swirl_b"], STAR_GOLD]
    weights = [0.42, 0.36, 0.22]
    for _ in range(count):
        col = random.choices(palette, weights=weights, k=1)[0]
        strokes.append(
            VoxelBrushStroke(
                random.uniform(40, WIDTH - 40),
                random.uniform(80, 420),
                col,
            )
        )
    return strokes


mode_idx = 0
strokes = create_strokes(NIGHT_MODES[mode_idx], 85)
stars = [
    VoxelStar(250, 145),
    VoxelStar(420, 115),
    VoxelStar(625, 155),
    VoxelStar(355, 255),
]
sunflowers = [
    VoxelSunflower(290, HEIGHT - 58, scale=1.05),
    VoxelSunflower(340, HEIGHT - 42, scale=0.9),
    VoxelSunflower(760, HEIGHT - 62, scale=1.1),
    VoxelSunflower(815, HEIGHT - 44, scale=0.95),
]
falling_stars = []
shower_timer = 0
black_cat = VoxelBlackCat(540, HEIGHT - 64)

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()
    current_mode = NIGHT_MODES[mode_idx]

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = mouse_pos
            if 80 <= my <= 430 and len(stars) < 12:
                stars.append(VoxelStar(mx, my))
                for _ in range(8):
                    strokes.append(VoxelBrushStroke(mx, my, STAR_GOLD, speed_scale=1.35))
            elif HEIGHT - 125 <= my <= HEIGHT - 25 and len(sunflowers) < 18:
                sunflowers.append(VoxelSunflower(mx, my, scale=random.choice([0.85, 1.0, 1.1])))
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_g:
                mode_idx = (mode_idx + 1) % len(NIGHT_MODES)
                strokes = create_strokes(NIGHT_MODES[mode_idx], 85)
            elif event.key == pygame.K_e:
                shower_timer = 90
                for _ in range(8):
                    falling_stars.append(FallingStar())
            elif event.key == pygame.K_b:
                for st in create_strokes(current_mode, 25):
                    st.speed_scale = 1.45
                    strokes.append(st)
            elif event.key == pygame.K_r:
                mode_idx = 0
                strokes = create_strokes(NIGHT_MODES[mode_idx], 85)
                stars = [
                    VoxelStar(250, 145),
                    VoxelStar(420, 115),
                    VoxelStar(625, 155),
                    VoxelStar(355, 255),
                ]
                sunflowers = [
                    VoxelSunflower(290, HEIGHT - 58, scale=1.05),
                    VoxelSunflower(760, HEIGHT - 62, scale=1.1),
                ]
                falling_stars.clear()
                shower_timer = 0

    if shower_timer > 0:
        shower_timer -= 1
        if shower_timer % 8 == 0:
            falling_stars.append(FallingStar())

    if len(strokes) > 150:
        strokes = strokes[-150:]

    ticks = pygame.time.get_ticks()
    for s in strokes:
        s.update(mouse_pos, ticks)
    for st in stars:
        st.update()
    for fs in falling_stars[:]:
        fs.update()
        if fs.life <= 0:
            falling_stars.remove(fs)
    black_cat.update()

    draw_van_gogh_voxel_scene(screen, current_mode, ticks)

    for s in strokes:
        s.draw(screen)
    for st in stars:
        st.draw(screen)
    for fs in falling_stars:
        fs.draw(screen)
    for sf in sorted(sunflowers, key=lambda item: item.y):
        sf.draw(screen, ticks)
    black_cat.draw(screen)

    title_txt = font_medium.render("STARRY NIGHT VOXEL SWIRL — CHAT NOIR & NUIT DORÉE", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Mode : {current_mode['name']} | Tournesols : {len(sunflowers)} | Étoiles : {len(stars)}",
        True,
        SUNFLOWER_BRIGHT,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC : Étoile / Tournesol | G : Nuit Dorée | E : Pluie d'étoiles | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()