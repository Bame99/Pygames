import pygame
import sys
import math
import random

# -- Init --------------------------
pygame.init()

WIDTH, HEIGHT = 800, 600
FPS = 60

BLACK   = (0, 0, 0)
WHITE   = (255, 255, 255)
CYAN    = (0, 220, 220)
RED     = (220, 50, 50)
GRAY    = (40, 40, 40)
DIM     = (25, 25, 25)
YELLOW  = (240, 220, 60)
GREEN   = (60, 200, 80)
PURPLE  = (180, 80, 220)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Breakout")
clock       = pygame.time.Clock()
font        = pygame.font.SysFont("monospace", 22)
font_large  = pygame.font.SysFont("monospace", 48, bold=True)
font_small  = pygame.font.SysFont("monospace", 16)

# -- Paddle-----------------------
PADDLE_W, PADDLE_H = 120, 14
PADDLE_SPEED = 7

paddle = pygame.Rect(WIDTH // 2 - PADDLE_W // 2, HEIGHT - 50, PADDLE_W, PADDLE_H)

# -- Ball ------------------------
BALL_SIZE = 12

ball = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2, BALL_SIZE, BALL_SIZE)
ball_dx = 0
ball_dy = 0
launch_angle = 0.0

# -- Bricks grid config------------------
BRICK_W         = 58
BRICK_H         = 22
BRICK_MARGIN    = 5
BRICK_TOP       = 70
GRID_COLS       = 12
GRID_ROWS       = 8

# --- Pixel art patterns ---
PATTERN_INVADER = [
    [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0],
    [0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0],
]

PATTERN_SMILEY = [
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0],
    [1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1],
    [1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1],
    [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1],
    [0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
]

PATTERN_HEART = [
    [0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0],
    [0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0],
    [1, 1 ,1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
]

PATTERN_SKULL = [
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1],
    [1, 1, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0]
]

LEVELS = [
    {"pattern": PATTERN_INVADER, "colors": [CYAN, CYAN, GREEN, GREEN, YELLOW, YELLOW, RED, RED],    "speed": 5, "name": "INVADER"},
    {"pattern": PATTERN_SMILEY, "colors": [YELLOW, YELLOW, WHITE, WHITE, WHITE, WHITE, YELLOW, YELLOW], "speed": 6, "name": "SMILEY"},
    {"pattern": PATTERN_HEART, "colors": [RED, RED, RED, RED, RED, RED, RED, RED],  "speed": 7, "name": "HEART"},
    {"pattern": PATTERN_SKULL, "colors": [WHITE, WHITE, PURPLE, PURPLE, PURPLE, PURPLE, GRAY, GRAY], "speed": 8, "name": "SKULL"},
]


def make_bricks(level_idx):
    level    = LEVELS[level_idx % len(LEVELS)]
    pattern  = level["pattern"]
    colors   = level["colors"]
    bricks   = []
    total_w  = GRID_COLS * (BRICK_W + BRICK_MARGIN) - BRICK_MARGIN
    start_x  = (WIDTH - total_w) // 2
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            if pattern[row][col] == 1:
                x = start_x + col * (BRICK_W + BRICK_MARGIN)
                y = BRICK_TOP + row * (BRICK_H + BRICK_MARGIN)
                rect    = pygame.Rect(x, y, BRICK_W, BRICK_H)
                color   = colors[row]
                points  = GRID_ROWS - row
                bricks.append({"rect": rect, "color": color, "points": points})
    return bricks

# -- Game state variables --
powerup_list    = [] # each item: {"rect": ..., "active": True}
paddle_wide     = False
paddle_timer    = 0  # counts down in frames
popup_timer     = 0

# -- Game State -----------
level_idx   = 0
score       = 0
lives       = 3
state       = "waiting"
bricks      = make_bricks(level_idx)
popup_timer = 0

def place_ball_on_paddle():
    ball.centerx    = paddle.centerx
    ball.bottom     = paddle.top - 2

def reset_ball():
    global ball_dx, ball_dy, launch_angle, state
    launch_angle = 0.0
    place_ball_on_paddle()
    ball_dx = 0
    ball_dy = 0
    state   = "waiting"
    
def launch_ball(speed):
    global ball_dx, ball_dy
    rad     = math.radians(launch_angle)
    ball_dx = speed * math.sin(rad)
    ball_dy = -speed * math.cos(rad)
    
def next_level(): 
    global level_idx, bricks
    level_idx += 1
    bricks = make_bricks(level_idx)
    reset_ball()
    
def restart():
    global level_idx, score, lives, bricks
    level_idx   = 0
    score       = 0
    lives       = 3
    bricks      = make_bricks(level_idx)
    reset_ball()
    
reset_ball()
    
# -- Main loop ------
while True:
    clock.tick(FPS)
    speed = LEVELS[level_idx % len(LEVELS)]["speed"]
    
    # -- Events -----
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
            if event.key == pygame.K_SPACE and state == "waiting":
                launch_ball(speed)
                state = "playing"
            if event.key == pygame.K_SPACE and state == "levelup":
                next_level()
                
    keys = pygame.key.get_pressed()
    
    if state == "waiting":
        if keys[pygame.K_LEFT]:
            paddle.x        -= PADDLE_SPEED
            launch_angle     = max(launch_angle - 1.5, -45)
        if keys[pygame.K_RIGHT]:
            paddle.x        += PADDLE_SPEED
            launch_angle     = min(launch_angle + 1.5, 45)
        paddle.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))
        place_ball_on_paddle()
        
    if state == "playing":
        if keys[pygame.K_LEFT] and paddle.left > 0:
            paddle.x -= PADDLE_SPEED
        if keys[pygame.K_RIGHT] and paddle.right < WIDTH:
            paddle.x += PADDLE_SPEED
        
        # Paddle movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and paddle.left > 0:
            paddle.x -= PADDLE_SPEED
        if keys[pygame.K_RIGHT] and paddle.right < WIDTH:
            paddle.x += PADDLE_SPEED
            
        #Ball movement
        ball.x += ball_dx
        ball.y += ball_dy
        
        # Wall collisions
        if ball.left <= 0:
            ball.left = 0
            ball_dx = abs(ball_dx)
        if ball.right >= WIDTH:
            ball.right = WIDTH
            ball_dx = -abs(ball_dx)
        if ball.top <= 0:
            ball.top = 0
            ball_dy = abs(ball_dy)
            
        #Ball falls off bottom
        if ball.top > HEIGHT:
            lives -= 1
            if lives <= 0:
                state = "lost"
            else:
                reset_ball()
        
        # Paddle collision
        if ball.colliderect(paddle) and ball_dy > 0:
            # Angle the bounce based on where it hits the paddle
            hit_pos     = (ball.centerx - paddle.left) / PADDLE_W # 0.0 to 1.0
            ball_dx     = (hit_pos - 0.5) * speed * 2
            ball_dy     = -abs(ball_dy)
            # Make sure ball isn't stuck inside paddle
            ball.bottom = paddle.top
            
        # Brick collisions
        for brick in bricks[:]:
            if ball.colliderect(brick["rect"]):
                bricks.remove(brick)
                score += brick["points"]
                # Simple bounce: reverse vertical direction
                ball_dy = -ball_dy
                # 20% chance to drop a power-up
                if random.random() < 0.2:
                    pu_rect = pygame.Rect(brick["rect"].centerx - 10, brick["rect"].y, 20, 10)
                    powerup_list.append({"rect": pu_rect})
                break # only hit on brick per frame
            
        # Power-up and check paddle collision
        for pu in powerup_list[:]:
            pu["rect"].y += 3
            if pu["rect"].top > HEIGHT:
                powerup_list.remove(pu)
            elif pu["rect"].colliderect(paddle):
                powerup_list.remove(pu)
                paddle.width = 180 # widen paddle
                paddle_wide  = True
                paddle_timer = 300 # 5 seconds at 60 FPS
                popup_timer = 120

        # Count down the timer and reset paddle width
        if paddle_wide:
            paddle_timer -= 1
            if paddle_timer <= 0:
                paddle.width = PADDLE_W
                paddle_wide  = False
                
            if popup_timer > 0:
                popup_timer -= 1
        # Win condition
        if len(bricks) == 0:
            if level_idx + 1 >= len(LEVELS):
                state = "won"
            else:
                state = "levelup"
            
    # -- Draw -----
    screen.fill(DIM)
    
    # Draw bricks
    for brick in bricks:
        pygame.draw.rect(screen, brick["color"], brick["rect"], border_radius=3)
        pygame.draw.rect(screen, BLACK, brick["rect"], 2, border_radius=3) # outline
    
    if state == "waiting":
        rad     = math.radians(launch_angle)
        end_x   = ball.centerx + math.sin(rad) * 50
        end_y   = ball.centery - math.cos(rad) * 50
        pygame.draw.line(screen, YELLOW, ball.center, (int(end_x), int(end_y)), 2)
        hint    = font_small.render("LEFT/RIGHT to aim   SPACE to launch", True, GRAY)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 20)))
    
    # Draw Paddle
    pygame.draw.rect(screen, CYAN, paddle, border_radius=6)
    
    # Draw Ball
    pygame.draw.ellipse(screen, WHITE,ball)
    
    if popup_timer > 0:
        msg = font.render("POWER UP!", True, GREEN)
        screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    #Draw PowerUp
    for pu in powerup_list:
        pygame.draw.rect(screen, GREEN, pu["rect"], border_radius=3)
    if popup_timer > 0:
        msg = font_large.render("POWER UP!", True, GREEN)
        screen.blit(msg, msg.get_rect(center=(WIDTH //2, HEIGHT //2)))
    # HUD
    level_name = LEVELS[level_idx % len(LEVELS)] ["name"]
    screen.blit(font.render("SCORE: " + str(score), True,WHITE), (10, 10))
    screen.blit(font.render("LIVES: " + str(lives), True, WHITE), (WIDTH - 130, 10))
    screen.blit(font_small.render("LEVEL " + str(level_idx + 1) + " - " + level_name, True, GRAY), (WIDTH // 2 - 70, 14))
    
    # Game Over Screen
    if state == "levelup":
        msg     = font_large.render("LEVEL CLEAR!", True, YELLOW)
        sub     = font.render("Press SPACE for next level", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))
    
    if state == "lost":
        msg     = font_large.render("GAME OVER", True, RED)
        sub     = font.render("Press R to restart", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    if state == "won":
        msg  = font_large.render("YOU WIN!", True, CYAN)
        sub  = font.render("Score: " + str(score) + " Press R to restart", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 -30)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    pygame.display.flip()
    