import pygame
import sys
import heapq
import random

# ====================
# إعدادات عامة + قياس
# ====================
ZOOM = 1.0

def z(num: int) -> int:
    return int(num * ZOOM)

# ألوان (صيغة أسماء صغيرة كما في الطلب)
black  = (0, 0, 0)
white  = (255, 255, 255)
blue   = (0, 0, 255)
green  = (0, 255, 0)
red    = (255, 0, 0)
yellow = (255, 255, 0)

# إعدادات الشبكة
CELL_SIZE = 30
MAP_ROWS = 20
MAP_COLS = 30
SCREEN_WIDTH = MAP_COLS * CELL_SIZE
SCREEN_HEIGHT = MAP_ROWS * CELL_SIZE
FPS = 15

# ====================
# خريطة بسيطة
# ====================
game_map = [
    [1] * MAP_COLS,
] + [
    [1] + [0] * (MAP_COLS - 2) + [1] for _ in range(MAP_ROWS - 2)
] + [
    [1] * MAP_COLS,
]

# إضافة جدران داخلية
for i in range(3, MAP_ROWS - 3):
    game_map[i][5] = 1
    game_map[i][10] = 1
    game_map[i][15] = 1
    game_map[i][20] = 1

# ====================
# دوال مساعدة
# ====================
def get_neighbors(pos):
    x, y = pos
    neighbors = []
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_ROWS and 0 <= ny < MAP_COLS:
            if game_map[nx][ny] == 0:
                neighbors.append((nx, ny))
    return neighbors


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(start, goal):
    if not (0 <= goal[0] < MAP_ROWS and 0 <= goal[1] < MAP_COLS) or game_map[goal[0]][goal[1]] == 1:
        candidates = [
            (nx, ny)
            for nx in range(max(0, goal[0] - 2), min(MAP_ROWS, goal[0] + 3))
            for ny in range(max(0, goal[1] - 2), min(MAP_COLS, goal[1] + 3))
            if 0 <= nx < MAP_ROWS and 0 <= ny < MAP_COLS and game_map[nx][ny] == 0
        ]
        if candidates:
            goal = candidates[0]
        else:
            return [start]

    open_list = []
    heapq.heappush(open_list, (0, start))
    came_from = {start: None}
    g_score = {start: 0}

    while open_list:
        _, current = heapq.heappop(open_list)
        if current == goal:
            break
        for nxt in get_neighbors(current):
            temp_g = g_score[current] + 1
            if nxt not in g_score or temp_g < g_score[nxt]:
                g_score[nxt] = temp_g
                f = temp_g + heuristic(nxt, goal)
                heapq.heappush(open_list, (f, nxt))
                came_from[nxt] = current

    if goal not in came_from:
        return [start]

    path = []
    node = goal
    while node:
        path.append(node)
        node = came_from.get(node)
    path.reverse()
    return path


def adjust_value(value, min_v, max_v, step, increase_key, decrease_key, keys):
    if keys[increase_key]:
        value = min(max_v, value + step)
    if keys[decrease_key]:
        value = max(min_v, value - step)
    return value


def line_of_sight(start, end):
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return True

    step_x = dx / steps
    step_y = dy / steps
    x, y = x1, y1
    for _ in range(steps):
        x += step_x
        y += step_y
        cx, cy = int(round(x)), int(round(y))
        if not (0 <= cx < MAP_ROWS and 0 <= cy < MAP_COLS):
            return False
        if game_map[cx][cy] == 1:
            return False
    return True

# ====================
# كلاس الشبح
# ====================
class Ghost:
    def __init__(
        self,
        pos,
        corner_target=None,
        delay_steps=10,
        noise=1,
        color=(255, 0, 0),
        vision_range=7,
        intelligence=5,
        speed=0.5,
    ):
        self.pos = pos
        self.corner_target = corner_target
        self.delay_steps = delay_steps
        self.noise = noise
        self.steps = 0
        self.path = []
        self.color = color
        self.vision_range = vision_range
        self.intelligence = intelligence
        self.visited_targets = set()
        self.current_target = None
        self.last_target_time = 0
        self.repath_interval = 5
        self.speed = speed
        self.counter = 0
        self.circle_targets = []

    def can_see_pacman(self, pacman_pos):
        if heuristic(self.pos, pacman_pos) > self.vision_range:
            return False
        return line_of_sight(self.pos, pacman_pos)

    def choose_target(self, pacman_pos):
        if self.can_see_pacman(pacman_pos):
            if random.randint(1, 100) <= self.intelligence * 5:
                target = pacman_pos
            else:
                tx = pacman_pos[0] + random.randint(-self.noise, self.noise)
                ty = pacman_pos[1] + random.randint(-self.noise, self.noise)
                tx = max(1, min(MAP_ROWS - 2, tx))
                ty = max(1, min(MAP_COLS - 2, ty))
                target = (tx, ty)
            if game_map[target[0]][target[1]] == 1:
                neighbors = get_neighbors(target)
                if neighbors:
                    target = random.choice(neighbors)
            self.visited_targets.add(target)
            return target

        free_cells = [
            (r, c)
            for r in range(1, MAP_ROWS - 1)
            for c in range(1, MAP_COLS - 1)
            if game_map[r][c] == 0 and (r, c) != self.pos
        ]
        if free_cells:
            target = random.choice(free_cells)
            self.visited_targets.add(target)
            return target
        neighbors = get_neighbors(self.pos)
        if neighbors:
            target = random.choice(neighbors)
            self.visited_targets.add(target)
            return target
        return self.pos

    def move(self, pacman_pos):
        self.steps += 1

        # Pac-Man classic behavior (intelligence=0)
        if self.intelligence == 0:
            if self.can_see_pacman(pacman_pos):
                path_to_pacman = a_star(self.pos, pacman_pos)
                if len(path_to_pacman) > 1:
                    self.pos = path_to_pacman[1]
                self.circle_targets = []
                self.visited_targets = set()
            else:
                if not self.circle_targets:
                    all_free_cells = [
                        (r, c)
                        for r in range(1, MAP_ROWS - 1)
                        for c in range(1, MAP_COLS - 1)
                        if game_map[r][c] == 0 and (r, c) != self.pos
                    ]
                    remaining_cells = [cell for cell in all_free_cells if cell not in self.visited_targets]
                    if not remaining_cells:
                        self.visited_targets = set()
                        remaining_cells = all_free_cells
                    random.shuffle(remaining_cells)
                    self.circle_targets = remaining_cells

                target = self.circle_targets.pop()
                path_to_target = a_star(self.pos, target)
                if len(path_to_target) > 1:
                    self.pos = path_to_target[1]
                self.visited_targets.add(target)

            if self.pos == pacman_pos:
                print("Game Over! Ghost caught Pac-Man.")
                pygame.quit()
                sys.exit()
            return

        # Ghost AI (A*) intelligence>0
        need_new_path = False
        if not self.path:
            need_new_path = True
        elif self.pos == self.current_target:
            need_new_path = True
        elif self.can_see_pacman(pacman_pos) and self.steps - self.last_target_time >= self.repath_interval:
            need_new_path = True
        elif self.path and len(self.path) > 1 and game_map[self.path[1][0]][self.path[1][1]] == 1:
            need_new_path = True

        if need_new_path:
            self.current_target = self.choose_target(pacman_pos)
            new_path = a_star(self.pos, self.current_target)
            self.path = new_path if new_path and len(new_path) > 1 else []
            self.last_target_time = self.steps

        if len(self.path) > 1:
            next_pos = self.path[1]
            if game_map[next_pos[0]][next_pos[1]] == 0:
                self.pos = next_pos
                self.path = self.path[1:]
            else:
                self.path = []
            if self.pos == pacman_pos:
                print("Game Over! Ghost caught Pac-Man.")
                pygame.quit()
                sys.exit()

    def draw(self, screen):
        r, c = self.pos
        pygame.draw.rect(screen, self.color, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        if self.vision_range > 0:
            pygame.draw.circle(
                screen,
                (200, 200, 200),
                (c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2),
                int(self.vision_range * CELL_SIZE),
                1,
            )
        if self.current_target:
            tr, tc = self.current_target
            pygame.draw.rect(screen, (0, 255, 0), (tc * CELL_SIZE, tr * CELL_SIZE, CELL_SIZE, CELL_SIZE), 2)
        if self.path:
            for i in range(len(self.path) - 1):
                start = self.path[i]
                end = self.path[i + 1]
                pygame.draw.line(
                    screen,
                    (100, 100, 255),
                    (start[1] * CELL_SIZE + CELL_SIZE // 2, start[0] * CELL_SIZE + CELL_SIZE // 2),
                    (end[1] * CELL_SIZE + CELL_SIZE // 2, end[0] * CELL_SIZE + CELL_SIZE // 2),
                    2,
                )

# ====================
# كلاس Pac-Man
# ====================
class PacMan:
    def __init__(self, pos, color=(255, 255, 0), speed=1):
        self.pos = pos
        self.color = color
        self.speed = speed
        self.counter = 0

    def move(self, direction):
        dx, dy = direction
        nx, ny = self.pos[0] + dx, self.pos[1] + dy
        if 0 <= nx < MAP_ROWS and 0 <= ny < MAP_COLS:
            if game_map[nx][ny] == 0:
                self.pos = (nx, ny)

    def draw(self, screen):
        r, c = self.pos
        pygame.draw.rect(screen, self.color, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))

class Wall(pygame.sprite.Sprite):
    def __init__(self,x,y,width,height, color):
        super().__init__()
        self.image = pygame.Surface([z(width), z(height)])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.top = z(y)
        self.rect.left = z(x)

def setupRoomOne(all_sprites_list, color):
    wall_list=pygame.sprite.Group()
    walls = [ [0,0,6,600],[0,0,600,6],[0,600,606,6],[600,0,6,606],[300,0,6,66],[60,60,186,6],[360,60,186,6],[60,120,66,6],[60,120,6,126],[180,120,246,6],[300,120,6,66],[480,120,66,6],[540,120,6,126],[120,180,126,6],[120,180,6,126],[360,180,126,6],[480,180,6,126],[180,240,6,126],[180,360,246,6],[420,240,6,126],[240,240,42,6],[324,240,42,6],[240,240,6,66],[240,300,126,6],[360,240,6,66],[0,300,66,6],[540,300,66,6],[60,360,66,6],[60,360,6,186],[480,360,66,6],[540,360,6,186],[120,420,366,6],[120,420,6,66],[480,420,6,66],[180,480,246,6],[300,480,6,66],[120,540,126,6],[360,540,126,6] ]
    for item in walls:
        wall=Wall(item[0],item[1],item[2],item[3],color)
        wall_list.add(wall)
        all_sprites_list.add(wall)
    return wall_list

def setupGate(all_sprites_list):
      gate = pygame.sprite.Group()
      gate.add(Wall(282,242,42,2,white))
      all_sprites_list.add(gate)
      return gate

class Block(pygame.sprite.Sprite):
    def __init__(self, color, width, height):
        super().__init__()
        self.image = pygame.Surface([z(width), z(height)])
        self.image.fill(white)
        self.image.set_colorkey(white)
        pygame.draw.ellipse(self.image,color,[0,0,z(width),z(height)])
        self.rect = self.image.get_rect()


def draw_food(screen, food_positions):
    for r, c in food_positions:
        pygame.draw.circle(
            screen,
            (0, 255, 0),
            (c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2),
            CELL_SIZE // 4,
        )


def update_settings(pacman, ghosts, keys):
    for ghost in ghosts:
        ghost.speed = adjust_value(ghost.speed, 0.1, 3.0, 0.1, pygame.K_1, pygame.K_q, keys)
        ghost.noise = adjust_value(ghost.noise, 0, 10, 1, pygame.K_2, pygame.K_w, keys)
        ghost.vision_range = adjust_value(ghost.vision_range, 1, 20, 1, pygame.K_3, pygame.K_e, keys)
        ghost.intelligence = adjust_value(ghost.intelligence, 0, 10, 1, pygame.K_4, pygame.K_r, keys)
        ghost.delay_steps = adjust_value(ghost.delay_steps, 1, 30, 1, pygame.K_5, pygame.K_t, keys)
    pacman.speed = adjust_value(pacman.speed, 0.1, 3.0, 0.1, pygame.K_6, pygame.K_y, keys)


def draw_settings(screen, font, pacman, ghosts):
    ghost = ghosts[0]
    lines = [
        f"Ghost Speed: {ghost.speed:.2f}",
        f"Ghost Noise: {ghost.noise}",
        f"Ghost Vision: {ghost.vision_range}",
        f"Ghost Intelligence: {ghost.intelligence}",
        f"Ghost Delay Steps: {ghost.delay_steps}",
        "",
        f"Pac-Man Speed: {pacman.speed:.2f}",
        "",
        "Controls:",
        "1/Q = Ghost Speed + / -",
        "2/W = Noise + / -",
        "3/E = Vision + / -",
        "4/R = Intelligence + / -",
        "5/T = Delay Steps + / -",
        "6/Y = Pac-Man Speed + / -",
    ]
    x, y = 10, 10
    for line in lines:
        text = font.render(line, True, white)
        screen.blit(text, (x, y))
        y += 20

# ====================
# إعداد pygame والشاشة (حسب الطلب)
# ====================
pygame.init()
try:
    screen = pygame.display.set_mode([z(606), z(606)], pygame.FULLSCREEN | pygame.SCALED)
except Exception:
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Pacman')
background = pygame.Surface(screen.get_size()).convert()
background.fill(black)
clock = pygame.time.Clock()
pygame.font.init()
try:
    font = pygame.font.Font("freesansbold.ttf", z(24))
except Exception:
    font = pygame.font.SysFont(None, 24)

selected_pacman_algo = "Manual"
selected_ghost_algo = "Random"

# ==========================================
# قائمة البداية (GUI)
# ==========================================

def show_intro_menu():
    global selected_pacman_algo, selected_ghost_algo
    menu_running = True
    current_selection = 0
    pacman_options = ["Manual", "A*"]
    ghost_options = ["Random", "A*"]
    p_idx = g_idx = 0

    while menu_running:
        screen.fill(black)
        title = font.render("Select AI Algorithms", True, yellow)
        screen.blit(title, [z(180), z(100)])

        # خيار Pac-Man
        color = red if current_selection == 0 else white
        prefix = "> " if current_selection == 0 else " "
        text_surf = font.render(prefix + f"Pacman: < {pacman_options[p_idx]} >", True, color)
        screen.blit(text_surf, [z(100), z(200)])

        # خيار الأشباح
        color = red if current_selection == 1 else white
        prefix = "> " if current_selection == 1 else " "
        text_surf = font.render(prefix + f"Ghosts: < {ghost_options[g_idx]} >", True, color)
        screen.blit(text_surf, [z(100), z(280)])

        # زر البدء
        color = green if current_selection == 2 else white
        prefix = "> " if current_selection == 2 else " "
        text_surf = font.render(prefix + "START GAME", True, color)
        screen.blit(text_surf, [z(220), z(400)])

        info = font.render("Use Arrows to Change / Enter to Select", True, blue)
        screen.blit(info, [z(80), z(500)])

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    current_selection = (current_selection - 1) % 3
                elif event.key == pygame.K_DOWN:
                    current_selection = (current_selection + 1) % 3
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    if current_selection == 0:
                        p_idx = (p_idx + (1 if event.key == pygame.K_RIGHT else -1)) % 2
                    elif current_selection == 1:
                        g_idx = (g_idx + (1 if event.key == pygame.K_RIGHT else -1)) % 2
                elif event.key == pygame.K_RETURN and current_selection == 2:
                    selected_pacman_algo = pacman_options[p_idx]
                    selected_ghost_algo = ghost_options[g_idx]
                    menu_running = False

# ==========================================
# رسائل النهاية (Win / Game Over) مبسطة
# ==========================================

def doNext(message, left=None, all_sprites_list=None, block_list=None, monsta_list=None, pacman_collide=None, wall_list=None, gate=None):
    overlay = pygame.Surface((z(400), z(200)))
    overlay.set_alpha(150)
    overlay.fill((128, 128, 128))
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                startGame()
                return

        screen.blit(overlay, (z(100), z(200)))
        text1 = font.render(message, True, white)
        screen.blit(text1, [z(130 if left is None else left), z(233)])
        text2 = font.render("Press ENTER to Play Again", True, white)
        screen.blit(text2, [z(100), z(303)])
        text3 = font.render("Press ESCAPE to Quit", True, white)
        screen.blit(text3, [z(130), z(333)])

        pygame.display.flip()
        clock.tick(10)

# ====================
# تشغيل اللعبة في دالة startGame
# ====================

def startGame():
    # إنشاء الكائنات في كل بدء جديد
    pacman = PacMan(pos=(MAP_ROWS // 2, MAP_COLS // 2), speed=1)
    ghosts = [
        Ghost(pos=(MAP_ROWS - 2, MAP_COLS - 2), corner_target=(1, 1), intelligence=0, color=(255, 100, 100), speed=0.75),
        Ghost(pos=(MAP_ROWS - 2, 1), corner_target=(1, MAP_COLS - 2), intelligence=0, color=(255, 0, 0), speed=0.75),
        Ghost(pos=(1, MAP_COLS - 2), corner_target=(MAP_ROWS - 2, 1), intelligence=0, color=(200, 50, 50), speed=0.75),
        Ghost(pos=(MAP_ROWS - 2, MAP_COLS // 2), corner_target=(MAP_ROWS - 2, MAP_COLS - 2), intelligence=0, color=(255, 150, 0), speed=0.75),
    ]

    food_positions = [
        (r, c)
        for r in range(1, MAP_ROWS - 1)
        for c in range(1, MAP_COLS - 1)
        if game_map[r][c] == 0 and (r, c) != pacman.pos
    ]

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        keys = pygame.key.get_pressed()
        update_settings(pacman, ghosts, keys)

        direction = (0, 0)
        if keys[pygame.K_UP]:
            direction = (-1, 0)
        elif keys[pygame.K_DOWN]:
            direction = (1, 0)
        elif keys[pygame.K_LEFT]:
            direction = (0, -1)
        elif keys[pygame.K_RIGHT]:
            direction = (0, 1)

        pacman.counter += pacman.speed
        while pacman.counter >= 1:
            pacman.move(direction)
            pacman.counter -= 1
            if pacman.pos in food_positions:
                food_positions.remove(pacman.pos)

        for ghost in ghosts:
            ghost.counter += ghost.speed
            while ghost.counter >= 1:
                ghost.move(pacman.pos)
                ghost.counter -= 1

        # رسم الخريطة
        screen.blit(background, (0, 0))
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                color = (50, 50, 50) if game_map[r][c] == 1 else (20, 20, 20)
                pygame.draw.rect(
                    screen,
                    color,
                    (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                    0 if game_map[r][c] == 1 else 1,
                )

        draw_food(screen, food_positions)
        pacman.draw(screen)
        for ghost in ghosts:
            ghost.draw(screen)
        draw_settings(screen, font, pacman, ghosts)

        pygame.display.flip()
        clock.tick(FPS)

# ==========================================
# تشغيل القائمة ثم اللعبة
# ==========================================
show_intro_menu()
print(f"Game Starting with: Pacman={selected_pacman_algo}, Ghosts={selected_ghost_algo}")
startGame()
pygame.quit()
sys.exit()
