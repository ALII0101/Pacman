import pygame
import sys
import random
import heapq 

# ==========================================
# Settings and Zoom
# ==========================================
ZOOM = 1.5
BASE_SPEED = 4

black = (0,0,0)
white = (255,255,255)
blue = (0,0,255)
green = (0,255,0)
red = (255,0,0)
purple = (255,0,255)
yellow = (255, 255, 0)
cyan = (0, 255, 255)

# A* Settings
MAP_ROWS = 19
MAP_COLS = 19
game_map = [] 

try:
    pacman_icon=pygame.image.load('images/pacman.png')
    pygame.display.set_icon(pacman_icon)
except:
    pass

def z(num):
    return int(num * ZOOM)

# ==========================================
# A* Helper Functions & Algorithm
# ==========================================

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def get_neighbors(node):
    (r, c) = node
    neighbors = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        if 0 <= nr < MAP_ROWS and 0 <= nc < MAP_COLS:
            if game_map[nr][nc] == 0:
                neighbors.append((nr, nc))
    return neighbors

def a_star(start, goal):
    if not (0 <= goal[0] < MAP_ROWS and 0 <= goal[1] < MAP_COLS) or game_map[goal[0]][goal[1]] == 1:
        candidates = [
            (nx, ny)
            for nx in range(max(0, goal[0] - 2), min(MAP_ROWS, goal[0] + 3))
            for ny in range(max(0, goal[1] - 2), min(MAP_COLS, goal[1] + 3))
            if 0 <= nx < MAP_ROWS and 0 <= ny < MAP_COLS and game_map[nx][ny] == 0
        ]
        if candidates:
            candidates.sort(key=lambda pos: heuristic(pos, goal)) # sort , key(heuristic),lampda(way), pos (temp varaibles)
            goal = candidates[0]
        else:
            return [start] # ghost cant move 

    open_list = [] # use heapq librey for a*
    heapq.heappush(open_list, (0, start)) # priority queue 
    came_from = {start: None}
    g_score = {start: 0} # تكلفه

    # for min road to pac
    while open_list:
        _, current = heapq.heappop(open_list)
        
        if current == goal:
            break
            
        for nxt in get_neighbors(current):
            temp_g = g_score[current] + 1 # +1 for every step
            if nxt not in g_score or temp_g < g_score[nxt]:
                g_score[nxt] = temp_g
                f = temp_g + heuristic(nxt, goal)
                heapq.heappush(open_list, (f, nxt))# add for list 
                came_from[nxt] = current

    if goal not in came_from:
        return [start]

    path = [] # from start to goal 
    node = goal # from goal to start
    while node:
        path.append(node)
        node = came_from.get(node) # until came_from[start] = None
    path.reverse()# from start to end 
    return path

# ==========================================
# Game Classes
# ==========================================

class Wall(pygame.sprite.Sprite):# draw walls 
    def __init__(self,x,y,width,height, color):# every time want to make wall use this temple
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface([z(width), z(height)])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.top = z(y)
        self.rect.left = z(x)

def setupRoomOne(all_sprites_list, color):# use class  wall to set walls
    wall_list=pygame.sprite.RenderPlain()
    walls = [ [0,0,6,600],[0,0,600,6],[0,600,606,6],[600,0,6,606],[300,0,6,66],[60,60,186,6],[360,60,186,6],[60,120,66,6],[60,120,6,126],[180,120,246,6],[300,120,6,66],[480,120,66,6],[540,120,6,126],[120,180,126,6],[120,180,6,126],[360,180,126,6],[480,180,6,126],[180,240,6,126],[180,360,246,6],[420,240,6,126],[240,240,42,6],[324,240,42,6],[240,240,6,66],[240,300,126,6],[360,240,6,66],[0,300,66,6],[540,300,66,6],[60,360,66,6],[60,360,6,186],[480,360,66,6],[540,360,6,186],[120,420,366,6],[120,420,6,66],[480,420,6,66],[180,480,246,6],[300,480,6,66],[120,540,126,6],[360,540,126,6] ]
    for item in walls:
        wall=Wall(item[0],item[1],item[2],item[3],color)
        wall_list.add(wall)
        all_sprites_list.add(wall)
    return wall_list

def setupGate(all_sprites_list):# ghosts gate to be  in 
      gate = pygame.sprite.RenderPlain()
      gate.add(Wall(282,242,42,2,white))
      all_sprites_list.add(gate)
      return gate

class Block(pygame.sprite.Sprite):# small dots pacman eats  
    def __init__(self, color, width, height):
        pygame.sprite.Sprite.__init__(self) 
        self.image = pygame.Surface([z(width), z(height)])
        self.image.fill(white)
        self.image.set_colorkey(white)
        pygame.draw.ellipse(self.image,color,[0,0,z(width),z(height)])
        self.rect = self.image.get_rect() 

class PowerPellet(pygame.sprite.Sprite):# pig food for blue ghosts (power pellet)
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        size = z(16)
        self.image = pygame.Surface([size, size])
        self.image.fill(white)
        self.image.set_colorkey(white)
        pygame.draw.ellipse(self.image, red, [0,0,size,size])
        self.rect = self.image.get_rect()
        self.rect.left = x
        self.rect.top = y

class Player(pygame.sprite.Sprite):
    change_x=0
    change_y=0
    def __init__(self,x,y, filename):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load(filename).convert()
        
        base_size = 30 
        new_size = z(base_size)
        self.image = pygame.transform.scale(self.image, (new_size, new_size))

        self.original_image = self.image
        self.image.set_colorkey(black)
        self.rect = self.image.get_rect()
        self.rect.top = z(y)
        self.rect.left = z(x)
        self.prev_x = z(x)
        self.prev_y = z(y)
        self.start_x = z(x)
        self.start_y = z(y)

    def prevdirection(self):# save lastmove 
        self.prev_x = self.change_x
        self.prev_y = self.change_y

    def changespeed(self,x,y):
        self.change_x+=x
        self.change_y+=y
          
    def update(self,walls,gate):
        old_x=self.rect.left
        new_x=old_x+self.change_x
        prev_x=old_x+self.prev_x
        self.rect.left = new_x
        old_y=self.rect.top
        new_y=old_y+self.change_y
        prev_y=old_y+self.prev_y

        x_collide = pygame.sprite.spritecollide(self, walls, False)
        if x_collide:
            self.rect.left=old_x
        else:
            self.rect.top = new_y
            y_collide = pygame.sprite.spritecollide(self, walls, False)
            if y_collide:
                self.rect.top=old_y

        if gate != False:
          gate_hit = pygame.sprite.spritecollide(self, gate, False)
          if gate_hit:
            self.rect.left=old_x
            self.rect.top=old_y

class Ghost(Player):# ghost = player in move and  crash with walls
    def __init__(self, x, y, filename):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load(filename).convert()
        
        base_size = 24
        new_size = z(base_size)
        self.image = pygame.transform.scale(self.image, (new_size, new_size))
        
        self.image.set_colorkey(black)
        self.original_image = self.image
        self.rect = self.image.get_rect()
        self.rect.top = z(y)
        self.rect.left = z(x)
        
        self.prev_x = z(x)
        self.prev_y = z(y)
        self.change_x = 0
        self.change_y = 0
        
        self.start_x = z(x)
        self.start_y = z(y)
        self.state = "normal" 
        self.normal_image = self.image
        
        # متغيرات الحركة
        self.grid_target = None
        self.pixel_target = None
        self.speed = z(4) 
        self.random_target = None
        self.last_grid_pos = None # لحفظ آخر مكان لتجنب العودة
        
        self.scared_image = pygame.Surface(self.image.get_size()).convert_alpha()
        self.scared_image.fill((0,0,0,0)) 
        mask = pygame.mask.from_surface(self.image)
        for mx in range(mask.get_size()[0]):
            for my in range(mask.get_size()[1]):
                if mask.get_at((mx,my)):
                    self.scared_image.set_at((mx,my), (0, 0, 255, 255))
        
        eye_w = int(new_size * 0.15)
        eye_h = int(new_size * 0.15)
        pygame.draw.rect(self.scared_image, (200, 200, 255), [int(new_size*0.25), int(new_size*0.3), eye_w, eye_h]) 
        pygame.draw.rect(self.scared_image, (200, 200, 255), [int(new_size*0.60), int(new_size*0.3), eye_w, eye_h]) 
        pygame.draw.line(self.scared_image, (200, 200, 255), (int(new_size*0.2), int(new_size*0.7)), (int(new_size*0.8), int(new_size*0.7)), 2) 

        self.dead_image = pygame.Surface(self.image.get_size()).convert_alpha()
        self.dead_image.fill((0,0,0,0))
        cx1, cy = int(new_size*0.3), int(new_size*0.4)
        cx2 = int(new_size*0.7)
        rad = int(new_size*0.2)
        pupil = int(new_size*0.08)
        pygame.draw.circle(self.dead_image, white, (cx1, cy), rad)
        pygame.draw.circle(self.dead_image, blue, (cx1, cy), pupil)
        pygame.draw.circle(self.dead_image, white, (cx2, cy), rad)
        pygame.draw.circle(self.dead_image, blue, (cx2, cy), pupil)

    def set_mode(self, mode):# normal,scared,dead
        self.state = mode
        if mode == "scared":
            self.image = self.scared_image
            self.speed = z(2) 
            self.random_target = None
        elif mode == "dead":
            self.image = self.dead_image
            self.speed = z(8) 
            self.grid_target = None 
            self.pixel_target = None
        else:
            self.image = self.normal_image
            self.state = "normal"
            self.speed = z(4) 

    # ==========================================
    # دالة الحركة العشوائية المحسنة (بدون أخطاء)
    # ==========================================
    def random_move_smart(self, game_map_data):
        # 1. هل الشبح يتحرك حالياً نحو هدف؟
        if self.pixel_target:
            target_x, target_y = self.pixel_target
            diff_x = target_x - self.rect.centerx
            diff_y = target_y - self.rect.centery
            step = int(self.speed)

            # إذا اقترب جداً من الهدف، نقوم بعملية Snap ونعتبره وصل
            if abs(diff_x) <= step and abs(diff_y) <= step:
                self.rect.centerx = target_x
                self.rect.centery = target_y
                self.pixel_target = None # وصل للهدف، يحتاج قرار جديد
            else:
                # تحرك نحو الهدف
                if abs(diff_x) > abs(diff_y):
                    self.rect.x += step if diff_x > 0 else -step
                    self.rect.centery = target_y
                else:
                    self.rect.y += step if diff_y > 0 else -step
                    self.rect.centerx = target_x
            return

        # 2. إذا لم يكن له هدف، نحن في منتصف مربع. نختار الاتجاه التالي
        curr_gx = (self.rect.centerx - z(6)) // z(30)
        curr_gy = (self.rect.centery - z(6)) // z(30)
        
        # حفظ الموقع الحالي
        if self.last_grid_pos is None:
            self.last_grid_pos = (curr_gy, curr_gx)

        # البحث عن الجيران المتاحين
        neighbors = []
        # فوق، تحت، يسار، يمين
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] 
        
        for dr, dc in directions:
            nr, nc = curr_gy + dr, curr_gx + dc
            if 0 <= nr < len(game_map_data) and 0 <= nc < len(game_map_data[0]):
                if game_map_data[nr][nc] == 0:
                    neighbors.append((nr, nc))
        
        if neighbors:
            # إذا كان هناك أكثر من خيار، نحاول تجنب العودة للمربع السابق
            valid_choices = [n for n in neighbors if n != self.last_grid_pos]
            
            if len(valid_choices) > 0:
                # نختار عشوائياً من الخيارات الجديدة (تقدم أو انعطاف)
                next_node = random.choice(valid_choices)
            else:
                # طريق مسدود، لا مفر من العودة للخلف
                next_node = neighbors[0]

            # تحديث المعلومات
            self.last_grid_pos = (curr_gy, curr_gx)
            
            # تحويل الهدف الجديد إلى بكسل
            target_tx = z(30 * next_node[1] + 32)
            target_ty = z(30 * next_node[0] + 32)
            self.pixel_target = (target_tx, target_ty)


    # ==========================================
    # دالة الحركة الذكية A*
    # ==========================================
    def astar_move(self, pacman_pos_grid, game_map_data):
        cell = z(30)
        #يحول موقعه بالبيكسل إلى موقعه على الخريطة المربعية (grid).
        curr_gx = (self.rect.centerx - z(6)) // cell
        curr_gy = (self.rect.centery - z(6)) // cell
        
        # يمنع الشبح من الخروج عن حدود الخريطة.
        curr_gx = max(0, min(curr_gx, MAP_COLS-1))
        curr_gy = max(0, min(curr_gy, MAP_ROWS-1))

        final_goal = pacman_pos_grid

        # إذا الشبح ميت، يتحرك نحو "منزله".
        # 
        if self.state == "dead":
            final_goal = (8, 9) 
            # عند الوصول، يعود إلى الحالة الطبيعية.
            if curr_gx == 9 and curr_gy == 8: 
                self.set_mode("normal")
                return
        #إذا الشبح خائف، لا يلاحق Pac-Man، بل يتحرك إلى هدف عشوائي آمن داخل الخريطة.
        elif self.state == "scared":
            if self.random_target is None or (curr_gx == self.random_target[1] and curr_gy == self.random_target[0]):
                attempts = 0
                while attempts < 100:
                    rr = random.randint(1, MAP_ROWS-2)
                    rc = random.randint(1, MAP_COLS-2)
                    if game_map_data[rr][rc] == 0:
                        self.random_target = (rr, rc)
                        break
                    attempts += 1
                if self.random_target is None: self.random_target = (1,1) 
            final_goal = self.random_target

        if self.grid_target is None:
            path = a_star((curr_gy, curr_gx), final_goal)
            if len(path) < 2:
                # في حالة عدم وجود طريق (أو وصلنا)، نعيد المحاولة في اللفة القادمة
                if self.state == "scared": self.random_target = None
                return
            self.grid_target = path[1]
            target_tx = z(30 * self.grid_target[1] + 32)
            target_ty = z(30 * self.grid_target[0] + 32)
            self.pixel_target = (target_tx, target_ty)

        target_x, target_y = self.pixel_target
        diff_x = target_x - self.rect.centerx
        diff_y = target_y - self.rect.centery
        step = int(self.speed)

        if abs(diff_x) <= step and abs(diff_y) <= step:
            self.rect.centerx = target_x
            self.rect.centery = target_y
            self.grid_target = None
        else:
            if abs(diff_x) > abs(diff_y):
                if diff_x > 0: self.rect.x += step
                else: self.rect.x -= step
                self.rect.centery = target_y 
            else:
                if diff_y > 0: self.rect.y += step
                else: self.rect.y -= step
                self.rect.centerx = target_x 

    
    def update(self, walls, gate):
        if self.state == "dead": pass
        else: Player.update(self, walls, gate)

pygame.init()
screen = pygame.display.set_mode([z(606), z(606)], pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption('Pacman')
background = pygame.Surface(screen.get_size())
background = background.convert()
background.fill(black)
clock = pygame.time.Clock()
pygame.font.init()
font = pygame.font.Font("freesansbold.ttf", z(24))

w = 303-16
p_h = (7*60)+19
m_h = (4*60)+19
b_h = (3*60)+19
i_w = 303-16-32
c_w = 303+(32-16)

selected_pacman_algo = "Manual"
selected_ghost_algo = "Random"

def show_intro_menu():
    global selected_ghost_algo
    
    menu_running = True
    current_selection = 0 
    ghost_options = ["Random", "A*"]
    g_idx = 0
    
    while menu_running:
        screen.fill(black)
        title = font.render("Select Ghost AI", True, yellow)
        screen.blit(title, [z(200), z(100)])
        info_pacman = font.render("Pacman: Manual Control (Arrows)", True, white)
        screen.blit(info_pacman, [z(100), z(180)])
        
        if current_selection == 0:
            color = red; prefix = "> "
        else:
            color = white; prefix = "  "
        g_text = f"Ghosts: < {ghost_options[g_idx]} >"
        text_surf = font.render(prefix + g_text, True, color)
        screen.blit(text_surf, [z(100), z(240)])
        
        if current_selection == 1:
            color = green; prefix = "> "
        else:
            color = white; prefix = "  "
        start_text = "START GAME"
        text_surf = font.render(prefix + start_text, True, color)
        screen.blit(text_surf, [z(220), z(350)])
        
        info = font.render("Use Arrows to Change / Enter to Select", True, blue)
        screen.blit(info, [z(80), z(500)])
        
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
                if event.key == pygame.K_UP:
                    current_selection -= 1
                    if current_selection < 0: current_selection = 1 
                elif event.key == pygame.K_DOWN:
                    current_selection += 1
                    if current_selection > 1: current_selection = 0 
                elif event.key == pygame.K_RIGHT:
                    if current_selection == 0: g_idx = (g_idx + 1) % len(ghost_options)
                elif event.key == pygame.K_LEFT:
                    if current_selection == 0: g_idx = (g_idx - 1) % len(ghost_options)
                elif event.key == pygame.K_RETURN:
                    if current_selection == 1: 
                        selected_ghost_algo = ghost_options[g_idx]
                        menu_running = False 

#دالة startGame() هي الحلقة الرئيسية للعبة Pac-Man.
# كل شيء يبدأ هنا: إعداد الخريطة، إضافة Pac-Man، الأشباح، الكتل (النقاط)، والأقراص الكبيرة (Power Pellets)، ثم تبدأ حلقة اللعبة التي تتكرر كل إطار.
def startGame():
    global game_map
    current_wall_color = blue 
    
    all_sprites_list = pygame.sprite.RenderPlain()
    block_list = pygame.sprite.RenderPlain()
    power_pellet_list = pygame.sprite.RenderPlain()
    monsta_list = pygame.sprite.RenderPlain()
    pacman_collide = pygame.sprite.RenderPlain()
    
    wall_list = setupRoomOne(all_sprites_list, current_wall_color)
    gate = setupGate(all_sprites_list)

    game_map = [[0 for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]
    for r in range(MAP_ROWS):
        for c in range(MAP_COLS):
            x_pos = z(c * 30 + 32)
            y_pos = z(r * 30 + 32)
            check_rect = pygame.Rect(x_pos - 2, y_pos - 2, 4, 4)
            collision = False
            for wall_item in wall_list:
                if check_rect.colliderect(wall_item.rect):
                    collision = True; break
            for g in gate:
                if check_rect.colliderect(g.rect):
                    collision = True; break
            if collision: game_map[r][c] = 1 
            else: game_map[r][c] = 0 

    Pacman = Player( w, p_h, "images/pacman.png" )
    all_sprites_list.add(Pacman)
    pacman_collide.add(Pacman)
      
    Blinky = Ghost( w, b_h, "images/Blinky.png" )
    Pinky = Ghost( w, m_h, "images/Pinky.png" )
    Inky = Ghost( i_w, m_h, "images/Inky.png" )
    Clyde = Ghost( c_w, m_h, "images/Clyde.png" )

    monsta_list.add(Blinky)
    all_sprites_list.add(Blinky)
    all_sprites_list.add(Pinky)
    all_sprites_list.add(Inky)
    all_sprites_list.add(Clyde)
    ghosts_queue = [Pinky, Inky, Clyde] 

    power_pellet_positions = [(2, 1), (2, 17), (16, 2), (16, 16)]
    for pos in power_pellet_positions:
        pp_x = z(30*pos[1]+32)-z(7)
        pp_y = z(30*pos[0]+32)-z(7)
        pp = PowerPellet(pp_x, pp_y)
        power_pellet_list.add(pp)
        all_sprites_list.add(pp)

    for row in range(19):
        for column in range(19):
            if (row == 7 or row == 8) and (column == 8 or column == 9 or column == 10): continue
            is_power_pellet = False
            for pp_pos in power_pellet_positions:
                if row == pp_pos[0] and column == pp_pos[1]:
                    is_power_pellet = True; break
            if is_power_pellet: continue

            block = Block(yellow, 4, 4)
            block.rect.x = z(30*column+6)+z(26)
            block.rect.y = z(30*row+6)+z(26)
            check_rect = block.rect.inflate(z(12), z(12))
            collides = False
            for wall in wall_list:
                if check_rect.colliderect(wall.rect):
                    collides = True; break
            for g in gate:
                if check_rect.colliderect(g.rect):
                    collides = True
            if collides: continue
            block_list.add(block); all_sprites_list.add(block)

    score = 0
    level_done = False
    scared_timer = 0
    spawn_timer = 0 
    
    # سرعة باك مان
    move_step = z(6) 

    game_map[8][9] = 0 
    game_map[7][9] = 0

    while not level_done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
                if event.key == pygame.K_LEFT: Pacman.changespeed(-move_step,0); Pacman.image = pygame.transform.rotate(Pacman.original_image, 180)
                if event.key == pygame.K_RIGHT: Pacman.changespeed(move_step,0); Pacman.image = pygame.transform.rotate(Pacman.original_image, 0)
                if event.key == pygame.K_UP: Pacman.changespeed(0,-move_step); Pacman.image = pygame.transform.rotate(Pacman.original_image, 90)
                if event.key == pygame.K_DOWN: Pacman.changespeed(0,move_step); Pacman.image = pygame.transform.rotate(Pacman.original_image, -90)
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT: Pacman.changespeed(move_step,0)
                if event.key == pygame.K_RIGHT: Pacman.changespeed(-move_step,0)
                if event.key == pygame.K_UP: Pacman.changespeed(0,move_step)
                if event.key == pygame.K_DOWN: Pacman.changespeed(0,-move_step)

        Pacman.update(wall_list,gate)

        if len(ghosts_queue) > 0:
            spawn_timer += 1
            if spawn_timer >= 150: 
                next_ghost = ghosts_queue.pop(0) 
                monsta_list.add(next_ghost)
                all_sprites_list.add(next_ghost)
                spawn_timer = 0
        
        p_grid_x = (Pacman.rect.centerx - z(6)) // z(30)
        p_grid_y = (Pacman.rect.centery - z(6)) // z(30)

        for monster in monsta_list:
            # ++++++++++++++++++++++++++++++++++++++++++++++
            # إصلاح مشكلة العيون: إذا مات الشبح نستخدم A* دائماً
            # ++++++++++++++++++++++++++++++++++++++++++++++
            if monster.state == "dead":
                monster.astar_move((p_grid_y, p_grid_x), game_map)
            elif selected_ghost_algo == "A*":
                monster.astar_move((p_grid_y, p_grid_x), game_map)
            else:
                monster.random_move_smart(game_map)
            
            monster.update(wall_list,False)
        
        blocks_hit_list = pygame.sprite.spritecollide(Pacman, block_list, True)
        score += len(blocks_hit_list)
        
        if len(block_list) == 0 and len(power_pellet_list) == 0:
            doNext("YOU WON!",z(235),all_sprites_list,block_list,monsta_list,pacman_collide,wall_list,gate)
            return 

        power_hit_list = pygame.sprite.spritecollide(Pacman, power_pellet_list, True)
        if len(power_hit_list) > 0:
            score += len(power_hit_list) * 50
            scared_timer = 200
            for monster in monsta_list:
                if monster.state != "dead":
                    monster.set_mode("scared")

        if scared_timer > 0:
            scared_timer -= 1
            if scared_timer == 0:
                for monster in monsta_list:
                    if monster.state == "scared":
                        monster.set_mode("normal")

        monsta_hit_list = pygame.sprite.spritecollide(Pacman, monsta_list, False)
        for monster in monsta_hit_list:
            if monster.state == "scared":
                monster.set_mode("dead")
                score += 200
            elif monster.state == "normal":
                doNext("Game Over",z(235),all_sprites_list,block_list,monsta_list,pacman_collide,wall_list,gate)
                return

        screen.fill(black)
        wall_list.draw(screen)
        gate.draw(screen)
        all_sprites_list.draw(screen)
        monsta_list.draw(screen)

        text=font.render("Score: "+str(score), True, red)
        screen.blit(text, [z(10), z(10)])

        pygame.display.flip()
        clock.tick(30)

#هذا الجزء هو دالة doNext التي تظهر شاشة بعد انتهاء اللعبة (مثل "Game Over" أو "You Win") وتنتظر اللاعب ليقرر: إعادة اللعب أو الخروج.
def doNext(message,left,all_sprites_list,block_list,monsta_list,pacman_collide,wall_list,gate):
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_RETURN:
                    del all_sprites_list; del block_list; del monsta_list; del pacman_collide; del wall_list; del gate
                    show_intro_menu() 
                    print(f"Game Starting with: Pacman={selected_pacman_algo}, Ghosts={selected_ghost_algo}")
                    startGame()
                    return

        w = pygame.Surface((z(400),z(200)))
        w.set_alpha(10)
        w.fill((128,128,128))
        screen.blit(w, (z(100),z(200)))
        text1=font.render(message, True, white)
        screen.blit(text1, [left, z(233)])
        text2=font.render("Press ENTER to Play Again", True, white)
        screen.blit(text2, [z(100), z(303)])
        text3=font.render("Press ESCAPE to Quit", True, white)
        screen.blit(text3, [z(130), z(333)])
        pygame.display.flip()
        clock.tick(10)

show_intro_menu()
print(f"Game Starting with: Pacman={selected_pacman_algo}, Ghosts={selected_ghost_algo}")
startGame()
pygame.quit()