import pygame
import math
import sys
import random

# ========================================================
# DOOM
# ========================================================
# You built the raycaster. Now we add everything that turns
# a 3D corridor into a game:
#
# - A weapon that fires and animates
# - Enemies with health, AI, and death
# - A z-buffer so sprites draw correctly over walls
# - A HUD with Health and ammo
# - A proper level with rooms
#
# NEW CONCEPTS:
# - z-buffer / depth buffer: storing how far away each screen
# column is so we can correctly draw sprites on top of walls
# but behind closer walls. This is how every 3D game works.
# - Sprite billboarding: enemies always face the camera so
# they look 3D even though they're flat images. Doom used
# 8-directional sprites. We use colored rectangles.
# - Game States: Title, playing, dead, win - same pattern
# you've used in every game, now in a 3D context.
# =============================================================

pygame.init()

RENDER_W = 320
RENDER_H = 240
SCALE    = 3
WIDTH    = RENDER_W * SCALE
HEIGHT   = RENDER_H * SCALE
FPS      = 60

screen      = pygame.display.set_mode((WIDTH, HEIGHT))
render_surf = pygame.Surface((RENDER_W, RENDER_H))
pygame.display.set_caption("DOOM")
clock       = pygame.time.Clock()
font        = pygame.font.SysFont("monospace", 16, bold=True)
font_large  = pygame.font.SysFont("monospace", 48, bold=True)
font_med    = pygame.font.SysFont("monospace", 24, bold=True)

# -- Colors --
BLACK           = (0,    0,    0)
WHITE           = (255, 255, 255)
GRAY            = (80,  80,   80)
DARK_GRAY       = (30,  30,   30)
RED             = (200, 40,   40)
DARK_RED        = (120, 20,   20)
GREEN           = (40,  180,  40)
DARK_GREEN      = (20,  80,   20)
YELLOW          = (220, 200,  40)
ORANGE          = (220, 120,  20)
BROWN           = (100, 60,   20)
CEILING_COL     = (18,  18,   32)
FLOOR_COL       = (45,  35,   25)

WALL_COLORS = {
    1: (110, 110, 110),
    2: (150, 45, 45  ),
    3: (45, 45, 45   ),
    4: (140, 120, 35 ),
    5: (40, 120, 40  ),
}

# ============================================
# MAP 
# 0=floor, 1-5=wall types, 9=exit
# WHY a bigger map? More rooms = more interesting gameplay
# Notice how it's still just a 2D grid of numbers - the same
# concepts from Pac-Man, just read differently.
# =============================================
MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,0,2,2,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,3,0,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,3,0,0,0,1],
    [1,0,0,0,0,0,0,0,1,1,0,1,1,1,0,1,1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,1,1,1,1,1,0,0,0,0,0,0,0,1,1,1,1,1,0,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,0,0,1],
    [1,0,0,4,0,0,0,5,5,5,0,0,0,5,5,5,0,0,0,0,4,0,0,1],
    [1,0,0,0,0,0,0,5,0,5,0,0,0,5,0,5,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,5,0,5,0,0,0,5,0,5,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,9,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

MAP_ROWS = len(MAP)
MAP_COLS = len(MAP[0])

def is_wall(x, y):
    ix, iy = int(x), int(y)
    if ix < 0 or ix >= MAP_COLS or iy < 0 or iy >= MAP_ROWS:
        return True
    return MAP[iy][ix] not in (0, 9)

def is_exit(x, y):
    return MAP[int(y)][int(x)] == 9

# =============================================================
# PLAYER
# =============================================================
player_x        = 2.5
player_y        = 2.5
player_angle    = 0.0
player_hp       = 100
player_ammo     = 50
MOVE_SPEED      = 0.07
ROT_SPEED       = 0.045
PLAYER_RADIUS   = 0.3       # collision radius in map units

def move_player(dx, dy):
    # WHY radius-based collision
    # Checking a single point lets you clip through thin walls.
    # Offsetting by PLAYER_RADIUS gives a proper body size
    global player_x, player_y
    nx = player_x + dx
    ny = player_y + dy
    if not is_wall(nx + PLAYER_RADIUS * (1 if dx > 0 else -1), player_y):
        player_x = nx
    if not is_wall(player_x, ny + PLAYER_RADIUS * (1 if dy > 0 else -1)):
        player_y = ny

# ===================================================================
# RAYCASTING + Z-BUFFER
# WHY a z-buffer?
# When we draw sprites (enemies) we need to know if a wall
# is in the front of them. The z-buffer stores the distance of
# each screen column's wall hit. If a sprite column is 
# further away than the wall at that column, we skip it.
# This is the same concept used in all 3D graphics hardware.
# ====================================================================
FOV             = math.pi / 3
HALF_FOV        = FOV / 2
HALF_H          = RENDER_H // 2
PROJ_PLANE_DIST = (RENDER_W / 2) / math.tan(HALF_FOV)
MAX_DEPTH       = 24

z_buffer = [MAX_DEPTH] * RENDER_W   # one depth value per screen column

def cast_ray(px, py, angle):
    ray_dx = math.cos(angle)
    ray_dy = math.sin(angle)
    map_x  = int(px)
    map_y  = int(py)
    
    delta_x = abs(1 / ray_dx) if ray_dx != 0 else 1e30
    delta_y = abs(1 / ray_dy) if ray_dy != 0 else 1e30
    
    if ray_dx < 0:
        step_x = -1
        side_x = (px - map_x) * delta_x
    else:
        step_x = 1
        side_x = (map_x + 1.0 - py) * delta_x
        
    if ray_dy < 0:
        step_y = -1
        side_y = (py - map_y) * delta_y
    else:
        step_y = 1
        side_y = (map_y + 1.0 - py) * delta_y
    
    hit = False
    side = 0
    wall_type = 1
    depth = 0
    
    while not hit and depth < MAX_DEPTH:
        if side_x < side_y:
            side_x += delta_x
            map_x  += step_x
            side    = 0
        else:
            side_y  += delta_y
            map_y   += step_y
            side     = 1
            
        if map_x < 0 or map_x >= MAP_COLS or map_y < 0 or map_y >= MAP_ROWS:
            depth = MAX_DEPTH
            break
        
        t = MAP[map_y][map_x]
        if t > 0 and t != 9:
            hit = True
            wall_type = t
            
        if not hit:
            return MAX_DEPTH, 1, 0
        perp_dist = (side_x - delta_x) if side == 0 else (side_y - delta_y)
        return max(0.001, perp_dist), wall_type, side
    
def render_3d():
    pygame.draw.rect(render_surf, CEILING_COL, (0, 0, RENDER_W, HALF_H))
    pygame.draw.rect(render_surf, FLOOR_COL,   (0, HALF_H, RENDER_W, HALF_H))
    
    for col in range(RENDER_W):
        ray_angle = player_angle - HALF_FOV + (col / RENDER_W) * FOV
        dist, wall_type, side = cast_ray(player_x, player_y, ray_angle)
        
        z_buffer[col] = dist   # store depth for sprite clipping
        
        wall_h      = int(PROJ_PLANE_DIST / dist)
        wall_h      = min(wall_h, RENDER_H)
        draw_start  = max(0, HALF_H - wall_h // 2)
        
        base_color  = WALL_COLORS.get(wall_type, (110, 110, 110))
        if side == 1:
            base_color = tuple(max(0, c - 35) for c in base_color)
            
        shade = max(0.12, 1.0 - dist / MAX_DEPTH)
        color = tuple(int(c * shade) for c in base_color)
        
        pygame.draw.line(render_surf, color,
                         (col, draw_start),
                         (col, draw_start + wall_h))

# ==========================================================================
# ENEMIES
# WHY a class? Same reason as ghosts in Pac-Man - shared
# structure, different positions and state
#
# Sprite billboarding:
# To draw an enemy we project their 3D position onto the 2D
# screen. We transform their world position relative to the
# player, then use the projection formula to get screen coords..
# The enemy always faces the camera (billboarding) which is 
# why Doom enemies look 3D even as flat sprites.
# ============================================================================
class Enemy:
    def __init__(self, x, y, hp=30):
        self.x       = x
        self.y       = y
        self.hp      = hp
        self.max_hp  = hp
        self.alive   = True
        self.speed   = 0.02
        self.state   = "idle"   # "idle" | "chase" | "dead"
        self.anim    = 0        # frame counter for animation
        self.die_timer = 0
        
    def update(self, px, py):
        if not self.alive:
            self.die_timer += 1
            return
        
        self.anim += 1
        dx = px - self.x
        dy = py - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        # WHY activation radius? Enemies only chase when they
        # can "see" you. Keeps far enemies dormant for gameplay.
        if dist < 8:
            self.state = "chase"
            
        if self.state == "chase" and dist > 0.5:
            # Move toward player
            nx = self.x + (dx / dist) * self.speed
            ny = self.y + (dy / dist) * self.speed
            if not is_wall(nx, self.y):
                self.x = nx
            if not is_wall(self.x, ny):
                self.y = ny
                
            # Attack player if close
            if dist < 0.8 and self.anim % 60 == 0:
                return "attack"    # signal to main loop
            
        return None
    
    def take_damage(self, dmg):
        self.hp -= dmg
        if self.hp <= 0:
            self.hp    = 0
            self.alive = False
            self.state = "dead"
        
    def draw_on_screen(self, px, py, pangle):
        if self.die_timer > 30:
            return
        
        # ===================================================
        # SPRITE PROJECTION
        # WHY this math? We need to transform the enemy's
        # position from world space into camera space.
        #
        # 1. Translate: subtract player position to get 
        #    enemy position relative to player
        # 2. Rotate: transform into camera-aligned coords
        #    using the inverse camera matrixroot
        # 3. Project: divide by camera depth to get screen x
        #    and scale by distance to get screen height
        # ====================================================
        dx = self.x - px
        dy = self.y - py
        
        # Camera plane perpendicular to view direction
        cam_x = math.cos(pangle)
        cam_y = math.sin(pangle)
        plane_x = -math.sin(pangle) * 0.66
        plane_y =  math.cos(pangle) * 0.66
        
        # Inverse determinant for the 2x2 matrix
        inv_det = 1.0 / (plane_x * cam_y - cam_x * plane_y)
        
        # Transform to camera space
        transform_x = inv_det * ( cam_y * dx - cam_x * dy)
        transform_y = inv_det * (-plane_y * dx + plane_x * dy)
        
        # WHY check transform_y > 0? If negative, enemy is 
        # behind the player - don't draw it.
        if transform_y <= 0.1:
            return
        
        # Screen x position of sprite center
        sprite_screen_x = int((RENDER_W / 2) * (1 + transform_x / transform_y))
        
        # Sprite height and width on screen
        sprite_h = abs(int(RENDER_H / transform_y))
        sprite_w = sprite_h
        
        # Draw bounds
        draw_start_y    = max(0, HALF_H - sprite_h // 2)
        draw_end_y      = min(RENDER_H, HALF_H + sprite_h // 2)
        draw_start_x    = max(0, sprite_screen_x - sprite_w // 2)
        draw_end_x      = min(RENDER_W, sprite_screen_x + sprite_w // 2)
        
        # Color based on state
        if not self.alive:
            color = DARK_RED
        elif self.state == "chase":
            # Flash when attacking
            color = RED if (self.anim // 8) % 2 == 0 else ORANGE
        else:
            color = DARK_GREEN
            
        # Draw column by column, checking z_buffer
        # WHY column by column? So we can skip columns where
        # a wall is closer than the enemy. This is z-buffering.
        for sx in range(draw_start_x, draw_end_x):
            if transform_y < z_buffer[sx]:
                pygame.draw.line(render_surf, color,
                                 (sx, draw_start_y),
                                 (sx, draw_end_y))
                
        # Health bar above sprite
        if self.alive and sprite_h > 10:
            bar_w   = sprite_w
            bar_x   = sprite_screen_x - bar_w // 2
            bar_y   = draw_start_y - 6
            if bar_y > 0:
                hp_frac = self.hp / self.max_hp
                pygame.draw.rect(render_surf, DARK_RED,
                                 (bar_x, bar_y, bar_w, 3))
                pygame.draw.rect(render_surf, GREEN,
                                 (bar_x, bar_y, int(bar_w * hp_frac), 3))
                
# ==========================================================================
# WEAPON
# WHY animate the weapon?
# Visual feedback is crucial in shooters, The gun bobs when
# you walk and kicks back when you fire, giving physical
# weight to your actions
# =============================================================================
class Weapon:
    def __init__(self):
        self.firing      = False
        self.fire_timer  = 0
        self.fire_frames = 12   # frames the firing animation lasts
        self.bob         = 0.0
        self.bob_dir     = 1
        
    def fire(self):
        if not self.firing and player_ammo > 0:
            self.firing     = True
            self.fire_timer = self.fire_frames
            return True
        return False
    
    def update(self, moving):
        if self.firing:
            self.fire_timer -= 1
            if self.fire_timer <= 0:
                self.firing = False
                
        # WHY a bob? Walking animation makes movement feel 
        # physical. A sin wave gives smooth up-down motion.
        if moving:
            self.bob += 0.18 * self.bob_dir
            if abs(self.bob) > 4:
                self.bob_dir *= -1
        else:
            self.bob *= 0.85    # decay back to center
            
    def draw(self):
        # WHY draw on render_surf not screen?
        # The weapon is part of the 3D view so it lives on
        # the low-res surface and gets scaled up with it.
        cx      = RENDER_W // 2
        by      = RENDER_H - 30 + int(self.bob)
        
        # Kick back when firing 
        if self.firing:
            kick = (self.fire_frames - self.fire_timer) * 2
            by  += kick
            
        # Gun body
        pygame.draw.rect(render_surf, (80, 70, 60),
                         (cx - 12, by, 24, 28))
        
        # Barrel
        pygame.draw.rect(render_surf, (60, 55, 50),
                         (cx - 4, by - 12, 8, 14))
        
        # Grip
        pygame.draw.rect(render_surf, (50, 40, 30),
                         (cx - 8, by + 20, 10, 14))
        
        # Muzzle flash
        if self.firing and self.fire_timer > self.fire_frames - 4:
            pygame.draw.circle(render_surf, YELLOW,
                               (cx, by - 14), 8)
            pygame.draw.circle(render_surf, WHITE,
                               (cx, by - 14), 4)
            
# ====================================================================
# MINIMAP
# ====================================================================
MINI_SCALE  = 7
MINI_X      = 4
MINI_Y      = 4

def render_minimap():
    for row in range(MAP_ROWS):
        for col in range(MAP_COLS):
            t = MAP[row][col]
            if t == 0:
                color = DARK_GRAY
            elif t == 9:
                color = YELLOW
            else:
                color = WALL_COLORS.get(t, GRAY)
            pygame.draw.rect(screen, color, (
                MINI_X + col * MINI_SCALE,
                MINI_Y + row * MINI_SCALE,
                MINI_SCALE - 1,
                MINI_SCALE - 1
            ))
            
    # Draw enemies on minimap
    for e in enemies:
        if e.alive:
            ex = int(MINI_X + e.x * MINI_SCALE)
            ey = int(MINI_Y + e.y * MINI_SCALE)
            pygame.draw.circle(screen, RED, (ex, ey), 3)
            
    px_s = int(MINI_X + player_x * MINI_SCALE)
    py_s = int(MINI_Y + player_y * MINI_SCALE)
    pygame.draw.circle(screen, GREEN, (px_s, py_s), 3)
    ax = px_s + int(math.cos(player_angle) * 9)
    ay = py_s + int(math.sin(player_angle) * 9)
    pygame.draw.line(screen, GREEN, (px_s, py_s), (ax, ay), 2)
    
# ======================================================================
# HUD
# WHY a HUD? Players need to track HP and ammo at a glance.
# Drawing it last means it's always on top of everything.
# ======================================================================
def render_hud():
    hud_y = HEIGHT - 48
    
    #Background bar
    pygame.draw.rect(screen, (10, 10, 10),
                     (0, hud_y, WIDTH, 48))
    pygame.draw.line(screen, DARK_RED,
                     (0, hud_y), (WIDTH, hud_y), 2)
    
    # HP bar
    hp_frac = max(0, player_hp / 100)
    hp_color = GREEN if hp_frac > 0.5 else (YELLOW if hp_frac > 0.25 else RED)
    pygame.draw.rect(screen, DARK_GRAY, (20, hud_y + 12, int(200 * hp_frac), 16))
    screen.blit(font.render("HP", True, WHITE), (20, hud_y +4))
    
    # AMMO
    ammo_text = font_med.render(str(player_ammo), True, YELLOW)
    screen.blit(ammo_text, (WIDTH - 80, hud_y + 10))
    screen.blit(font.render("AMMO", True, GRAY), (WIDTH - 80, hud_y + 4))
    
    # Enemy count
    alive_count = sum(1 for e in enemies if e.alive)
    screen.blit(font.render(
        str(alive_count) + " enemies", True, GRAY),
        (WIDTH // 2 - 40, hud_y + 16)
    )
    
# ============================================================================
# GAME SETUP
# ===========================================================================
enemies = [
    Enemy(5.5,  3.5,  hp=30),
    Enemy(10.5, 5.5,  hp=30),
    Enemy(14.5, 2.5,  hp=50),
    Enemy(3.5, 12.5,  hp=30),
    Enemy(8.5, 11.5,  hp=50),
    Enemy(15.5, 13.5, hp=30),
    Enemy(18.5, 4.5,  hp=50),
    Enemy(20.5, 10.5, hp=30),
    Enemy(11.5, 17.5, hp=80),   # boss near exit
]

weapon = Weapon()

state        = "playing"     # "playing" | "dead" | "win"
damage_flash = 0             # red screen flash when hit

# ============================================================================
# MAIN LOOP
# ============================================================================
while True:
    dt = clock.tick(FPS)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_r:
                # Restart - reinitialise everything
                exec(open(__file__).read())
            if event.key == pygame.K_SPACE and state == "playing":
                    if weapon.fire() and player_ammo > 0:
                        player_ammo -= 1
                        # Raycast to find what we hit
                        # WHY use existing cast_ray? The gun fires 
                        # along the exact center ray the player sees.
                        hit_dist, _, _ = cast_ray(
                            player_x, player_y, player_angle)
                        for e in enemies:
                            if not e.alive:
                                continue
                            edx     = e.x - player_x
                            edy     = e.y - player_y
                            dist    = math.sqrt(edx*edx + edy*edy)
                            if dist < hit_dist + 0.8:
                                # Check angle to enemy
                                enemy_angle = math.atan2(edy, edx)
                                angle_diff = abs(
                                    (enemy_angle - player_angle + math.pi)
                                    % (2*math.pi) - math.pi)
                                if angle_diff < 0.25:
                                    dmg = random.randint(15, 35)
                                    e.take_damage(dmg)
                                    break
                        
    if state == "playing":
        keys        = pygame.key.get_pressed()
        moving      = False
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_angle -= ROT_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_angle += ROT_SPEED
            
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_player(
                math.cos(player_angle) * MOVE_SPEED,
                math.sin(player_angle) * MOVE_SPEED)
            moving = True
            
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_player(
                -math.cos(player_angle) * MOVE_SPEED,
                -math.sin(player_angle) * MOVE_SPEED)
            moving = True
            
        if keys[pygame.K_q]:
            move_player(
                math.sin(player_angle) *  MOVE_SPEED,
                -math.cos(player_angle) * MOVE_SPEED)
            moving = True
            
        if keys[pygame.K_e]:
            move_player(
                -math.sin(player_angle) * MOVE_SPEED,
                math.cos(player_angle)  * MOVE_SPEED)
            moving = True
            
        weapon.update(moving)
        
        # Update enemies
        for e in enemies:
            result = e.update(player_x, player_y)
            if result == "attack":
                dmg           = random.randint(5, 15)
                player_hp    -= dmg
                damage_flash  = 10
                if player_hp <= 0:
                    player_hp = 0
                    state     = "dead"
                    
        # Check exit
        if is_exit(player_x, player_y):
            if not any(e.alive for e in enemies):
                state = "win"
                
        # Damage flash decay
        if damage_flash > 0:
            damage_flash -= 1
    
    # ---DRAW---------------------------------------------------
    render_surf.fill(BLACK)
    render_3d()
    
    # Sort enemies by distance (far first so close ones draw on top)
    # WHY sort? Painter's algorithm - draw back to front.
    sorted_enemies = sorted(enemies,
        key=lambda e: (e.x-player_x)**2 + (e.y-player_y)**2,
        reverse=True)
    
    for e in sorted_enemies:
        e.draw_on_screen(player_x, player_y, player_angle)
        
    weapon.draw()
    
    # Scale up to screen
    pygame.transform.scale(render_surf, (WIDTH, HEIGHT), screen)
    
    render_minimap()
    render_hud()
    
    # Damage flash overlay
    if damage_flash > 0:
        flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        alpha      = min(120, damage_flash *12)
        flash_surf.fill((180, 0, 0, alpha))
        screen.blit(flash_surf, (0, 0))
        
    fps_surf = font.render(str(int(clock.get_fps())) + " fps", True, WHITE)
    screen.blit(fps_surf, (WIDTH - 70, HEIGHT - 80))
    
    controls = font.render(
        "WADS=move  Q/E=strafe SPACE=fire ESC=quit",
        True, GRAY)
    screen.blit(controls, (8, HEIGHT - 68))
    
    # GAME Over / win screens
    if state == "dead":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        msg = font_large.render("YOU DIED", True, RED)
        sub = font_med.render("Press R to restart", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    if state == "win":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        msg = font_large.render("YOU WIN!", True, YELLOW)
        sub = font_med.render("Press R to restart", True, RED)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    pygame.display.flip()