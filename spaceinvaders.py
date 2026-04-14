import pygame
import sys
import random

#============
# SPACE INVADERS
#============
#WHY this file structure?
#We organize code top to bottom in order things depend
#on each other: constants first, then objects that use those
#constants, then functions that use those objects, then the
#main loop that calls everything. If you define something
# before it's needed, Python won't crash on import.
#============

pygame.init()

#-- Constants --
# WHY constants? Magic numbers like 800 scattered through code
# are hard to change and easy to misread. Named constants make
# intent clear and let you change one value everywhere at once.
WIDTH = 800
HEIGHT = 600
FPS = 60

# WHY tuples for colors?
# Pygame expects RGB as a 3-item tuple. Naming them means you
# never have to remember what (220, 50, 50) means mid-code.
BLACK       = (0, 0,    0   )
WHITE       = (255, 255, 255)
GREEN       = (50, 220, 80  )
RED         = (220, 50, 50  )
YELLOW      = (240, 220, 60 )
CYAN        = (0, 220, 220  )
GRAY        = (40, 40, 40   )
DIM         = (10, 10, 18   )

# -- Display Setup ---
# WHY set_mode? This creates the main Surface - the canvas
# everything else gets blit onto. WIDTH x HEIGHT sets pixels.
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")

# WHY CLOCK? Without it the game runs as fast as the CPU allows
# which  is different on every machine. clock.tick(FPS) puts a
# speed limit on the loop so physics and timing stay consistent
clock = pygame.time.Clock()

# WHY two font sizes?
# UI needs different levels of emphasis. font_large for big
# moments (game over), font for HUD, font_small for hints.
font       = pygame.font.SysFont("monospace", 22)
font_large = pygame.font.SysFont("monospace", 48, bold=True)
font_small = pygame.font.SysFont("monospace", 14)

# -- Player ---
# WHY Rect for everything?
# pygame.Rect stores x, y, width, height and gives you free
# helpers like .centerx, .colliderect(), .clamp_ip() etc.
# It's the standard building block for any 2D game object.
PLAYER_W, PLAYER_H = 50, 14
PLAYER_SPEED       = 5
player = pygame.Rect(
    WIDTH // 2 - PLAYER_W // 2, #start centered
    HEIGHT - 60,                #near bottom
    PLAYER_W,
    PLAYER_H    
)

# -- Bullets ---
# WHY lists of dicts?
# We need multiple bullets alive at once. A list lets us add
# and remove them dynamically. Each dict holds that bullet's
# Rect and any other data it needs (speed, owner, etc).
# This is the same pattern as bricks in Breakout.
player_bullets = []             #bullets the player fires upward
enemy_bullets = []              #bullets the enemies fires downward
BULLET_W, BULLET_H      = 4, 12
PLAYER_BULLET_SPEED     = 8     # negative y = moving up
ENEMY_BULLET_SPEED    = 4     # positive y = moving down
shoot_cooldown          = 0     # frames until player can shoot again
SHOOT_COOLDOWN_MAX      = 20    # player can fire every 20 frames

# -- Enemies ---
# WHY nested loops to build the grid?
# Enemies form a 2D grid. Two loops (rows x cols) let us place
# each one with maths rather than hardcoding every position.
ENEMY_COLS      = 11
ENEMY_ROWS      = 5
ENEMY_W         = 36
ENEMY_H         = 24
ENEMY_MARGIN    = 12
ENEMY_TOP       = 60

# WHY store enemies as dicts with "alive"?
# Removing items from a list while iterating it causes bugs.
# Keeping a flag and filtering later is safer and faster.
def make_enemies():
    enemies     = []
    # WHY center the grid? Total width of all enemies + gaps,
    # then offset so it sits in the middle of the screen.
    total_w     = ENEMY_COLS * (ENEMY_W + ENEMY_MARGIN) - ENEMY_MARGIN
    start_x     = (WIDTH - total_w) // 2
    for row in range(ENEMY_ROWS):
        for col in range(ENEMY_COLS):
            x = start_x + col * (ENEMY_W + ENEMY_MARGIN)
            y = ENEMY_TOP + row * (ENEMY_H + ENEMY_MARGIN)
            # WHY different types per row?
            # Classic Space Invaders gives top row more points
            # "type" drives both color and point value
            if row == 0:
                etype = "top"       # 30 points
            elif row < 3:
                etype = "middle"    # 20 points
            else:
                etype = "bottom"    # 10 points
            enemies.append({
                "rect": pygame.Rect(x, y, ENEMY_W, ENEMY_H),
                "alive": True,
                "type": etype,
                "anim": col % 2, # alternating animation frame
            })
    return enemies

enemies = make_enemies()

# WHY a separate move timer?
# Enemies don't move every frame - they move on a schedule.
# A counter that resets gives us that stepped movement feel
# that's central to Space Invaders' identity
enemy_move_timer    = 0
enemy_move_delay    = 40    # frames between enemy steps (gets faster)
enemy_dx            = 6     # pixels per step, horizontal
enemy_dy            = 20    # pixels to drop when hitting wall
enemy_dir           = 1     # 1 = right, -1 = left
enemy_anim_frame    = 0     # toggles 0/1 for the walk animation

# -- Barriers ---
# WHY barriers as a list of small Rects?
# Each barrier is made of little blocks. When a bullet hits
# one block, only that block is destroyed - giving the eroding
# damage effect from the original game.
BARRIER_BLOCK_SIZE = 8

def make_barriers():
    barriers = []
    # 4 barriers, evenly spaced
    positions = [120, 280, 440, 600]
    # WHY a grid pattern? We define which cells form the arch
    # shape using a 2D list, same trick as brick patterns.
    shape = [
        [1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1],
        [1, 1, 0, 0, 1, 1],
        [1, 0, 0, 0, 0, 1],
    ]
    for bx in positions:
        for row_i, row in enumerate(shape):
            for col_i, cell in enumerate(row):
                if cell:
                    x = bx + col_i * BARRIER_BLOCK_SIZE
                    y = HEIGHT -120 + row_i *BARRIER_BLOCK_SIZE
                    barriers.append(pygame.Rect(x, y, BARRIER_BLOCK_SIZE, BARRIER_BLOCK_SIZE))
    return barriers

barriers = make_barriers()

# -- Mystery ship ---
mystery = None          # None means not on screen
mystery_timer = 0        # counts up, spawns ship at threshold
MYSTERY_INTERVAL = 600    # every 10 seconds at 60fps
MYSTERY_SPEED = 3

#-- Game State ---
# WHY a state string?
# The game behaves differently depending on what's happening.
# A single variable like "playing" or "gameover" lets every
# part of the loop check on thing and act accordingly.
score       = 0
lives       = 3
state       = "playing"  # "playing" | "won" | "lost"
wave        = 1

# -- Helper functions ---

def fire_player_bullet():
    # WHY a cooldown? Without it, holding space fires hundreds
    # of bullets per second and the game becomes unplayable.
    global shoot_cooldown
    if shoot_cooldown > 0:
        return
    bx = player.centerx - BULLET_W // 2
    by = player.top - BULLET_H
    player_bullets.append({"rect": pygame.Rect(bx, by, BULLET_W, BULLET_H)})
    shoot_cooldown = SHOOT_COOLDOWN_MAX
    
def enemy_fire():
    # WHY pick a random bottom enemy per column?
    # In the original game, only the lowest enemy in each
    # column can shoot - otherwise bullets get blocked by
    # enemies above them. We replicate that here
    alive = [e for e in enemies if e["alive"]]
    if not alive:
        return
    # Find the lowest alive enemy in a random column
    cols = {}
    for e in alive:
        col_key = e["rect"].x
        # Keep only the lowest {highest y value) per column
        if col_key not in cols or e["rect"].y > cols[col_key]["rect"].y:
            cols[col_key] = e
    shooter = random.choice(list(cols.values()))
    bx = shooter["rect"].centerx - BULLET_W // 2
    by = shooter["rect"].bottom
    enemy_bullets.append({"rect": pygame.Rect(bx, by, BULLET_W, BULLET_H)})

def restart():
    global enemies, barriers, player_bullets, enemy_bullets
    global score, lives, state, wave, mystery, mystery_timer
    global enemy_move_timer, enemy_move_delay, enemy_dir, shoot_cooldown
    enemies             = make_enemies()
    barriers            = make_barriers()
    player_bullets      = []
    enemy_bullets       = []
    score               = 0
    lives               = 3
    state               = "playing"
    wave                = 1
    mystery             = None
    mystery_timer       = 0
    enemy_move_timer    = 0
    enemy_move_delay    = 40
    enemy_dir           = 1
    shoot_cooldown      = 0
    player.centerx      = WIDTH // 2

def next_wave():
    # WHY increase difficulty per wave?
    # Resettting enenmies but keeping score and making them
    # faster rewards the player for progress while ramping
    # up the challenge. This is the core game loop of most
    # classic arcade games.
    global enemies, barriers, player_bullets, enemy_bullets
    global wave, mystery, mystery_timer, enemy_move_timer
    global enemy_move_delay, enemy_dir, shoot_cooldown
    wave               += 1
    enemies             = make_enemies()
    barriers            = make_barriers()
    player_bullets      = []
    enemy_bullets       = []
    mystery             = None
    mystery_timer       = 0
    enemy_move_timer    = 0
    # WHY max()? We don't want delay going below 8 or enemies
    # teleport across the screen. max() sets a floor.
    enemy_move_delay    = max(8, 40 - (wave - 1) * 5)
    enemy_dir           = 1
    shoot_cooldown      = 0
    
# =======================================================================
# WHY a while True loop?
# Games run continuously until the player quits. Each pass
# through the loop is one frame. The structure is always:
# 1. Handle events (inputs)
# 2. Update state (physics, AI, timers)
# 3. Draw everything
# Keeping these three phrases separate make bugs easier to find.
# ========================================================================
while True:
    clock.tick(FPS)
    
    # -- 1. EVENTS ----
    # WHY process events separately from key state?
    # Events fire ONCE (key pressed, mouse click)
    # pygame.key.get_pressed() is for HELD keys (movement)
    # Using the wrong one causes missed inputs or repeated fires.
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_r:
                restart()
            # WHY SPACE in events not get_pressed?
            # Firing should happen once per press, not every frame.
            if event.key == pygame.K_SPACE and state == "playing":
                fire_player_bullet()
                
    # -- 2. UPDATE ---
    if state == "playing":
        
        # Held keys for smooth movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player.left > 0:
            player.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] and player.right < WIDTH:
            player.x += PLAYER_SPEED
            
        # Shoot cooldown countdown
        if shoot_cooldown > 0:
            shoot_cooldown -= 1
            
        # -- Player bullets -----------
        for b in player_bullets[:]:
            b["rect"].y -= PLAYER_BULLET_SPEED
            # Remove if off screen
            if b["rect"].bottom < 0:
                player_bullets.remove(b)
                continue
            # Hit a barrier block?
            for block in barriers[:]:
                if b["rect"].colliderect(block):
                    player_bullets.remove(b)
                    barriers.remove(block)
                    break
            # WHY check b still in list before enemy check?
            # The bullet might have been removed by the barrier
            # check above. Checking a removed item crashes.
            if b not in player_bullets:
                continue
            # Hit an enemy?
            for e in enemies:
                if e["alive"] and b["rect"].colliderect(e["rect"]):
                    e["alive"] = False
                    player_bullets.remove(b)
                    # Points by type
                    if e["type"] == "top":
                        score += 30
                    elif e["type"] == "middle":
                        score += 20
                    else:
                        score += 10
                        break
            # Hit mystery ship
            if b in player_bullets and mystery:
                if b["rect"].colliderect(mystery["rect"]):
                    score += mystery["points"]
                    player_bullets.remove(b)
                    mystery = None
        
        # -- Enemy Bullets ---------
        for b in enemy_bullets[:]:
            b["rect"].y += ENEMY_BULLET_SPEED
            if b["rect"].top > HEIGHT:
                enemy_bullets.remove(b)
                continue
            # Hit a barrier?
            for block in barriers[:]:
                if b["rect"].colliderect(block):
                    enemy_bullets.remove(b)
                    barriers.remove(block)
                    break
                if b not in enemy_bullets:
                    continue
            # Hit a player?
            if b["rect"].colliderect(player):
                enemy_bullets.remove(b)
                lives -= 1
                if lives <= 0:
                    state = "lost"

        # -- Enemy movement ---------
        enemy_move_timer += 1
        if enemy_move_timer >= enemy_move_delay:
            enemy_move_timer = 0
            enemy_anim_frame = 1 - enemy_anim_frame   # toggle 0/1
            
            alive = [e for e in enemies if e["alive"]]
            if alive:
                # Check if any enemy would hit the wall
                rightmost   = max(e["rect"].right for e in alive)
                leftmost    = max(e["rect"].left for e in alive)
                drop        = False
                
                if enemy_dir == 1 and rightmost >= WIDTH - 10:
                    drop = True
                if enemy_dir == -1 and leftmost <= 10:
                    drop = True
                    
                if drop:
                    # Move down and reverse
                    for e in enemies:
                        e["rect"].y += enemy_dy
                    enemy_dir *= -1
                else:
                    for e in enemies:
                        e["rect"].x += enemy_dx * enemy_dir
                        
                # Speed up as enemies are killed
                # WHY? Classic feel - fewer enemies = more frantic
                alive_count         = len(alive)
                total               = ENEMY_COLS * ENEMY_ROWS
                progress            = 1 - (alive_count / total)
                enemy_move_delay    = max(4, int((40 - (wave-1)*5) * (1 - progress * 0.7)))
                
                # Random enemy fire
                if random.random() < 0.3:
                    enemy_fire()
                    
        # -- Enemy reaches player level --------
        alive = [e for e in enemies if e["alive"]]
        if alive:
            if max(e["rect"].bottom for e in alive) >= player.top:
                state = "lost"
                
        # -- Mystery ship -----------
        mystery_timer += 1
        if mystery_timer >= MYSTERY_INTERVAL and mystery is None:
            mystery_timer = 0
            # Spawn from left or right randomly
            direction = random.choice([-1,1])
            if direction == 1:
                mx = -50
            else:
                mx = WIDTH + 10
            mystery = {
                "rect":         pygame.Rect(mx, 30, 50, 20),
                "dir":          direction,
                "points":       random.choice([50, 100, 150, 300]),
            }
            
        if mystery:
            mystery["rect"].x += MYSTERY_SPEED * mystery["dir"]
            if mystery["rect"].right < 0 or mystery["rect"].left > WIDTH:
                mystery = None
                
        # -- Win condition ----
        if not any(e["alive"] for e in enemies):
            next_wave()
            
    # -- 3. DRAW -------------
    # WHY fill first? Every frame we redraw everything from
    # scratch. If we don't clear the screen, old frames pile
    # up and you get a smear. fill() wipes the canvas clean.
    screen.fill(DIM)
    
    # Draw barriers
    for block in barriers:
        pygame.draw.rect(screen, GREEN, block)
        
    # Draw enemies
    # WHY draw differently per type and anim frame?
    # Visual variety makes enemies readable at a glance.
    # The animation toggle gives that classic walking feel.
    for e in enemies:
        if not e["alive"]:
            continue
        r = e["rect"]
        if e["type"] == "top":
            color = CYAN
            # Simple UFO shape
            if e["anim"] == enemy_anim_frame:
                pygame.draw.ellipse(screen, color, r)
                pygame.draw.rect(screen, color, pygame.Rect(r.x+8, r.y-6, r.w-16, 8))
            else:
                pygame.draw.ellipse(screen, color, r)
                pygame.draw.rect(screen, color, pygame.Rect(r.x+4, r.y-8, r.w-8, 10))
        elif e["type"] == "middle":
            color = WHITE
            # Crab Shape
            if e["anim"] == enemy_anim_frame:
                pygame.draw.rect(screen, color, pygame.Rect(r.x+4,  r.y,    r.w-8,  r.h))
                pygame.draw.rect(screen, color, pygame.Rect(r.x,    r.y+6,  r.w-8,  8))
                pygame.draw.rect(screen, color, pygame.Rect(r.right-8, r.y+6, 8,    8))
            else:
                pygame.draw.rect(screen, color, pygame.Rect(r.x+4,  r.y,    r.w-12, r.h))
                pygame.draw.rect(screen, color, pygame.Rect(r.x+2,  r.y+4,  8,      8))
                pygame.draw.rect(screen, color, pygame.Rect(r.right-10, r.y+4,  8,  8))
        else:
            color = GREEN
            # Squid shape
            if e["anim"] == enemy_anim_frame:
                pygame.draw.rect(screen, color, pygame.Rect(r.x+6,  r.y,    r.w-12, r.h))
                pygame.draw.rect(screen, color, pygame.Rect(r.x,    r.y+8,  r.w,    8))
                pygame.draw.rect(screen, color, pygame.Rect(r.x+2,  r.y+16, 6,      6))
                pygame.draw.rect(screen, color, pygame.Rect(r.right-8,  r.y+16, 6,  6))
            else:
                pygame.draw.rect(screen, color, pygame.Rect(r.x+6,  r.y,    r.w-12, r.h))
                pygame.draw.rect(screen, color, pygame.Rect(r.x+2,  r.y+8,  r.w-4,    8))
                pygame.draw.rect(screen, color, pygame.Rect(r.x,    r.y+16, 6,        6))
                pygame.draw.rect(screen, color, pygame.Rect(r.right-6,  r.y+16, 6,    6))
                
    # Mystery ship
    if mystery:
        pygame.draw.ellipse(screen, RED, mystery["rect"])
        pygame.draw.rect(screen, RED, pygame.Rect(
            mystery["rect"].x + 10, mystery["rect"].y - 8,
            mystery["rect"].w - 20, 10
        ))
        
    # Player - simple cannon shape
    pygame.draw.rect(screen, GREEN, player, border_radius=4)
    pygame.draw.rect(screen, GREEN, pygame.Rect(
        player.centerx - 4, player.top - 10, 8, 12
    ))
    
    # Bullets
    # WHY different colors? Helps the player instantly tell
    # friendly fire from enemy fire without reading anything.
    for b in player_bullets:
        pygame.draw.rect(screen, YELLOW, b["rect"])
    for b in enemy_bullets:
        pygame.draw.rect(screen, RED, b["rect"])
    
    # HUD
    # WHY render then blit in two steps? See the explanation
    # at the top - font.render maes a Surface, blit stamps it
    screen.blit(font.render("SCORE: " + str(score), True, WHITE),   (10, 10))
    screen.blit(font.render("LIVES: " + str(lives), True, WHITE), (WIDTH - 130, 10))
    screen.blit(font.render("WAVE " + str(wave), True, GRAY), (WIDTH//2 - 25, 14))
    
    # Draw lives as small ships
    for i in range(lives):
        lx = 10 + i * 36
        ly = HEIGHT - 24
        pygame.draw.rect(screen, GREEN, pygame.Rect(lx+4,   ly+6,   28, 10), border_radius=2)
        pygame.draw.rect(screen, GREEN, pygame.Rect(lx+14,  ly,     8,   8))
        
    # Overlays
    if state == "lost":
        msg = font_large.render("GAME OVER", True, RED)
        sub = font.render("Press R to restart", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 -30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    # WHY flip() at the end?
    # Pygame uses double buffering. You draw to a hidden back
    # buffer all frame, then flip() swaps it to the screen all
    # at once. This prevents flickering form partial redraws
    pygame.display.flip()