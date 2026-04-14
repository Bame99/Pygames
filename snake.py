import pygame
import random
import sys

#----Constants----
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE
FPS = 7 

#----Colors----
BLACK       = (0, 0, 0)
WHITE       = (255, 255, 255)
GREEN       = (0, 200, 0)
DARK_GREEN  = (0, 140, 0)
RED         = (200, 0, 0)
GRAY        = (40, 40, 40)

# Directions
UP     = (0, -1)
DOWN   = (0, 1)
LEFT   = (-1, 0)
RIGHT  = (1, 0)

#----Snake Class----
class Snake:
    def __init__(self):
        self.reset()
        
    def reset(self):
        # Start in the middle of the screen, 3 segments long
        start = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.body = [start, (start[0] - 1, start[1]), (start[0] - 2, start[1])]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grew = False
        
    def set_direction(self, new_dir):
        # Prevent reversing directly into yourself
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir
    
    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = ((head_x + dir_x) % GRID_WIDTH, (head_y + dir_y) % GRID_HEIGHT)
        self.body.insert(0, new_head)
        if not self.grew:
            self.body.pop()
        self.grew = False
        
    def grow(self):
        self.grew = True
        
    def check_collision(self):
        head = self.body[0]
    # Wall collision removed — only self collision now
        if head in self.body[1:]:
            return True
        return False
    def draw(self, surface):
        for i, segment in enumerate(self.body):
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            color = GREEN if i == 0 else DARK_GREEN # Head is Brighter
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1) # Grid border
            
            
# ---Food Class ---
class Food:
    def __init__(self, snake_body):
        self.position = self.random_position(snake_body)
        
    def random_position(self, snake_body):
        while True:
            pos = (random.randint(0, GRID_WIDTH -1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_body:
                return pos
            
    def respawn(self, snake_body):
        self.position = self.random_position(snake_body)
        
    def draw(self, surface):
        rect = pygame.Rect(self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, RED, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)
        
# --- Draw Grid ---
def draw_grid(surface):
    for x in range(0, WINDOW_WIDTH, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, WINDOW_HEIGHT))
    for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (WINDOW_WIDTH, y))
        
        
# --- Draw HUD ---
def draw_hud(surface, font, score, high_score):
    score_text = font.render(f"Score: {score}", True, WHITE)
    high_text = font.render(f"Best: {high_score}", True, WHITE)
    surface.blit(score_text, (10, 10))
    surface.blit(high_text, (WINDOW_WIDTH - high_text.get_width() - 10, 10))
    
    
# --- Game Over Screen ---
def game_over_screen(surface, font, big_font, score, high_score):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))
    
    title   = big_font.render("GAME OVER", True, RED)
    score_t = font.render(f"Score: {score}   | Best: {high_score}", True, WHITE)
    restart = font.render(" Press R to Restart or Q to Quit", True, GRAY)
    
    surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2,   200))
    surface.blit(score_t, (WINDOW_WIDTH // 2 - score_t.get_width() // 2, 290))
    surface.blit(restart, (WINDOW_WIDTH // 2 - restart.get_width() // 2, 350))
    pygame.display.flip()
    
    # Wait for R or Q
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                
# --- Main Game Loop ---
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Snake: Always Hungry")
    clock = pygame.time.Clock()
    
    font     = pygame.font.SysFont("monospace", 22, bold=True)
    big_font = pygame.font.SysFont("monospace", 52, bold=True)
    
    high_score = 0
    
    while True: # Outer Loop allows restarting
        snake = Snake()
        food = Food(snake.body)
        score = 0
        running = True
        paused = False
        
        while running:
            clock.tick(FPS)
            
            # --- Events ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP     or event.key == pygame.K_w:
                        snake.set_direction(UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        snake.set_direction(DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        snake.set_direction(LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        snake.set_direction(RIGHT)
                    elif event.key == pygame.K_p:
                        paused = not paused
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    
            # --- Update ---
            if paused:
                continue 
            snake.move()
            
            if snake.check_collision():
                high_score = max(high_score, score)
                running = False
                break
            
            if snake.body[0] == food.position:
                snake.grow()
                score += 10
                food.respawn(snake.body)
                
            # --- Draw ---
            screen.fill(BLACK)
            draw_grid(screen)
            food.draw(screen)
            snake.draw(screen)
            draw_hud(screen, font, score, high_score)
            if paused:
                pause_text = font.render("PAUSED, - Press P to Resume", True, WHITE)
                screen.blit(pause_text, (WINDOW_WIDTH // 2 - pause_text.get_width() // 2, WINDOW_HEIGHT // 2))
            pygame.display.flip()
            
        game_over_screen(screen, font, big_font, score, high_score)
        
        
if __name__ == "__main__":
    main()
                