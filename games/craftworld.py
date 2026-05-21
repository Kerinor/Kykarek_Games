# games/craftworld.py
import pygame
import random
import sys
import math
import json
import os
from datetime import datetime

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 700
FPS = 60
TILE_SIZE = 40
WORLD_WIDTH = 100
WORLD_HEIGHT = 35
GRAVITY = 0.8
JUMP_POWER = -12
DAY_NIGHT_CYCLE = 60000
SAVE_FILE = "craftworld_save.json"

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 50)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)
DARK_RED = (150, 0, 0)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 100)
PINK = (255, 192, 203)
LIGHT_GRAY = (200, 200, 200)
DARK_BROWN = (101, 67, 33)
NETHER_PURPLE = (100, 0, 100)
END_BLACK = (20, 20, 30)
DARK_GRAY = (64, 64, 64)
LIGHT_GREEN = (144, 238, 144)
DARK_PURPLE = (75, 0, 130)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CRAFTWORLD - 2D Minecraft")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ТИПЫ БЛОКОВ ===
class BlockType:
    AIR = 0
    DIRT = 1
    GRASS = 2
    STONE = 3
    WOOD = 4
    LEAVES = 5
    SAND = 6
    WATER = 7
    COBBLESTONE = 8
    BRICK = 9
    GLASS = 10
    TNT = 11
    GOLD_ORE = 12
    DIAMOND_ORE = 13
    CRAFTING_TABLE = 14
    FURNACE = 15
    CHEST = 16
    ICE = 17
    CACTUS = 18
    SUGAR_CANE = 19
    BOOKSHELF = 20
    NETHERITE = 21
    OBSIDIAN = 22
    PORTAL = 23

BLOCKS = {
    BlockType.AIR: {"name": "Воздух", "color": None, "solid": False, "breakable": False},
    BlockType.DIRT: {"name": "Земля", "color": BROWN, "solid": True, "breakable": True, "hardness": 1},
    BlockType.GRASS: {"name": "Трава", "color": GREEN, "solid": True, "breakable": True, "hardness": 1},
    BlockType.STONE: {"name": "Камень", "color": GRAY, "solid": True, "breakable": True, "hardness": 3},
    BlockType.WOOD: {"name": "Древесина", "color": BROWN, "solid": True, "breakable": True, "hardness": 2},
    BlockType.LEAVES: {"name": "Листва", "color": DARK_GREEN, "solid": False, "breakable": True, "hardness": 1},
    BlockType.SAND: {"name": "Песок", "color": YELLOW, "solid": True, "breakable": True, "hardness": 1},
    BlockType.WATER: {"name": "Вода", "color": BLUE, "solid": False, "breakable": False},
    BlockType.COBBLESTONE: {"name": "Булыжник", "color": GRAY, "solid": True, "breakable": True, "hardness": 4},
    BlockType.BRICK: {"name": "Кирпич", "color": DARK_RED, "solid": True, "breakable": True, "hardness": 4},
    BlockType.GLASS: {"name": "Стекло", "color": CYAN, "solid": True, "breakable": True, "hardness": 2},
    BlockType.TNT: {"name": "ТНТ", "color": RED, "solid": True, "breakable": True, "hardness": 2},
    BlockType.GOLD_ORE: {"name": "Золотая руда", "color": GOLD, "solid": True, "breakable": True, "hardness": 5},
    BlockType.DIAMOND_ORE: {"name": "Алмазная руда", "color": CYAN, "solid": True, "breakable": True, "hardness": 6},
    BlockType.CRAFTING_TABLE: {"name": "Верстак", "color": BROWN, "solid": True, "breakable": True, "hardness": 2},
    BlockType.FURNACE: {"name": "Печь", "color": DARK_GRAY, "solid": True, "breakable": True, "hardness": 3},
    BlockType.CHEST: {"name": "Сундук", "color": GOLD, "solid": True, "breakable": True, "hardness": 2},
    BlockType.ICE: {"name": "Лёд", "color": LIGHT_BLUE, "solid": True, "breakable": True, "hardness": 2},
    BlockType.CACTUS: {"name": "Кактус", "color": GREEN, "solid": True, "breakable": True, "hardness": 1},
    BlockType.SUGAR_CANE: {"name": "Тростник", "color": LIGHT_GREEN, "solid": False, "breakable": True, "hardness": 1},
    BlockType.BOOKSHELF: {"name": "Книжная полка", "color": BROWN, "solid": True, "breakable": True, "hardness": 2},
    BlockType.NETHERITE: {"name": "Незерит", "color": PURPLE, "solid": True, "breakable": True, "hardness": 8},
    BlockType.OBSIDIAN: {"name": "Обсидиан", "color": DARK_PURPLE, "solid": True, "breakable": True, "hardness": 10},
    BlockType.PORTAL: {"name": "Портал", "color": PURPLE, "solid": False, "breakable": False},
}

# === ИНСТРУМЕНТЫ ===
class Tool:
    def __init__(self, tool_type, durability, damage):
        self.type = tool_type
        self.durability = durability
        self.max_durability = durability
        self.damage = damage
        
    def use(self):
        self.durability -= 1
        return self.durability <= 0

# === МОБ ===
class Mob:
    def __init__(self, x, y, mob_type):
        self.x = x
        self.y = y
        self.type = mob_type
        self.width = 25
        self.height = 35
        self.vel_y = 0
        self.on_ground = False
        
        if mob_type == "zombie":
            self.health = 30
            self.max_health = 30
            self.damage = 8
            self.speed = 1
            self.color = DARK_GREEN
            self.icon = "🧟"
            self.exp = 10
        elif mob_type == "skeleton":
            self.health = 20
            self.max_health = 20
            self.damage = 6
            self.speed = 1.2
            self.color = GRAY
            self.icon = "💀"
            self.exp = 12
        elif mob_type == "spider":
            self.health = 25
            self.max_health = 25
            self.damage = 7
            self.speed = 1.5
            self.color = BLACK
            self.icon = "🕷️"
            self.exp = 15
        elif mob_type == "creeper":
            self.health = 20
            self.max_health = 20
            self.damage = 15
            self.speed = 0.8
            self.color = GREEN
            self.icon = "💚"
            self.exp = 20
            
        self.attack_cooldown = 0
        
    def update(self, player, world):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        if abs(self.x - player.x) < 200:
            if self.x < player.x:
                self.x += self.speed
            else:
                self.x -= self.speed
                
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        self.on_ground = False
        for tile_y in range(max(0, int(self.y // TILE_SIZE) - 2), min(WORLD_HEIGHT, int((self.y + self.height) // TILE_SIZE) + 2)):
            for tile_x in range(max(0, int(self.x // TILE_SIZE) - 2), min(WORLD_WIDTH, int((self.x + self.width) // TILE_SIZE) + 2)):
                block = world.get_block(tile_x, tile_y)
                if block != BlockType.AIR and BLOCKS[block]["solid"]:
                    rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    mob_rect = pygame.Rect(self.x, self.y, self.width, self.height)
                    
                    if mob_rect.colliderect(rect):
                        if self.vel_y > 0:
                            self.y = rect.top - self.height
                            self.vel_y = 0
                            self.on_ground = True
                        elif self.vel_y < 0:
                            self.y = rect.bottom
                            self.vel_y = 0
                            
        if abs(self.x - player.x) < 30 and abs(self.y - player.y) < 40 and self.attack_cooldown == 0:
            player.health -= self.damage
            self.attack_cooldown = 60
            
    def draw(self, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        
        pygame.draw.rect(screen, self.color, (screen_x, screen_y, self.width, self.height))
        pygame.draw.circle(screen, RED, (screen_x + 7, screen_y + 10), 3)
        pygame.draw.circle(screen, RED, (screen_x + 18, screen_y + 10), 3)
        
        bar_width = 30
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x, screen_y - 8, bar_width, 4))
        pygame.draw.rect(screen, GREEN, (screen_x, screen_y - 8, bar_width * hp_ratio, 4))

# === ИГРОК ===
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.health = 100
        self.max_health = 100
        self.hunger = 100
        self.exp = 0
        self.level = 1
        self.inventory = {block: 0 for block in range(1, 24)}
        self.selected_slot = 0
        self.attack_cooldown = 0
        self.invincible_timer = 0
        self.tool = Tool("pickaxe", 100, 10)
        self.current_dimension = "overworld"
        
        self.inventory[BlockType.WOOD] = 10
        self.inventory[BlockType.DIRT] = 20
        self.inventory[BlockType.STONE] = 5
        
    def move(self, dx):
        self.vel_x = dx * 5
        
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            
    def update(self, world):
        self.vel_y += GRAVITY
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.on_ground = False
        for tile_y in range(max(0, int(self.y // TILE_SIZE) - 2), min(WORLD_HEIGHT, int((self.y + self.height) // TILE_SIZE) + 2)):
            for tile_x in range(max(0, int(self.x // TILE_SIZE) - 2), min(WORLD_WIDTH, int((self.x + self.width) // TILE_SIZE) + 2)):
                block = world.get_block(tile_x, tile_y)
                if block != BlockType.AIR and BLOCKS[block]["solid"]:
                    rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    player_rect = pygame.Rect(self.x, self.y, self.width, self.height)
                    
                    if player_rect.colliderect(rect):
                        if self.vel_x > 0:
                            self.x = rect.left - self.width
                        elif self.vel_x < 0:
                            self.x = rect.right
                        if self.vel_y > 0:
                            self.y = rect.top - self.height
                            self.vel_y = 0
                            self.on_ground = True
                        elif self.vel_y < 0:
                            self.y = rect.bottom
                            self.vel_y = 0
                            
        self.x = max(0, min(self.x, WORLD_WIDTH * TILE_SIZE - self.width))
        self.y = max(0, min(self.y, WORLD_HEIGHT * TILE_SIZE - self.height))
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
    def mine_block(self, world, mouse_x, mouse_y, camera_x, camera_y):
        world_x = mouse_x + camera_x
        world_y = mouse_y + camera_y
        tile_x = int(world_x // TILE_SIZE)
        tile_y = int(world_y // TILE_SIZE)
        
        if 0 <= tile_x < WORLD_WIDTH and 0 <= tile_y < WORLD_HEIGHT:
            block = world.get_block(tile_x, tile_y)
            if block != BlockType.AIR and BLOCKS[block]["breakable"] and self.attack_cooldown == 0:
                player_center_x = self.x + self.width // 2
                player_center_y = self.y + self.height // 2
                block_center_x = tile_x * TILE_SIZE + TILE_SIZE // 2
                block_center_y = tile_y * TILE_SIZE + TILE_SIZE // 2
                dist = math.hypot(player_center_x - block_center_x, player_center_y - block_center_y)
                
                if dist < 100:
                    self.inventory[block] += 1
                    world.set_block(tile_x, tile_y, BlockType.AIR)
                    self.attack_cooldown = 20
                    self.tool.use()
                    return True
        return False
        
    def place_block(self, world, mouse_x, mouse_y, camera_x, camera_y):
        world_x = mouse_x + camera_x
        world_y = mouse_y + camera_y
        tile_x = int(world_x // TILE_SIZE)
        tile_y = int(world_y // TILE_SIZE)
        
        if 0 <= tile_x < WORLD_WIDTH and 0 <= tile_y < WORLD_HEIGHT:
            if world.get_block(tile_x, tile_y) == BlockType.AIR:
                player_center_x = self.x + self.width // 2
                player_center_y = self.y + self.height // 2
                block_center_x = tile_x * TILE_SIZE + TILE_SIZE // 2
                block_center_y = tile_y * TILE_SIZE + TILE_SIZE // 2
                dist = math.hypot(player_center_x - block_center_x, player_center_y - block_center_y)
                
                if dist < 150:
                    selected_block = self.selected_slot + 1
                    if self.inventory.get(selected_block, 0) > 0:
                        self.inventory[selected_block] -= 1
                        world.set_block(tile_x, tile_y, selected_block)
                        return True
        return False
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.level * 100:
            self.level += 1
            self.exp = 0
            self.max_health += 10
            self.health = self.max_health
            
    def draw(self, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        
        pygame.draw.rect(screen, BLUE, (screen_x, screen_y, self.width, self.height))
        pygame.draw.circle(screen, (255, 200, 150), (screen_x + self.width//2, screen_y - 10), 15)
        pygame.draw.circle(screen, WHITE, (screen_x + 10, screen_y - 12), 4)
        pygame.draw.circle(screen, WHITE, (screen_x + 20, screen_y - 12), 4)
        pygame.draw.circle(screen, BLACK, (screen_x + 10, screen_y - 12), 2)
        pygame.draw.circle(screen, BLACK, (screen_x + 20, screen_y - 12), 2)
        
        bar_width = 50
        hp_ratio = self.health / self.max_health
        hunger_ratio = self.hunger / 100
        pygame.draw.rect(screen, RED, (screen_x, screen_y - 20, bar_width, 5))
        pygame.draw.rect(screen, GREEN, (screen_x, screen_y - 20, bar_width * hp_ratio, 5))
        pygame.draw.rect(screen, YELLOW, (screen_x, screen_y - 13, bar_width, 5))
        pygame.draw.rect(screen, GOLD, (screen_x, screen_y - 13, bar_width * hunger_ratio, 5))

# === МИР ===
class World:
    def __init__(self):
        self.blocks = [[BlockType.AIR for _ in range(WORLD_HEIGHT)] for _ in range(WORLD_WIDTH)]
        self.mobs = []
        self.generate()
        
    def generate(self):
        for x in range(WORLD_WIDTH):
            if x < 30:
                ground_height = 20
            elif x < 60:
                ground_height = 22
            else:
                ground_height = 18
                
            for y in range(WORLD_HEIGHT):
                if y > ground_height:
                    self.blocks[x][y] = BlockType.DIRT
                elif y == ground_height:
                    self.blocks[x][y] = BlockType.GRASS
                elif y > ground_height + 5:
                    self.blocks[x][y] = BlockType.STONE
                    
            if x % 8 == 3 and ground_height > 5:
                tree_height = random.randint(3, 5)
                for i in range(tree_height):
                    if ground_height - i - 1 >= 0:
                        self.blocks[x][ground_height - i - 1] = BlockType.WOOD
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        if abs(dx) + abs(dy) <= 3:
                            tx = x + dx
                            ty = ground_height - tree_height - 1 + dy
                            if 0 <= tx < WORLD_WIDTH and 0 <= ty < WORLD_HEIGHT:
                                if self.blocks[tx][ty] == BlockType.AIR:
                                    self.blocks[tx][ty] = BlockType.LEAVES
                                    
            if 20 < x < 30 and ground_height < 22:
                self.blocks[x][ground_height] = BlockType.SAND
                
        for _ in range(10):
            cave_x = random.randint(10, 90)
            cave_y = random.randint(15, 25)
            for dx in range(-3, 4):
                for dy in range(-2, 3):
                    if abs(dx) + abs(dy) <= 4:
                        tx = cave_x + dx
                        ty = cave_y + dy
                        if 0 <= tx < WORLD_WIDTH and 0 <= ty < WORLD_HEIGHT:
                            self.blocks[tx][ty] = BlockType.AIR
                            
        for _ in range(20):
            ore_x = random.randint(5, 95)
            ore_y = random.randint(20, 28)
            if self.blocks[ore_x][ore_y] == BlockType.STONE:
                self.blocks[ore_x][ore_y] = BlockType.GOLD_ORE
                
        for _ in range(5):
            ore_x = random.randint(5, 95)
            ore_y = random.randint(22, 28)
            if self.blocks[ore_x][ore_y] == BlockType.STONE:
                self.blocks[ore_x][ore_y] = BlockType.DIAMOND_ORE
                
        for _ in range(10):
            x = random.randint(20, 80) * TILE_SIZE
            y = random.randint(10, 25) * TILE_SIZE
            mob_type = random.choice(["zombie", "skeleton", "spider", "creeper"])
            self.mobs.append(Mob(x, y, mob_type))
            
    def save(self, filename):
        data = {
            "blocks": [[self.blocks[x][y] for y in range(WORLD_HEIGHT)] for x in range(WORLD_WIDTH)],
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        with open(filename, 'w') as f:
            json.dump(data, f)
            
    def load(self, filename):
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data = json.load(f)
            for x in range(WORLD_WIDTH):
                for y in range(WORLD_HEIGHT):
                    self.blocks[x][y] = data["blocks"][x][y]
            return True
        return False
        
    def get_block(self, x, y):
        if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT:
            return self.blocks[x][y]
        return BlockType.AIR
        
    def set_block(self, x, y, block_type):
        if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT:
            self.blocks[x][y] = block_type
            
    def draw(self, camera_x, camera_y):
        start_x = max(0, int(camera_x // TILE_SIZE))
        end_x = min(WORLD_WIDTH, int((camera_x + WIDTH) // TILE_SIZE) + 2)
        start_y = max(0, int(camera_y // TILE_SIZE))
        end_y = min(WORLD_HEIGHT, int((camera_y + HEIGHT) // TILE_SIZE) + 2)
        
        for x in range(start_x, end_x):
            for y in range(start_y, end_y):
                block = self.blocks[x][y]
                if block != BlockType.AIR:
                    color = BLOCKS[block]["color"]
                    screen_x = int(x * TILE_SIZE - camera_x)
                    screen_y = int(y * TILE_SIZE - camera_y)
                    pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE - 1, TILE_SIZE - 1))
                    
                    if block == BlockType.GRASS:
                        pygame.draw.rect(screen, DARK_GREEN, (screen_x, screen_y, TILE_SIZE - 1, 5))
                    elif block == BlockType.WOOD:
                        pygame.draw.line(screen, DARK_BROWN, (screen_x + 10, screen_y), (screen_x + 10, screen_y + TILE_SIZE), 2)
                        pygame.draw.line(screen, DARK_BROWN, (screen_x + 20, screen_y), (screen_x + 20, screen_y + TILE_SIZE), 2)
                    elif block == BlockType.COBBLESTONE:
                        for i in range(0, TILE_SIZE, 10):
                            pygame.draw.line(screen, DARK_GRAY, (screen_x + i, screen_y), (screen_x + i, screen_y + TILE_SIZE), 1)
                    elif block == BlockType.GOLD_ORE:
                        pygame.draw.circle(screen, GOLD, (screen_x + 15, screen_y + 15), 5)
                        pygame.draw.circle(screen, GOLD, (screen_x + 25, screen_y + 25), 3)
                    elif block == BlockType.DIAMOND_ORE:
                        pygame.draw.circle(screen, CYAN, (screen_x + 20, screen_y + 20), 4)
                    elif block == BlockType.PORTAL:
                        pygame.draw.circle(screen, PURPLE, (screen_x + 20, screen_y + 20), 10)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.show_inventory = False
        self.show_crafting = False
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, camera_x, day_time):
        # === ПАНЕЛЬ ИНВЕНТАРЯ ВВЕРХУ ===
        y_offset = 10
        pygame.draw.rect(screen, (50, 50, 50), (0, y_offset, WIDTH, 50))
        
        inv_width = 9 * 55 - 10
        start_x = (WIDTH - inv_width) // 2
        
        for i in range(9):
            x = start_x + i * 55
            color = GOLD if i == player.selected_slot else GRAY
            pygame.draw.rect(screen, (30, 30, 30), (x, y_offset + 5, 48, 40))
            pygame.draw.rect(screen, color, (x, y_offset + 5, 48, 40), 2)
            
            block_type = i + 1
            if player.inventory.get(block_type, 0) > 0:
                if BLOCKS[block_type]["color"]:
                    pygame.draw.rect(screen, BLOCKS[block_type]["color"], (x + 4, y_offset + 9, 40, 32))
                count_text = small_font.render(str(player.inventory[block_type]), True, WHITE)
                screen.blit(count_text, (x + 32, y_offset + 38))
                
        # === ЗДОРОВЬЕ И ГОЛОД ===
        for i in range(10):
            heart_x = WIDTH - 200 + i * 20
            food_x = WIDTH - 200 + i * 20
            if i < player.health // 10:
                pygame.draw.circle(screen, RED, (heart_x, 70), 8)
            if i < player.hunger // 10:
                pygame.draw.circle(screen, GOLD, (food_x, 95), 8)
                
        # === ВРЕМЯ СУТОК ===
        time_text = small_font.render("🌞" if day_time < DAY_NIGHT_CYCLE // 2 else "🌙", True, WHITE)
        screen.blit(time_text, (WIDTH - 50, 70))
        
        # === УРОВЕНЬ ===
        level_text = small_font.render(f"Lv.{player.level}", True, GOLD)
        screen.blit(level_text, (WIDTH - 100, 70))
        
        # === ПРОЧНОСТЬ ИНСТРУМЕНТА ===
        durability_ratio = player.tool.durability / player.tool.max_durability
        pygame.draw.rect(screen, GRAY, (WIDTH - 150, 90, 100, 5))
        pygame.draw.rect(screen, GREEN, (WIDTH - 150, 90, 100 * durability_ratio, 5))
        
        # === СООБЩЕНИЕ ===
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 50))
            self.message_timer -= 1
            
        # === УПРАВЛЕНИЕ ===
        controls = small_font.render("WASD - движение | ПРОБЕЛ - прыжок | ЛКМ - добыть | ПКМ - поставить | E - инвентарь", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 25))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    world = World()
    player = Player(WIDTH//2, 200)
    ui = UI()
    
    camera_x = 0
    camera_y = 0
    day_time = 0
    
    running = True
    game_over = False
    
    while running:
        dt = clock_tick.tick(FPS)
        
        day_time += dt
        if day_time >= DAY_NIGHT_CYCLE:
            day_time = 0
            
        if day_time < DAY_NIGHT_CYCLE // 2:
            screen.fill(LIGHT_BLUE)
        else:
            screen.fill(DARK_BLUE)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_SPACE:
                    player.jump()
                elif event.key == pygame.K_e:
                    ui.show_inventory = not ui.show_inventory
                    ui.show_crafting = False
                elif event.key == pygame.K_c:
                    ui.show_crafting = not ui.show_crafting
                    ui.show_inventory = False
                elif event.key == pygame.K_f:
                    world.save(SAVE_FILE)
                    ui.show_message("Мир сохранён!", GREEN)
                elif event.key == pygame.K_ESCAPE:
                    ui.show_inventory = False
                    ui.show_crafting = False
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    player.selected_slot = event.key - pygame.K_1
                    
            if event.type == pygame.MOUSEBUTTONDOWN and not ui.show_inventory and not ui.show_crafting:
                if event.button == 1:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if player.mine_block(world, mouse_x, mouse_y, camera_x, camera_y):
                        ui.show_message("Блок добыт!", GREEN)
                elif event.button == 3:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if player.place_block(world, mouse_x, mouse_y, camera_x, camera_y):
                        ui.show_message("Блок поставлен!", GREEN)
                        
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        player.move(dx)
        
        player.update(world)
        
        for mob in world.mobs[:]:
            mob.update(player, world)
            if mob.health <= 0:
                world.mobs.remove(mob)
                player.add_exp(mob.exp)
                ui.show_message(f"+{mob.exp} XP", YELLOW)
                
        # Камера - следим за игроком
        camera_x = player.x + player.width//2 - WIDTH//2
        camera_x = max(0, min(camera_x, WORLD_WIDTH * TILE_SIZE - WIDTH))
        camera_y = player.y + player.height//2 - HEIGHT//2 + 50
        camera_y = max(0, min(camera_y, WORLD_HEIGHT * TILE_SIZE - HEIGHT))
        
        world.draw(camera_x, camera_y)
        
        for mob in world.mobs:
            mob.draw(camera_x, camera_y)
            
        player.draw(camera_x, camera_y)
        ui.draw(player, camera_x, day_time)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = title_font.render("GAME OVER!", True, RED)
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 50))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_ESCAPE:
                        return
            continue
            
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()