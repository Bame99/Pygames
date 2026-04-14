import pygame
import random
import sys

# --- Constants ---
WINDOW_WIDTH    = 500
WINDOW_HEIGHT   = 600
BOARD_COLS      = 10
BOARD_ROWS      = 20
CELL_SIZE       = 28
BOARD_X         = 30 # left offset of board
BOARD_Y         = 30 # top offset of board
FPS             = 60

# Sidebar
SIDEBAR_X = BOARD_X + BOARD_COLS * CELL_SIZE + 20
SIDEBAR_W = WINDOW_WIDTH - SIDEBAR_X - 10

# --- Neon Black Colors ---
BLACK           = (0, 0, 0)
DARK_GRAY       = (20, 20, 40)
GRID_COLOR      = (30, 30, 60)
WHITE           = (220, 220, 255)
DIM_WHITE       = (100, 100, 140)

NEON_CYAN       = (0, 240, 255)
NEON_YELLOW     = (255, 230 ,0)
NEON_PURPLE     = (180, 0 ,255)
NEON_GREEN      = (0, 255, 100)
NEON_RED        = (255, 50, 50)
NEON_ORANGE     = (255, 140, 0)
NEON_BLUE       = (30, 100, 255)

# Tetromino shapes and colors
TETROMINOES = {
    'I': {
        'shape': [[1, 1, 1, 1]],
        'color': NEON_CYAN
    },
    'O': {
        'shape': [[1, 1],
                  [1, 1]],
        'color': NEON_YELLOW
    },
    'T': {
        'shape': [[0, 1, 0],
                  [1, 1, 1]],
        'color': NEON_PURPLE
    },
    'S': {
        'shape': [[0, 1, 1],
                  [1, 1, 0]],
        'color': NEON_GREEN
    },
    'Z': {
        'shape': [[1, 1, 0],
                  [0, 1, 1]],
        'color': NEON_RED
    },
    'J': {
    'shape': [[1, 0, 0],
              [1, 1, 1]],
    'color': NEON_BLUE
    },
    'L': {
        'shape': [[0, 0, 1],
                  [1, 1, 1]],
        'color': NEON_ORANGE
    },
}

PIECE_KEYS = list(TETROMINOES.keys())

# --- Particle System---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-6, -1)
        self.life = 1.0
        self.decay = random.uniform(0.03, 0.07)
        self.size = random.randint(3, 7)
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2 # gravity
        self.life -= self.decay
        
    def draw(self, surface):
        if self.life <= 0:
            return
        alpha_color = tuple(int(c * self.life) for c in self.color)
        pygame.draw.rect(surface, alpha_color, (int(self.x), int(self.y), self.size, self.size))

def spawn_line_particles(particles, rows, board_colors):
    for r in rows:
        for c in range(BOARD_COLS):
            x = BOARD_X + c * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_Y + r * CELL_SIZE + CELL_SIZE // 2
            color = board_colors[r][c] or WHITE
            for _ in range(8):
                particles.append(Particle(x, y, color))

# --- Rotation ---
def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]


# --- Tetromino Class ---
class Tetromino:
    def __init__(self, key=None):
        self.key    = key or random.choice(PIECE_KEYS)
        self.shape  = [row[:] for row in TETROMINOES[self.key]['shape']]
        self.color  = TETROMINOES[self.key]['color']
        self.col    = BOARD_COLS // 2 - len(self.shape[0]) // 2
        self.row    = 0
        
    def rotate(self):
        self.shape = rotate(self.shape)
        
    def unrotate(self):
        for _ in range(3):
            self.shape = rotate(self.shape)


# --- Board ---
class Board:
    def __init__(self):
        self.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
        
    def is_valid(self, piece, row_offset=0, col_offset=0):
        for r, row in enumerate(piece.shape):
            for c, cell in enumerate(row):
                if cell:
                    nr = piece.row + r + row_offset
                    nc = piece.col + c + col_offset
                    if nc < 0 or nc >= BOARD_COLS:
                        return False
                    if nr >= BOARD_ROWS:
                        return False
                    if nr >= 0 and self.grid[nr][nc] is not None:  
                        return False
        return True
    
    def lock(self, piece):
        for r, row in enumerate(piece.shape):
            for c, cell in enumerate(row):
                if cell:
                    nr = piece.row + r
                    nc = piece.col + c
                    if 0 <= nr < BOARD_ROWS:
                        self.grid[nr][nc] = piece.color
    
    def clear_lines(self):
        cleared_rows = [i for i, row in enumerate(self.grid) if all(cell is not None for cell in row)]
        new_grid = [row for row in self.grid if any(cell is None for cell in row)]
        lines_cleared = BOARD_ROWS - len(new_grid)
        for _ in range(lines_cleared):
            new_grid.insert(0, [None] * BOARD_COLS)                  
        self.grid = new_grid
        return lines_cleared, cleared_rows
    
    def is_game_over(self):
        return any(cell is not None for cell in self.grid[0])
    
    def draw(self, surface):
        # Background
        board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_COLS * CELL_SIZE, BOARD_ROWS * CELL_SIZE)
        pygame.draw.rect(surface, DARK_GRAY, board_rect)
        
        # Grid Lines
        for r in range(BOARD_ROWS + 1):
            y = BOARD_Y + r * CELL_SIZE
            pygame.draw.line(surface, GRID_COLOR, (BOARD_X, y), (BOARD_X + BOARD_COLS * CELL_SIZE, y))
            for c in range(BOARD_COLS + 1):
                x = BOARD_X + c * CELL_SIZE
                pygame.draw.line(surface, GRID_COLOR, (x, BOARD_Y), (x, BOARD_Y + BOARD_ROWS * CELL_SIZE))
                
            # Locked cells
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                color = self.grid[r][c]
                if color:
                    draw_neon_cell(surface, BOARD_X + c * CELL_SIZE, BOARD_Y + r * CELL_SIZE, color)
                        
            # Border
            pygame.draw.rect(surface, NEON_CYAN, board_rect, 2)
            
            
# --- Draw Helpers ---
def draw_neon_cell(surface, x, y, color, size=CELL_SIZE):
    rect = pygame.Rect(x + 1, y + 1, size -2, size - 2)
    # Dim inner fill
    dim = tuple(max(0, int(c * 0.3)) for c in color)
    pygame.draw.rect(surface, dim, rect)
    # Neon Border
    pygame.draw.rect(surface, color, rect, 2)
    
    
def draw_piece(surface, piece, offset_x=BOARD_X, offset_y=BOARD_Y, alpha=255):
    for r, row in enumerate(piece.shape):
        for c, cell in enumerate(row):
            if cell:
                x = offset_x + (piece.col + c) * CELL_SIZE
                y = offset_y + (piece.row + r) * CELL_SIZE
                draw_neon_cell(surface, x, y, piece.color)


def draw_ghost(surface, piece, board):
    ghost = Tetromino(piece.key)
    ghost.shape = [row[:] for row in piece.shape]
    ghost.color = piece.color
    ghost.col   = piece.col
    ghost.row   = piece.row
    
    while board.is_valid(ghost, row_offset=1):
        ghost.row += 1
        
    for r, row in enumerate(ghost.shape):
        for c, cell in enumerate(row):
            if cell and ghost.row + r != piece.row + r:
                x = BOARD_X + (ghost.col + c) * CELL_SIZE
                y = BOARD_Y + (ghost.row + r) * CELL_SIZE
                rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)
                dim = tuple(max(0, int(v * 0.15)) for v in piece.color)
                pygame.draw.rect(surface, dim, rect)
                border = tuple(max(0, int(v * 0.5)) for v in piece.color)
                pygame.draw.rect(surface, border, rect, 1)


def draw_preview(surface, piece, font, label, x, y):
    label_surf = font.render(label, True, DIM_WHITE)
    surface.blit(label_surf, (x, y))
    y += 24
    
    # Center the preview
    cols = len(piece.shape[0])
    rows = len(piece.shape)
    px = x + (SIDEBAR_W - cols * CELL_SIZE) // 2
    py = y + 4
    
    for r, row in enumerate(piece.shape):
        for c, cell in enumerate(row):
            if cell:
                draw_neon_cell(surface, px + c * CELL_SIZE, py + r * CELL_SIZE, piece.color)
    
    return y + rows * CELL_SIZE + 16


def draw_sidebar(surface, font, big_font, score, level, lines, next_piece, held_piece, can_hold):
    x = SIDEBAR_X
    y = BOARD_Y
    
    # HOLD
    hold_label_color = DIM_WHITE if can_hold else(60, 60, 80)
    hold_surf = font.render("HOLD", True, hold_label_color)
    surface.blit(hold_surf, (x, y))
    y += 24
    if held_piece:
        hp = Tetromino(held_piece.key)
        hp.row = 0
        hp.col = 0
        cols = len(hp.shape[0])
        px = x + (SIDEBAR_W - cols * CELL_SIZE) // 2
        for r, row in enumerate(hp.shape):
            for c, cell in enumerate(row):
                if cell:
                    color = hp.color if can_hold else tuple(int(v * 0.3) for v in hp.color)
                    draw_neon_cell(surface, px + c * CELL_SIZE, y + r * CELL_SIZE, color)
        y += len(hp.shape) * CELL_SIZE + 12
    else:
        y += CELL_SIZE * 2 + 12
            
    # Divider
    pygame.draw.line(surface, GRID_COLOR, (x, y), (x + SIDEBAR_W, y))
    y += 12
    
    # NEXT
    np_obj = Tetromino(next_piece.key)
    np_obj.row = 0
    np_obj.col = 0
    y = draw_preview(surface, np_obj, font, "NEXT", x, y)
    
    # Divider
    pygame.draw.line(surface, GRID_COLOR, (x, y), (x + SIDEBAR_W, y))
    y += 12
    
    # Stats
    for label, value in [("SCORE", f"{score}"), ("LEVEL", f"{level}"), ("LINES", f"{lines}")]:
        lbl = font.render(label, True, DIM_WHITE)
        val = big_font.render(value, True, WHITE)
        surface.blit(lbl, (x, y))
        y += 20
        surface.blit(val, (x, y))
        y += val.get_height() + 8
        
        
def draw_overlay(surface, font, big_font, title, subtitle, color):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 10, 200))
    surface.blit(overlay, (0, 0))
    
    title_surf = big_font.render(title, True, color)
    sub_surf   = font.render(subtitle, True, DIM_WHITE)
    
    surface.blit(title_surf, (WINDOW_WIDTH // 2 - title_surf.get_width() //2, 200))
    surface.blit(sub_surf, (WINDOW_WIDTH // 2 - sub_surf.get_width() // 2, 300))
    pygame.display.flip()
    
    
# --- Scoring ---
LINE_SCORES = {0: 0, 1: 100, 2: 300, 3: 500, 4: 800}


# --- Main ---
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Tetris - Neon Black Edition")
    clock = pygame.time.Clock()
    
    font       = pygame.font.SysFont("monospace", 14, bold=True)
    big_font   = pygame.font.SysFont("monospace", 22, bold=True)
    title_font = pygame.font.SysFont("monospace", 44, bold=True)
    
    def new_game():
        board        = Board()
        current      = Tetromino()
        next_piece   = Tetromino()
        held_piece   = None
        can_hold     = True
        score        = 0
        level        = 1
        lines_total  = 0
        fall_speed   = 500    #ms per drop
        fall_timer   = 0
        particles    = []
        return board, current, next_piece, held_piece, can_hold, score, level, lines_total, fall_speed, fall_timer, particles
    
    board, current, next_piece, held_piece, can_hold, score, level, lines_total, fall_speed, fall_timer, particles = new_game()
    
    paused     = False
    game_over  = False
    last_time  = pygame.time.get_ticks()
    
    while True:
        now    = pygame.time.get_ticks()
        dt     = now - last_time
        last_time = now
        
        # --- Event ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_r:
                        board, current, next_piece, held_piece, can_hold, score, level, lines_total, fall_speed, fall_timer = new_game()
                        game_over = False
                    elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()
                    continue
                        
                if event.key == pygame.K_p:
                    paused = not paused
                    
                if paused:
                    continue
                    
                if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    if board.is_valid(current, col_offset=-1):
                        current.col -= 1
                            
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    if board.is_valid(current, col_offset=1):
                        current.col += 1
                
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    if board.is_valid(current, row_offset=1):
                        current.row += 1
                
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    current.rotate()
                    if not board.is_valid(current):
                        current.unrotate()
                        
                elif event.key == pygame.K_SPACE:
                    # Hard Drop
                    while board.is_valid(current, row_offset=1):
                        current.row += 1
                        score += 2
                    board.lock(current)
                    lines, cleared_rows = board.clear_lines()
                    if cleared_rows:
                        spawn_line_particles(particles, cleared_rows, [[board.grid[r][c] for c in range(BOARD_COLS)] for r in range(BOARD_ROWS)])
                    lines_total += lines
                    score += LINE_SCORES.get(lines, 0) * level
                    level = lines_total // 10 + 1
                    fall_speed   = max(100, 500 - (level -1) * 40)
                    current      = next_piece
                    next_piece   = Tetromino()
                    can_hold     = True
                    if board.is_game_over():
                        game_over = True
                        
                elif event.key == pygame.K_c:
                    #Hold piece
                    if can_hold:
                        if held_piece is None:
                            held_piece = Tetromino(current.key)
                            current    = next_piece
                            next_piece = Tetromino()
                        else:
                            held_piece, current = Tetromino(current.key), Tetromino(held_piece.key)
                        can_hold = False
                        
        # --- Update ---
        if not paused and not game_over:
            fall_timer += dt
            if fall_timer >= fall_speed:
                fall_timer = 0
                if board.is_valid(current, row_offset=1):
                    current.row += 1
                else:
                    board.lock(current)
                    lines, cleared_rows = board.clear_lines()
                    if cleared_rows:
                        spawn_line_particles(particles, cleared_rows, [[board.grid[r][c] for c in range(BOARD_COLS)] for r in range(BOARD_ROWS)])
                    lines_total += lines
                    score += LINE_SCORES.get(lines, 0) * level
                    level = lines_total // 10 + 1
                    fall_speed   = max(100, 500 - (level -1) * 40)
                    current      = next_piece
                    next_piece   = Tetromino()
                    can_hold     = True
                    if board.is_game_over():
                        game_over = True
                        
        
        # --- Draw ---
        screen.fill(BLACK)
        board.draw(screen)
        
        if not game_over:
            draw_ghost(screen, current, board)
            draw_piece(screen, current)
            
        draw_sidebar(screen, font, big_font, score, level, lines_total, next_piece, held_piece, can_hold)
        
        if paused:
            draw_overlay(screen, font, big_font, "PAUSED", "Press P to Resume", NEON_CYAN)
        elif game_over:
            draw_overlay(screen, font, title_font, "GAME OVER", f"Score: {score} | R to Restart | Q to Quit", NEON_RED)
        
        # update and draw particles
        for p in particles[:]:
            p.update()
            p.draw(screen)
            if p.life <= 0:
                particles.remove(p)
        
        pygame.display.flip()
        clock.tick(FPS)
        
        
if __name__ == "__main__":
    main()
