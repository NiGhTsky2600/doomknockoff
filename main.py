import pygame
import math

# ─── SETTINGS ───────────────────────────────────────────────
WIDTH, HEIGHT = 640, 480
HALF_HEIGHT = HEIGHT // 2
FPS = 60
FOV = math.pi / 3          # 60° field of view
NUM_RAYS = WIDTH // 4      # one ray every 2 pixels (performance)
MAX_DEPTH = 20
DELTA_ANGLE = FOV / NUM_RAYS
DIST_TO_PROJ_PLANE = (WIDTH // 2) / math.tan(FOV / 2)
SCALE = WIDTH // NUM_RAYS   # width of each wall slice

MOVE_SPEED = 0.05
ROT_SPEED  = 0.03

# ─── COLORS ─────────────────────────────────────────────────
BLACK       = (0,   0,   0  )
WHITE       = (255, 255, 255)
CEILING_COL = (20,  20,  30 )   # dark blue-grey (spooky ceiling)
FLOOR_COL   = (40,  30,  20 )   # dark brown (dirty floor)
WALL_LIGHT  = (180, 60,  60 )   # lit wall — blood red
WALL_DARK   = (80,  20,  20 )   # shadow wall — dark red
RED         = (220, 50,  50 )
GREEN       = (50,  200, 80 )
YELLOW      = (240, 210, 50 )

# ─── MAP ─────────────────────────────────────────────────────
# 1 = wall, 0 = empty space
# This is the "abandoned building" layout
MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,0,0,1,0,0,0,1,1,1,0,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,1,1,0,0,1,1,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]
MAP_WIDTH  = len(MAP[0])
MAP_HEIGHT = len(MAP)
TILE_SIZE  = 40   # pixels per tile in the minimap

# ─── PLAYER ─────────────────────────────────────────────────
class Player:
    def __init__(self):
        self.x     = 1.5   # starting position (in map units)
        self.y     = 1.5
        self.angle = 0.0   # facing right

    def move(self, keys, map_grid):
        sin_a = math.sin(self.angle)
        cos_a = math.cos(self.angle)

        dx, dy = 0, 0

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dx += cos_a * MOVE_SPEED
            dy += sin_a * MOVE_SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dx -= cos_a * MOVE_SPEED
            dy -= sin_a * MOVE_SPEED
        if keys[pygame.K_a]:
            dx += sin_a * MOVE_SPEED
            dy -= cos_a * MOVE_SPEED
        if keys[pygame.K_d]:
            dx -= sin_a * MOVE_SPEED
            dy += cos_a * MOVE_SPEED

        # collision detection (simple AABB)
        margin = 0.2
        if not map_grid[int(self.y)][int(self.x + dx + (margin if dx > 0 else -margin))]:
            self.x += dx
        if not map_grid[int(self.y + dy + (margin if dy > 0 else -margin))][int(self.x)]:
            self.y += dy

        if keys[pygame.K_LEFT]:
            self.angle -= ROT_SPEED
        if keys[pygame.K_RIGHT]:
            self.angle += ROT_SPEED

        self.angle %= 2 * math.pi

# ─── RAYCASTING ─────────────────────────────────────────────
def cast_rays(screen, player, map_grid):
    start_angle = player.angle - FOV / 2

    for ray in range(NUM_RAYS):
        angle = start_angle + ray * DELTA_ANGLE
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)

        # march the ray
        for depth in range(1, MAX_DEPTH * 10):
            depth_f = depth * 0.05
            tx = player.x + cos_a * depth_f
            ty = player.y + sin_a * depth_f

            map_x = int(tx)
            map_y = int(ty)

            if 0 <= map_x < MAP_WIDTH and 0 <= map_y < MAP_HEIGHT:
                if map_grid[map_y][map_x] == 1:
                    # fix fish-eye distortion
                    depth_f *= math.cos(player.angle - angle)

                    # wall height on screen
                    wall_h = int(DIST_TO_PROJ_PLANE / (depth_f + 0.0001))
                    wall_h = min(wall_h, HEIGHT)

                    # shading: closer = brighter
                    shade = max(0, 255 - int(depth_f * 35))
                    # left/right face slightly darker for contrast
                    side_dark = 0.6 if abs(sin_a) > abs(cos_a) else 1.0
                    r = int(180 * (shade / 255) * side_dark)
                    g = int(30  * (shade / 255) * side_dark)
                    b = int(30  * (shade / 255) * side_dark)
                    color = (max(0,min(255,r)), max(0,min(255,g)), max(0,min(255,b)))

                    # draw wall slice
                    x_pos = ray * SCALE
                    wall_rect = pygame.Rect(x_pos, HALF_HEIGHT - wall_h // 2, SCALE, wall_h)
                    pygame.draw.rect(screen, color, wall_rect)
                    break

# ─── MINIMAP ────────────────────────────────────────────────
MINI_SCALE = 8   # pixels per tile in minimap
MINI_OFFSET_X = 10
MINI_OFFSET_Y = 10

def draw_minimap(screen, player, map_grid):
    for row in range(MAP_HEIGHT):
        for col in range(MAP_WIDTH):
            color = (60, 60, 60) if map_grid[row][col] == 0 else (150, 50, 50)
            rect = pygame.Rect(
                MINI_OFFSET_X + col * MINI_SCALE,
                MINI_OFFSET_Y + row * MINI_SCALE,
                MINI_SCALE - 1, MINI_SCALE - 1
            )
            pygame.draw.rect(screen, color, rect)

    # player dot
    px = int(MINI_OFFSET_X + player.x * MINI_SCALE)
    py = int(MINI_OFFSET_Y + player.y * MINI_SCALE)
    pygame.draw.circle(screen, GREEN, (px, py), 3)

    # player direction line
    dx = math.cos(player.angle) * 8
    dy = math.sin(player.angle) * 8
    pygame.draw.line(screen, YELLOW, (px, py), (int(px+dx), int(py+dy)), 2)

# ─── HUD ────────────────────────────────────────────────────
def draw_hud(screen, font):
    # Health bar
    pygame.draw.rect(screen, (80, 0, 0),   (20, HEIGHT - 40, 200, 20))
    pygame.draw.rect(screen, (220, 30, 30),(20, HEIGHT - 40, 160, 20))  # 80% health
    screen.blit(font.render("HP", True, WHITE), (225, HEIGHT - 40))

    # Crosshair
    cx, cy = WIDTH // 2, HEIGHT // 2
    pygame.draw.line(screen, WHITE, (cx - 10, cy), (cx + 10, cy), 1)
    pygame.draw.line(screen, WHITE, (cx, cy - 10), (cx, cy + 10), 1)

    # Controls hint (fades feel)
    hint = font.render("WASD / Arrows = Move & Turn", True, (100, 100, 100))
    screen.blit(hint, (WIDTH - hint.get_width() - 10, HEIGHT - 25))

# ─── MAIN ───────────────────────────────────────────────────
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("PIXEL DOOM — Phase 1: Raycasting Engine")
    clock  = pygame.time.Clock()
    font   = pygame.font.SysFont("monospace", 16)

    player = Player()

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        keys = pygame.key.get_pressed()
        player.move(keys, MAP)

        # ── Draw ──
        # Ceiling
        pygame.draw.rect(screen, CEILING_COL, (0, 0, WIDTH, HALF_HEIGHT))
        # Floor
        pygame.draw.rect(screen, FLOOR_COL, (0, HALF_HEIGHT, WIDTH, HALF_HEIGHT))

        # Walls via raycasting
        cast_rays(screen, player, MAP)

        # Minimap overlay
        draw_minimap(screen, player, MAP)

        # HUD
        draw_hud(screen, font)

        # FPS counter
        fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, WHITE)
        screen.blit(fps_text, (WIDTH - 80, 10))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()