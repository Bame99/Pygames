import pygame
import sys
import math
import random
from collections import deque

# =============================
# PAC-MAN
# =============================
# NEW CONCEPTS TODAY:
# - Tile/grid system: the level is a 2D array, each number
# means something (wall, path, pellet). This is how Doom's
# Maps work too.
# - BFS pathfinding: ghosts find the shortest path to you by
# exploring outward like ripples in a pond until they find
# the target. One of the most important alhorithms in CS.
# =============================

pygame.init()

TILE        = 24    # each grid cell is 24x24 pixels
COLS        = 28    # maze width in tiles
ROWS        = 31    # maze height in tiles
WIDTH       = COLS * TILE
HEIGHT      = ROWS * TILE + 60  # +60 for HUD at bottom
FPS         = 60

BLACK   = (0,   0,  0   )
WHITE   = (255, 255, 255)
YELLOW  = (240, 210, 30 )
BLUE    = (30, 60,   220)
RED     = (220, 50,   50)
PINK    = (240, 130, 180)
CYAN    = (50, 220,  220)
ORANGE  = (230, 130,  40)
GRAY    = (80, 80,    80)
DIM     = (0, 0,      20)
SCARED  = (30, 30,   200)   # ghost color when frightened

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PAC-MAN")
clock       = pygame.time.Clock()
font        = pygame.font.SysFont("monospace", 20, bold=True)
font_large  = pygame.font.SysFont("monospace", 42, bold=True)
font_small  = pygame.font.SysFont("monospace", 14)

# ==================================
# MAZE
# WHY a 2D list for the map?
# Each number is a "tile type". The renderer loops over every
# cell and draws the right thing based on the number.
# 0 = wall, 1 = pellet, 2 = empty path, 3 = power pellet
# 4 = ghost house door (ghosts pass through, pac-man can't)
# This is called a tilemap = the backbone of nearly every 2D
# game and the conceptual root of Doom's BSP map system.
# ===================================
WALL    = 0
DOT     = 1
EMPTY   = 2
POWER   = 3
DOOR    = 4

MAZE_TEMPLATE = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,0,0,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,3,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,3,0],
    [0,1,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,1,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,1,1,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,1,1,1,1,1,1,1,1,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,0,0,0,4,4,0,0,0,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,0,2,2,2,2,2,2,0,1,0,0,1,0,0,0,0,0,0],
    [2,2,2,2,2,2,1,2,2,1,0,2,2,2,2,2,2,0,1,2,2,1,2,2,2,2,2,2],
    [0,0,0,0,0,0,1,0,0,1,0,2,2,2,2,2,2,0,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,2,2,2,2,2,2,2,2,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,1,0,0,0,0,1,0,0,1,0,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,1,0,0,0,0,1,0,0,0,0,1,0,0,1,0,0,0,0,0,0,1,0,0,0,0,1,0],
    [0,3,1,1,0,0,1,1,1,1,1,1,2,2,1,1,1,1,1,1,1,1,0,0,1,1,3,0],
    [0,0,0,1,0,0,1,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,1,0,0,0],
    [0,0,0,1,0,0,1,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,1,0,0,0],
    [0,1,1,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
]

def make_maze():
    # WHY copy with list comprehension?
    # We need a fresh mutable copy each game. If we modify
    # MAZE_TEMPLATE directly, restarting won't restore dots.
    return [row[:] for row in MAZE_TEMPLATE]

maze = make_maze()

def is_walkable(col, row, for_ghost=False):
    # WHY a function for this?
    # Collision with walls is checked dozens of times per frame
    # One function means one place to fix if logic changes.
    if col < 0 or col >= COLS or row < 0 or row >= ROWS:
        # Tunnel wraparound rows
        return True
    t = maze[row][col]
    if t == WALL:
        return False
    if t == DOOR:
        return for_ghost    # only ghosts can pass the door
    return True

def tile_center(col,row):
    # WHY center? Movement snaps to tile centers so pac-man
    # always aligns with corridors and never clips walls.
    return (col * TILE + TILE // 2, row * TILE + TILE // 2)

def pixel_to_tile(px,py):
    return(px // TILE, py // TILE)

# ==============================================
# PAC-MAN
# ==============================================
PAC_SPEED   = 2     # pixels per frame
PAC_RADIUS  = 10
PAC_DIE_FRAMES = 50

class PacMan:
    def __init__(self):
        self.reset()
        
    def reset(self):
        # Start tile
        self.col        = 14
        self.row        = 23
        cx, cy          = tile_center(self.col, self.row)
        self.x          = float(cx)
        self.y          = float(cy)
        self.dir        = (0, 0)        # current movement direction (dx, dy)
        self.next_dir   = (0, 0)        # buffered next direction
        self.mouth      = 0             # mouth animation angle
        self.mouth_d    = 1             # mouth opening/closing direction
        self.alive      = True
        self.dying      = False         # True while death animation plays
        self.die_timer  = 0

    def start_death(self):
        # Called when a ghost catches pac-man
        self.dying      = True
        self.die_timer  = 0

    def update(self):
        if self.dying:
            self.die_timer += 1
            if self.die_timer >= PAC_DIE_FRAMES:
                self.dying = False
                self.alive = False
            return None
        
        if not self.alive:
            return None
    
        # WHY buffer the next direction?
        # If you press a key just before a corner, it feels
        # unresponsive if ignored. Buffering it and applying
        # it when possible makes controls feel smooth.
        ndx, ndy = self.next_dir
        if (ndx, ndy) != (0,0):
            # Snap position to check to check: are we close enough to tile center?
            cx, cy = tile_center(self.col, self.row)
            dist_to_center = abs(self.x - cx) + abs(self.y - cy)
            ncol = self.col + ndx
            nrow = self.row + ndy
            if dist_to_center <= TILE // 2 and is_walkable(ncol, nrow):
                self.dir = self.next_dir
                # Snap exactly to center so turns are crisp
                self.x = float(cx)
                self.y = float(cy)

        dx, dy = self.dir
        nx = self.x + dx * PAC_SPEED
        ny = self.y + dy * PAC_SPEED
    
        # Check wall collision ahead
        check_col = int((nx + dx * PAC_RADIUS) // TILE)
        check_row = int((ny + dy * PAC_RADIUS) // TILE)
        if is_walkable(check_col, check_row):
            self.x = nx
            self.y = ny
        else:
        # Snap to tile center when blocked
            self.x, self.y = tile_center(self.col, self.row)
            self.dir = (0, 0)
        
        # Tunnel wraparound
        if self.x < 0:
            self.x = WIDTH - 1.0
        if self.x >= WIDTH:
            self.x = 1.0
    
        self.col, self.row = pixel_to_tile(int(self.x), int(self.y))
    
        # Eat a dot
        t = maze[self.row][self.col]
        if t == DOT:
            maze[self.row][self.col] = EMPTY
            return 10
        if t == POWER:
            maze[self.row][self.col] = EMPTY
            return 50
        return 0

        # Mouth animation
        self.mouth += 3 * self.mouth_d
        if self.mouth >= 40:
            self.mouth_d = -1
        if self.mouth <= 0:
            self.mouth_d = 1

    def draw(self):
        ix, iy = int(self.x), int(self.y)
        
        if self.dying:
            progress = self.die_timer / PAC_DIE_FRAMES # 0.0 -> 1.0
            radius =  int(PAC_RADIUS * (1.0 - progress))
            open_angle = int(progress * 180)
            if radius > 0:
                pygame.draw.circle(screen, YELLOW, (ix, iy), radius)
                base_angle = 0
                for da in range(-open_angle, open_angle + 1, 2):
                    rad = math.radians(base_angle + da)
                    ex = ix + math.cos(rad) * radius
                    ey = iy - math.sin(rad) * radius
                    pygame.draw.line(screen, DIM, (ix, iy), (int(ex), int(ey)), 2)
            return

        if not self.alive:
            return

        pygame.draw.circle(screen, YELLOW, (ix, iy), PAC_RADIUS)
        dx, dy = self.dir if self.dir != (0, 0) else (1, 0)
        angle_offset = 30 - self.mouth
        base_angle = math.degrees(math.atan2(-dy, dx))
        for da in range(-angle_offset, angle_offset + 1, 2):
            rad = math.radians(base_angle + da)
            ex = ix + math.cos(rad) * PAC_RADIUS
            ey = iy - math.sin(rad) * PAC_RADIUS
            pygame.draw.line(screen, DIM, (ix, iy), (int(ex), int(ey)), 2)

# =========================================
# GHOSTS
# WHY a class for ghosts?
# All 4 ghosts share the same structure but different colors,
# start positions, and AI targets. A class lets us make 4
# instances instead of copy-pasting the same code 4 times.
# This is the core idea behind Object Oriented Programming
# =========================================
GHOST_SPEED         = 1.8
SCARED_SPEED        = 1.0
SCARED_DURATION     = 300
GHOST_EAT_FRAMES    = 30

class Ghost:
    def __init__(self, col, row, color, name):
        self.start_col  = col
        self.start_row  = row
        self.color      = color
        self.name       = name
        self.reset()
        
    def reset(self):
        self.col        = self.start_col
        self.row        = self.start_row
        cx, cy          = tile_center(self.col, self.row)
        self.x          = float(cx)
        self.y          = float(cy)
        self.dir        = (0, -1)
        self.scared     = 0         # countdown while frightened
        self.eaten      = False
        self.eat_anim   = 0
        
    def bfs_next_dir(self, target_col, target_row, pac):
        # ===================================
        # BFS Pathfinding
        # WHY BFS (Breadth First Search)?
        # BFS explores tiles outward in all directions equally,
        # like ripples in a pond. It guarantees the SHORTEST
        # path to the target.
        #
        # How it works:
        # 1. Start at the ghost's current tile
        # 2. Add all walkable neighbours to a queue
        # 3. For each neighbour, add THEIR neighbours
        # 4. Keep going until we reach the target tiles
        # 5. Walk the path backwards to find the first step
        #
        # WHY a deque? IT's a double-ended queue. popleft()
        # removes from the front in 0(1) time - much faster
        # than list.pop(0) which is 0(n).
        # =====================================
        start = (self.col, self.row)
        target = (target_col, target_row)
        if start == target:
            return self.dir
        
        queue   = deque()
        queue.append(start)
        came_from = {start: None}   # maps each tile to how we got there
        
        while queue:
            if len(came_from) > COLS * ROWS:
                return self.dir
            current = queue.popleft()
            if current == target:
                break
            cx, cy = current
            for dx, dy in [(0,-1),(0,1),(-1,0),(1,0)]:
                nx, ny = cx + dx, cy + dy
                if (nx, ny) not in came_from and is_walkable(nx, ny, for_ghost=True):
                    came_from[(nx, ny)] = current
                    queue.append((nx, ny))

        # Reconstruct path back to start
        if target not in came_from:
            return self.dir     # no path found, keep current direction
        
        path = []
        node = target
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()
            
        # path[0] is start, path[1] is the next step
        if len(path) < 2:
            return self.dir
        next_tile = path[1]
        return (next_tile[0] - self.col, next_tile[1] - self.row)

    def update(self, pac):
        if self.eat_anim > 0:
            self.eat_anim -= 1
            
        if self.eaten:
            # Head back to ghost house
            ENTRY_COL = 13
            ENTRY_ROW = 11
            SPAWN_ROW = 14
            
            if self.row < SPAWN_ROW:
                self.dir = self.bfs_next_dir(ENTRY_COL, ENTRY_ROW, pac)
                if self.col == ENTRY_COL and self.row == ENTRY_ROW:
                    self.dir = (0, 1)
            else:
                self.eaten   = False
                self.scared  = 0
                self.dir     = (0, -1)
                
        elif self.scared > 0:
            self.scared -= 1
            dirs = [(0,-1),(0,1),(-1,0),(1,0)]
            self.dir = random.choice(dirs)
            target_col = self.col + self.dir[0]
            target_row = self.row + self.dir[1]
            
            if self.col == target_col and self.row == target_row:
                self.eaten = False
                self.scared = 0
    
        else:
            # Each ghost has a different targeting strategy
            # WHY? This is what makes the original ghosts feel
            # like they have personalities.
            if self.name == "blinky":
                # Blinky always targets pac-man directly
                target_col, target_row = pac.col, pac.row
            elif self.name == "pinky":
                # Pinky targets 4 tiles ahead of pac-man
                target_col = pac.col + pac.dir[0] * 4
                target_row = pac.row + pac.dir[1] * 4
            elif self.name == "inky":
                # Inky targets randomly near pac-man
                import random
                target_col = max(0, min(COLS-1, pac.col + random.randint(-3, 3)))
                target_row = max(0, min(ROWS-1, pac.row + random.randint(-3, 3)))
            else:             
                # Clyde wanders randomly
                import random
                while True:
                    target_col = random.randint(0, COLS-1)
                    target_row = random.randint(0, ROWS-1)
                    if is_walkable(target_col, target_row, for_ghost=True):
                        break
                    
            self.dir = self.bfs_next_dir(target_col, target_row, pac)
            
        speed = SCARED_SPEED if (self.scared > 0 and not self.eaten) else GHOST_SPEED
        if self.eaten:
            speed = GHOST_SPEED * 1.5
            
        nx = self.x + self.dir[0] * speed
        ny = self.y + self.dir[1] * speed
        
        check_col = int((nx + self.dir[0] * (TILE//2 - 2)) // TILE)
        check_row = int((ny + self.dir[1] * (TILE//2 - 2)) // TILE)
        if is_walkable(check_col, check_row, for_ghost=True):
            self.x = nx
            self.y = ny
        else:
            self.x, self.y = tile_center(self.col, self.row)
            # Pick a new random direction when blocked
            import random
            dirs = [(0,-1),(0,1),(-1,0),(1,0)]
            random.shuffle(dirs)
            for d in dirs:
                tc = self.col + d[0]
                tr = self.row + d[1]
                if is_walkable(tc, tr, for_ghost=True):
                    self.dir = d
                    break
        
        # Tunnel
        if self.x < 0:      self.x = float(WIDTH - 1)
        if self.x >= WIDTH: self.x = 1.0
        
        self.col, self.row = pixel_to_tile(int(self.x), int(self.y))
        
    def draw(self):
        ix, iy  = int(self.x), int(self.y)
        r       = TILE // 2 - 2
        color = SCARED if self.scared > 0 else self.color
        if self.eaten:
            color = GRAY
        
        if self.eat_anim > 0:
            # Flash between white and ghost's color
            flash = (self.eat_anim // 4) % 2 == 0
            color = WHITE if flash else self.color
            pygame.draw.circle(screen, color, (ix, iy), r)
            ring_r = r + (GHOST_EAT_FRAMES - self.eat_anim) // 2
            pygame.draw.circle(screen, self.color, (ix, iy), ring_r, 2)
        # Body
        body = pygame.Rect(ix - r, iy - r, r*2, r*2 + 4)
        pygame.draw.ellipse(screen, color, pygame.Rect(ix-r, iy - r, r*2, r*2))
        pygame.draw.rect(screen, color, pygame.Rect(ix-r, iy, r*2, r))
        
        # Skirt (wavy bottom)
        for i in range(3):
            sx = ix - r + i * (r * 2 // 3)
            pygame.draw.circle(screen, color, (sx + r//3, iy + r), r//3)
            
        # Eyes
        if not self.scared and not self.eaten:
            pygame.draw.circle(screen, WHITE, (ix-4, iy-3), 4)
            pygame.draw.circle(screen, WHITE, (ix+4, iy-3), 4)
            pygame.draw.circle(screen, BLUE,  (ix-3 + self.dir[0]*2, iy-3 + self.dir[1]*2), 2)
            pygame.draw.circle(screen, BLUE,  (ix+5 + self.dir[0]*2, iy-3 + self.dir[1]*2), 2)
        
# -- Create game objects ---
pac     = PacMan()
ghosts  = [
    Ghost(13, 14, RED,      "blinky"),
    Ghost(14, 14, PINK,     "pinky"),
    Ghost(13, 15, CYAN,     "inky"),
    Ghost(14, 15, ORANGE,   "clyde"),
]

# -- Game State ---
score       = 0
lives       = 3
state       = "playing"     # "playing" | "lost" | "won"
total_dots = sum(row.count(DOT) + row.count(POWER) for row in maze)

def frighten_ghosts():
    for g in ghosts:
        if not g.eaten:
            g.scared = SCARED_DURATION
            
def restart():
    global maze, pac, ghosts, score, lives, state, total_dots
    maze    = make_maze()
    pac     = PacMan()
    ghosts  = [
        Ghost(13, 14, RED,      "blinky"),
        Ghost(14, 14, PINK,     "pinky"),
        Ghost(13, 15, CYAN,     "inky"),
        Ghost(14, 15, ORANGE,   "clyde"),
    ]
    score   = 0
    lives   = 3
    state   = "playing"
    total_dots = sum(row.count(DOT) + row.count(POWER) for row in maze)
    
# ================================================
# MAIN LOOP
# ================================================
while True:
    clock.tick(FPS)
    
    # -- Events -- 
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
            if state == "playing" and pac.alive:
                if event.key == pygame.K_LEFT:
                    pac.next_dir = (-1, 0)
                if event.key == pygame.K_RIGHT:
                    pac.next_dir = (1, 0)
                if event.key == pygame.K_UP:
                    pac.next_dir = (0, -1)
                if event.key == pygame.K_DOWN:
                    pac.next_dir = (0, 1)

    # -- Update ---
    if state == "playing" and pac.alive:
        result = pac.update()
    
        # Mouth animation (moved here so it always runs)
        pac.mouth += 3 * pac.mouth_d
        if pac.mouth >= 40: pac.mouth_d = -1
        if pac.mouth <= 0: pac.mouth_d = 1
        
        if result == 10:
            score += 10
        elif result == 50:
            score += 50
            frighten_ghosts()
            
        for g in ghosts:
            g.update(pac)
            
            # Ghost catches pac-man
            dist = abs(g.col - pac.col) + abs(g.row - pac.row)
            if dist <= 1 and pac.alive:
                if g.scared > 0:
                    # Eat the ghost
                    g.eaten = True
                    g.scared = 0
                    score += 200
                elif not g.eaten:
                    lives -= 1
                    if lives <= 0:
                        state = "lost"
                    else:
                        pac.reset()
                        for gh in ghosts:
                            gh.reset()

        # Win - all dots eaten
        dots_left = sum(row.count(DOT) + row.count(POWER) for row in maze)
        if dots_left == 0:
            state = "won"
            
    # -- Draw --
    screen.fill(DIM)
    
    # Draw maze
    for row in range(ROWS):
        for col in range(COLS):
            t = maze[row][col]
            rx = col * TILE
            ry = row * TILE
            if t == WALL:
                # WHY inset? Drawing slightly inside the tile
                # gives a cleaner grid alook with visible gaps.
                pygame.draw.rect(screen, BLUE, pygame.Rect(rx+1, ry+1, TILE-2, TILE-2), border_radius=3)
            elif t == DOT:
                pygame.draw.circle(screen, WHITE, (rx + TILE//2, ry + TILE//2), 2)
            elif t == POWER:
                # Power pellets pulse using the frame counter
                r = 5 + (pygame.time.get_ticks() // 200) % 3
                pygame.draw.circle(screen, WHITE, (rx + TILE//2, ry + TILE//2), r)
            elif t == DOOR:
                pygame.draw.rect(screen, PINK, pygame.Rect(rx+2, ry + TILE//2 - 2, TILE-4, 4))
                
    # Draw ghosts then pac-man
    for g in ghosts:
        g.draw()
    pac.draw()
    
    # HUD
    hud_y = ROWS * TILE + 8
    screen.blit(font.render("SCORE: " + str(score), True, WHITE), (8, hud_y))
    for i in range(lives):
        pygame.draw.circle(screen, YELLOW, (WIDTH -30 - i * 28, hud_y +12), 10)
        
    if state == "won":
        msg = font_large.render("YOU WIN!", True, YELLOW)
        sub = font_small.render("Press R to play again", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))

    if state == "lost":
        msg = font_large.render("GAME OVER", True, RED)
        sub = font_small.render("Press R to restart", True, GRAY)
        screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        
    pygame.display.flip()