import pygame
import random
import os

pygame.init()

SCREEN_WIDTH = 700
SCREEN_HEIGHT = 760
CELL_SIZE = 70
GRID_SIZE = 9
PADDING = 4

WHITE = (255, 255, 255)
BACKGROUND = (30, 30, 30)
SELECTED_COLOR = (255, 255, 0)
GREEN = (0, 255, 0)
GOLD = (255, 215, 0)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("开心消消乐")

ANIMAL_IMAGES = []
for i in range(8, 14):
    img = pygame.image.load(f'images/{i}.jpg')
    img = pygame.transform.scale(img, (CELL_SIZE - PADDING * 2, CELL_SIZE - PADDING * 2))
    ANIMAL_IMAGES.append(img)

SPECIAL_IMAGES = []
for i in range(1, 8):
    img = pygame.image.load(f'images/{i}.jpg')
    img = pygame.transform.scale(img, (CELL_SIZE - PADDING * 2, CELL_SIZE - PADDING * 2))
    SPECIAL_IMAGES.append(img)

MAGIC_BIRD = SPECIAL_IMAGES[0]
BOMB_IMAGES = SPECIAL_IMAGES[1:7]

VINE_IMAGE = pygame.image.load('images/14.jpg')
VINE_IMAGE = pygame.transform.scale(VINE_IMAGE, (SCREEN_WIDTH, SCREEN_HEIGHT))

NORMAL_TILE = 0
SPECIAL_BOMB = 1
SPECIAL_MAGIC = 2
SPECIAL_ROW = 3
SPECIAL_COLUMN = 4

ANIMAL_NAMES = ['小鸡', '小熊', '小兔', '小猫', '小狗', '小猴']

MAX_LEVELS = 20
UNLOCKED_LEVELS = 1

try:
    FONT = pygame.font.SysFont('SimHei', 24)
    SMALL_FONT = pygame.font.SysFont('SimHei', 20)
    TITLE_FONT = pygame.font.SysFont('SimHei', 48)
except:
    FONT = pygame.font.Font(None, 24)
    SMALL_FONT = pygame.font.Font(None, 20)
    TITLE_FONT = pygame.font.Font(None, 48)

class Tile:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

class Level:
    def __init__(self, level_num):
        self.level_num = level_num
        self.unlocked = level_num <= UNLOCKED_LEVELS
        self.completed = False
        
        if level_num == 1:
            self.task_type = 'collect'
            self.target_count = 30
            self.target_animal = 0
            self.max_moves = 30
            self.description = f"消除99个小鸡"
        elif level_num == 2:
            self.task_type = 'score'
            self.target_score = 1000
            self.max_moves = 30
            self.description = f"达到1000分"
        elif level_num == 3:
            self.task_type = 'collect'
            self.target_count = 60
            self.target_animal = 1
            self.max_moves = 25
            self.description = f"消除60个小熊"
        elif level_num == 4:
            self.task_type = 'score'
            self.target_score = 2000
            self.max_moves = 25
            self.description = f"达到2000分"
        elif level_num == 5:
            self.task_type = 'collect'
            self.target_count = 80
            self.target_animal = 2
            self.max_moves = 30
            self.description = f"消除80个小兔"
        else:
            self.task_type = 'score'
            self.target_score = level_num * 800
            self.max_moves = max(20, 35 - level_num)
            self.description = f"达到{self.target_score}分"

class Game:
    def __init__(self, level=None):
        self.grid = []
        self.selected = None
        self.score = 0
        self.matching = []
        self.magic_target = None
        self.level = level
        self.moves = 0
        self.collected_count = 0
        self.init_grid()
    
    def init_grid(self):
        self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                while True:
                    tile = Tile(NORMAL_TILE, random.randint(0, 5))
                    self.grid[row][col] = tile
                    if not self.is_match(row, col):
                        break
    
    def is_match(self, row, col):
        if self.grid[row][col] is None:
            return False
        tile = self.grid[row][col].value
        if col >= 2:
            if self.grid[row][col-1] and self.grid[row][col-2]:
                if self.grid[row][col-1].value == tile and self.grid[row][col-2].value == tile:
                    return True
        if row >= 2:
            if self.grid[row-1][col] and self.grid[row-2][col]:
                if self.grid[row-1][col].value == tile and self.grid[row-2][col].value == tile:
                    return True
        return False
    
    def draw(self):
        screen.fill(BACKGROUND)
        
        font = FONT
        small_font = SMALL_FONT
        
        text = font.render(f"分数: {self.score}", True, WHITE)
        screen.blit(text, (10, 5))
        
        if self.level:
            moves_left = self.level.max_moves - self.moves
            moves_text = font.render(f"步数: {moves_left}", True, WHITE if moves_left > 5 else (255, 100, 100))
            screen.blit(moves_text, (SCREEN_WIDTH - 110, 5))
            
            if self.level.task_type == 'collect':
                progress = min(self.collected_count / self.level.target_count, 1)
                progress_text = small_font.render(f"{self.collected_count}/{self.level.target_count}", True, WHITE)
                
                small_target_img = pygame.transform.scale(ANIMAL_IMAGES[self.level.target_animal], (30, 30))
                screen.blit(small_target_img, (10, 32))
                task_text = small_font.render(f"消除 {ANIMAL_NAMES[self.level.target_animal]}", True, WHITE)
                screen.blit(task_text, (45, 38))
                screen.blit(progress_text, (SCREEN_WIDTH - 90, 38))
                
                pygame.draw.rect(screen, (50, 50, 50), (10, 52, 150, 8))
                pygame.draw.rect(screen, (0, 255, 0), (10, 52, 150 * progress, 8))
            else:
                progress = min(self.score / self.level.target_score, 1)
                progress_text = small_font.render(f"{self.score}/{self.level.target_score}", True, WHITE)
                task_text = small_font.render(f"目标: {self.level.target_score} 分", True, WHITE)
                screen.blit(task_text, (10, 38))
                screen.blit(progress_text, (SCREEN_WIDTH - 120, 38))
                
                pygame.draw.rect(screen, (50, 50, 50), (10, 52, 150, 8))
                pygame.draw.rect(screen, (0, 255, 0), (10, 52, 150 * progress, 8))
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = col * CELL_SIZE + PADDING
                y = row * CELL_SIZE + PADDING + 65
                tile = self.grid[row][col]
                
                if tile:
                    if tile.type == SPECIAL_MAGIC:
                        screen.blit(MAGIC_BIRD, (x, y))
                    elif tile.type == SPECIAL_BOMB:
                        screen.blit(BOMB_IMAGES[tile.value], (x, y))
                    elif tile.type == SPECIAL_ROW:
                        screen.blit(ANIMAL_IMAGES[tile.value], (x, y))
                        pygame.draw.line(screen, (255, 255, 0), (x + 5, y + (CELL_SIZE - PADDING * 2) // 2), (x + (CELL_SIZE - PADDING * 2) - 5, y + (CELL_SIZE - PADDING * 2) // 2), 4)
                        pygame.draw.line(screen, (255, 215, 0), (x + 8, y + (CELL_SIZE - PADDING * 2) // 2 - 2), (x + (CELL_SIZE - PADDING * 2) - 8, y + (CELL_SIZE - PADDING * 2) // 2 - 2), 2)
                    elif tile.type == SPECIAL_COLUMN:
                        screen.blit(ANIMAL_IMAGES[tile.value], (x, y))
                        pygame.draw.line(screen, (0, 255, 255), (x + (CELL_SIZE - PADDING * 2) // 2, y + 5), (x + (CELL_SIZE - PADDING * 2) // 2, y + (CELL_SIZE - PADDING * 2) - 5), 4)
                        pygame.draw.line(screen, (0, 215, 255), (x + (CELL_SIZE - PADDING * 2) // 2 - 2, y + 8), (x + (CELL_SIZE - PADDING * 2) // 2 - 2, y + (CELL_SIZE - PADDING * 2) - 8), 2)
                    else:
                        screen.blit(ANIMAL_IMAGES[tile.value], (x, y))
                
                if (row, col) in self.matching:
                    pygame.draw.rect(screen, SELECTED_COLOR, (x-2, y-2, CELL_SIZE-2, CELL_SIZE-2), 3)
        
        if self.selected:
            row, col = self.selected
            x = col * CELL_SIZE + PADDING
            y = row * CELL_SIZE + PADDING + 65
            pygame.draw.rect(screen, SELECTED_COLOR, (x-2, y-2, CELL_SIZE-2, CELL_SIZE-2), 3)
        
        pygame.display.flip()
    
    def get_cell(self, pos):
        x, y = pos
        col = (x - PADDING) // CELL_SIZE
        row = (y - PADDING - 65) // CELL_SIZE
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return (row, col)
        return None
    
    def swap(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        self.grid[r1][c1], self.grid[r2][c2] = self.grid[r2][c2], self.grid[r1][c1]
    
    def is_adjacent(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        return (abs(r1-r2) == 1 and c1 == c2) or (abs(c1-c2) == 1 and r1 == r2)
    
    def find_matches(self):
        matches = []
        
        for row in range(GRID_SIZE):
            col = 0
            while col < GRID_SIZE:
                if not self.grid[row][col]:
                    col += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while col + count < GRID_SIZE and self.grid[row][col+count] and self.grid[row][col+count].value == tile:
                    count += 1
                if count >= 3:
                    for i in range(count):
                        matches.append((row, col+i))
                col += count
        
        for col in range(GRID_SIZE):
            row = 0
            while row < GRID_SIZE:
                if not self.grid[row][col]:
                    row += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while row + count < GRID_SIZE and self.grid[row+count][col] and self.grid[row+count][col].value == tile:
                    count += 1
                if count >= 3:
                    for i in range(count):
                        matches.append((row+i, col))
                row += count
        
        return list(set(matches))
    
    def find_t_l_shapes(self):
        shapes = []
        
        for row in range(1, GRID_SIZE-1):
            for col in range(1, GRID_SIZE-1):
                if not self.grid[row][col]:
                    continue
                tile = self.grid[row][col].value
                
                if self.grid[row-1][col] and self.grid[row+1][col]:
                    if self.grid[row-1][col].value == tile and self.grid[row+1][col].value == tile:
                        if col >= 2 and self.grid[row][col-1] and self.grid[row][col-2]:
                            if self.grid[row][col-1].value == tile and self.grid[row][col-2].value == tile:
                                shapes.append((row, col))
                        if col + 2 < GRID_SIZE and self.grid[row][col+1] and self.grid[row][col+2]:
                            if self.grid[row][col+1].value == tile and self.grid[row][col+2].value == tile:
                                shapes.append((row, col))
                
                if self.grid[row][col-1] and self.grid[row][col+1]:
                    if self.grid[row][col-1].value == tile and self.grid[row][col+1].value == tile:
                        if row >= 2 and self.grid[row-1][col] and self.grid[row-2][col]:
                            if self.grid[row-1][col].value == tile and self.grid[row-2][col].value == tile:
                                shapes.append((row, col))
                        if row + 2 < GRID_SIZE and self.grid[row+1][col] and self.grid[row+2][col]:
                            if self.grid[row+1][col].value == tile and self.grid[row+2][col].value == tile:
                                shapes.append((row, col))
        
        return shapes
    
    def find_four_in_row(self):
        four_in_row = []
        four_in_col = []
        
        for row in range(GRID_SIZE):
            col = 0
            while col < GRID_SIZE:
                if not self.grid[row][col]:
                    col += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while col + count < GRID_SIZE and self.grid[row][col+count] and self.grid[row][col+count].value == tile:
                    count += 1
                if count == 4:
                    four_in_row.append((row, col))
                col += count
        
        for col in range(GRID_SIZE):
            row = 0
            while row < GRID_SIZE:
                if not self.grid[row][col]:
                    row += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while row + count < GRID_SIZE and self.grid[row+count][col] and self.grid[row+count][col].value == tile:
                    count += 1
                if count == 4:
                    four_in_col.append((row, col))
                row += count
        
        return four_in_row, four_in_col
    
    def find_five_in_row(self):
        five_in_row = []
        
        for row in range(GRID_SIZE):
            col = 0
            while col < GRID_SIZE:
                if not self.grid[row][col]:
                    col += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while col + count < GRID_SIZE and self.grid[row][col+count] and self.grid[row][col+count].value == tile:
                    count += 1
                if count >= 5:
                    five_in_row.append((row, col))
                col += count
        
        for col in range(GRID_SIZE):
            row = 0
            while row < GRID_SIZE:
                if not self.grid[row][col]:
                    row += 1
                    continue
                tile = self.grid[row][col].value
                count = 1
                while row + count < GRID_SIZE and self.grid[row+count][col] and self.grid[row+count][col].value == tile:
                    count += 1
                if count >= 5:
                    five_in_row.append((row, col))
                row += count
        
        return five_in_row
    
    def remove_matches(self, matches):
        for row, col in matches:
            if self.grid[row][col]:
                if self.level and self.level.task_type == 'collect':
                    if self.grid[row][col].value == self.level.target_animal:
                        self.collected_count += 1
                self.grid[row][col] = None
        self.score += len(matches) * 10
    
    def activate_bomb(self, row, col):
        affected = []
        
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                nr, nc = row + dr, col + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                    affected.append((nr, nc))
        
        for r, c in affected:
            if self.grid[r][c]:
                if self.level and self.level.task_type == 'collect':
                    if self.grid[r][c].value == self.level.target_animal:
                        self.collected_count += 1
                self.grid[r][c] = None
        
        self.score += len(affected) * 15
    
    def activate_row(self, row):
        for col in range(GRID_SIZE):
            if self.grid[row][col]:
                if self.level and self.level.task_type == 'collect':
                    if self.grid[row][col].value == self.level.target_animal:
                        self.collected_count += 1
                self.grid[row][col] = None
        self.score += GRID_SIZE * 12
    
    def activate_column(self, col):
        for row in range(GRID_SIZE):
            if self.grid[row][col]:
                if self.level and self.level.task_type == 'collect':
                    if self.grid[row][col].value == self.level.target_animal:
                        self.collected_count += 1
                self.grid[row][col] = None
        self.score += GRID_SIZE * 12
    
    def activate_magic_bird(self, target_value):
        count = 0
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] and self.grid[row][col].value == target_value:
                    if self.level and self.level.task_type == 'collect':
                        if self.grid[row][col].value == self.level.target_animal:
                            self.collected_count += 1
                    self.grid[row][col] = None
                    count += 1
        
        self.score += count * 25
    
    def drop_tiles(self):
        for col in range(GRID_SIZE):
            empty_row = GRID_SIZE - 1
            for row in range(GRID_SIZE-1, -1, -1):
                if self.grid[row][col]:
                    if row != empty_row:
                        self.grid[empty_row][col] = self.grid[row][col]
                        self.grid[row][col] = None
                    empty_row -= 1
            
            for row in range(empty_row, -1, -1):
                self.grid[row][col] = Tile(NORMAL_TILE, random.randint(0, 5))
    
    def process_matches(self):
        matches = self.find_matches()
        
        while matches:
            t_l_shapes = self.find_t_l_shapes()
            five_in_row = self.find_five_in_row()
            four_in_row, four_in_col = self.find_four_in_row()
            
            for row, col in five_in_row:
                if self.grid[row][col]:
                    self.grid[row][col] = Tile(SPECIAL_MAGIC, self.grid[row][col].value)
            
            for row, col in four_in_row:
                if self.grid[row][col]:
                    self.grid[row][col] = Tile(SPECIAL_ROW, self.grid[row][col].value)
            
            for row, col in four_in_col:
                if self.grid[row][col]:
                    self.grid[row][col] = Tile(SPECIAL_COLUMN, self.grid[row][col].value)
            
            bomb_positions = []
            for row, col in t_l_shapes:
                if self.grid[row][col] and self.grid[row][col].type == NORMAL_TILE:
                    bomb_positions.append((row, col))
            
            for row, col in matches:
                if self.grid[row][col]:
                    if self.grid[row][col].type == SPECIAL_BOMB:
                        self.activate_bomb(row, col)
                    elif self.grid[row][col].type == SPECIAL_MAGIC:
                        self.magic_target = self.grid[row][col].value
                    elif self.grid[row][col].type == SPECIAL_ROW:
                        self.activate_row(row)
                    elif self.grid[row][col].type == SPECIAL_COLUMN:
                        self.activate_column(col)
            
            if self.magic_target is not None:
                self.activate_magic_bird(self.magic_target)
                self.magic_target = None
            
            self.matching = matches
            self.draw()
            pygame.time.wait(300)
            
            self.remove_matches(matches)
            
            for row, col in bomb_positions:
                if (row, col) not in matches:
                    self.grid[row][col] = Tile(SPECIAL_BOMB, self.grid[row][col].value)
                else:
                    original_value = -1
                    for r, c in matches:
                        if r == row and c == col:
                            for dr in [-1, 0, 1]:
                                for dc in [-1, 0, 1]:
                                    nr, nc = row + dr, col + dc
                                    if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and self.grid[nr][nc]:
                                        if self.grid[nr][nc].type != SPECIAL_BOMB and self.grid[nr][nc].type != SPECIAL_MAGIC:
                                            original_value = self.grid[nr][nc].value
                                            break
                                if original_value != -1:
                                    break
                    if original_value == -1:
                        original_value = random.randint(0, 5)
                    self.grid[row][col] = Tile(SPECIAL_BOMB, original_value)
            
            self.matching = []
            self.draw()
            pygame.time.wait(200)
            
            self.drop_tiles()
            self.draw()
            pygame.time.wait(200)
            
            matches = self.find_matches()
    
    def handle_magic_swap(self, target_pos):
        r, c = target_pos
        if self.grid[r][c]:
            target_value = self.grid[r][c].value
            self.activate_magic_bird(target_value)
            self.draw()
            pygame.time.wait(500)
            self.drop_tiles()
            self.draw()
            pygame.time.wait(300)
            self.process_matches()
    
    def handle_click(self, pos):
        cell = self.get_cell(pos)
        if not cell:
            return
        
        if self.magic_target is not None:
            self.handle_magic_swap(cell)
            self.magic_target = None
            self.selected = None
            return
        
        if not self.selected:
            self.selected = cell
        elif self.selected == cell:
            self.selected = None
        elif self.is_adjacent(self.selected, cell):
            r1, c1 = self.selected
            r2, c2 = cell
            
            if self.grid[r1][c1] and self.grid[r1][c1].type == SPECIAL_MAGIC:
                self.handle_magic_swap(cell)
                self.selected = None
                return
            
            self.swap(self.selected, cell)
            matches = self.find_matches()
            if matches:
                self.score += 5
                if self.level:
                    self.moves += 1
                self.process_matches()
            else:
                self.swap(self.selected, cell)
            self.selected = None
        else:
            self.selected = cell
    
    def check_level_completion(self):
        if not self.level:
            return None
        
        if self.level.task_type == 'collect':
            if self.collected_count >= self.level.target_count:
                return 'win'
        else:
            if self.score >= self.level.target_score:
                return 'win'
        
        if self.moves >= self.level.max_moves:
            return 'lose'
        
        return None

def draw_vine_menu():
    levels = []
    for i in range(1, MAX_LEVELS + 1):
        levels.append(Level(i))
    
    vine_points = []
    for i in range(MAX_LEVELS):
        x = SCREEN_WIDTH // 2 + int(100 * (i % 2 == 0)) - int(100 * (i % 2 == 1))
        y = SCREEN_HEIGHT - 50 - i * 30
        vine_points.append((x, y))
    
    while True:
        screen.blit(VINE_IMAGE, (0, 0))
        
        pygame.draw.line(screen, (0, 100, 0), (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30), (SCREEN_WIDTH // 2, 50), 8)
        
        for i in range(MAX_LEVELS - 1):
            x1, y1 = vine_points[i]
            x2, y2 = vine_points[i + 1]
            pygame.draw.line(screen, (0, 150, 50), (SCREEN_WIDTH // 2, y1), (SCREEN_WIDTH // 2, y2), 6)
            pygame.draw.line(screen, (0, 150, 50), (SCREEN_WIDTH // 2, y1), (x1, y1), 4)
        
        font = FONT
        title_font = TITLE_FONT
        
        title_text = title_font.render("开心消消乐", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 20))
        
        for i, (x, y) in enumerate(vine_points):
            level = levels[i]
            if level.unlocked:
                pygame.draw.circle(screen, GOLD, (x, y), 25)
                pygame.draw.circle(screen, WHITE, (x, y), 22)
                pygame.draw.circle(screen, GOLD, (x, y), 18)
                
                text = font.render(str(level.level_num), True, WHITE)
                screen.blit(text, (x - text.get_width() // 2, y - text.get_height() // 2))
                
                if level.task_type == 'collect':
                    target_img = ANIMAL_IMAGES[level.target_animal]
                    small_img = pygame.transform.scale(target_img, (35, 35))
                    screen.blit(small_img, (x + 30, y - 18))
                    
                    num_text = font.render(f"×{level.target_count}", True, GOLD)
                    screen.blit(num_text, (x + 30, y + 18))
                else:
                    score_text = font.render(f"{level.target_score}", True, GOLD)
                    screen.blit(score_text, (x + 30, y - 10))
                    
                    unit_text = font.render("分", True, GOLD)
                    screen.blit(unit_text, (x + 30, y + 10))
            else:
                pygame.draw.circle(screen, (100, 100, 100), (x, y), 25)
                pygame.draw.circle(screen, (70, 70, 70), (x, y), 22)
                
                lock_text = font.render("锁", True, (150, 150, 150))
                screen.blit(lock_text, (x - lock_text.get_width() // 2, y - lock_text.get_height() // 2))
        
        back_button = pygame.Rect(20, SCREEN_HEIGHT - 50, 100, 40)
        pygame.draw.rect(screen, (200, 50, 50), back_button)
        pygame.draw.rect(screen, (255, 100, 100), back_button, 2)
        back_text = font.render("退出", True, WHITE)
        screen.blit(back_text, (back_button.centerx - back_text.get_width() // 2, back_button.centery - back_text.get_height() // 2))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                
                if back_button.collidepoint(pos):
                    pygame.quit()
                    return None
                
                for i, (x, y) in enumerate(vine_points):
                    distance = ((pos[0] - x) ** 2 + (pos[1] - y) ** 2) ** 0.5
                    if distance <= 25 and levels[i].unlocked:
                        return levels[i].level_num
    
    return None

def show_result_screen(result, level_num):
    font = TITLE_FONT
    small_font = FONT
    
    while True:
        screen.fill(BACKGROUND)
        
        if result == 'win':
            title_text = font.render("恭喜过关！", True, GOLD)
            subtitle_text = small_font.render(f"第 {level_num} 关完成", True, WHITE)
        else:
            title_text = font.render("挑战失败", True, (255, 100, 100))
            subtitle_text = small_font.render(f"第 {level_num} 关失败", True, WHITE)
        
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
        screen.blit(subtitle_text, (SCREEN_WIDTH // 2 - subtitle_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
        
        retry_button = pygame.Rect(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 30, 160, 50)
        menu_button = pygame.Rect(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 100, 160, 50)
        
        pygame.draw.rect(screen, (100, 150, 200), retry_button)
        pygame.draw.rect(screen, (150, 100, 100), menu_button)
        
        retry_text = small_font.render("重新挑战", True, WHITE)
        menu_text = small_font.render("返回菜单", True, WHITE)
        
        screen.blit(retry_text, (retry_button.centerx - retry_text.get_width() // 2, retry_button.centery - retry_text.get_height() // 2))
        screen.blit(menu_text, (menu_button.centerx - menu_text.get_width() // 2, menu_button.centery - menu_text.get_height() // 2))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if retry_button.collidepoint(pos):
                    return 'retry'
                elif menu_button.collidepoint(pos):
                    return 'menu'
    
    return None

def main():
    global UNLOCKED_LEVELS
    
    while True:
        selected_level = draw_vine_menu()
        
        if selected_level is None:
            break
        
        level = Level(selected_level)
        game = Game(level)
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    game.handle_click(pygame.mouse.get_pos())
            
            game.draw()
            
            result = game.check_level_completion()
            if result:
                running = False
                if result == 'win':
                    if selected_level >= UNLOCKED_LEVELS and selected_level < MAX_LEVELS:
                        UNLOCKED_LEVELS = selected_level + 1
                action = show_result_screen(result, selected_level)
                if action == 'retry':
                    selected_level = selected_level
                    break
                elif action == 'menu':
                    selected_level = None
                    break
        
        if selected_level is None:
            continue
    
    pygame.quit()

if __name__ == "__main__":
    main()