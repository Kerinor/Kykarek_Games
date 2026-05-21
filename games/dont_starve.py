# games/dont_starve.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1400, 800
FPS = 60
TILE_SIZE = 40
WORLD_WIDTH = 150
WORLD_HEIGHT = 150
GRAVITY = 0.8
JUMP_POWER = -12
PLAYER_SPEED = 5
DAY_NIGHT_CYCLE = 480000
SANITY_DRAIN_NIGHT = 0.05
SANITY_GAIN_DAY = 0.03
HUNGER_DRAIN = 0.008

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
DARK_RED = (150, 0, 0)
GOLD = (255, 215, 0)
DARK_GRAY = (64, 64, 64)
LIGHT_BLUE = (173, 216, 230)
NIGHT_BLUE = (25, 25, 50)
PINK = (255, 192, 203)
LIME = (50, 205, 50)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DON'T STARVE - Не голодай!")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 16)
huge_font = pygame.font.SysFont("Arial", 72)

# === ТИПЫ РЕСУРСОВ ===
class ResourceType:
    GRASS = "grass"
    TWIGS = "twigs"
    WOOD = "wood"
    STONE = "stone"
    GOLD = "gold"
    FLINT = "flint"
    BERRIES = "berries"
    CARROTS = "carrots"
    MEAT = "meat"
    MANURE = "manure"
    SILK = "silk"

RESOURCES = {
    ResourceType.GRASS: {"name": "Трава", "color": GREEN, "food": 0, "health": 0},
    ResourceType.TWIGS: {"name": "Прутья", "color": BROWN, "food": 0, "health": 0},
    ResourceType.WOOD: {"name": "Древесина", "color": BROWN, "food": 0, "health": 0},
    ResourceType.STONE: {"name": "Камень", "color": GRAY, "food": 0, "health": 0},
    ResourceType.GOLD: {"name": "Золото", "color": GOLD, "food": 0, "health": 0},
    ResourceType.FLINT: {"name": "Кремень", "color": DARK_GRAY, "food": 0, "health": 0},
    ResourceType.BERRIES: {"name": "Ягоды", "color": RED, "food": 10, "health": 5},
    ResourceType.CARROTS: {"name": "Морковь", "color": ORANGE, "food": 15, "health": 8},
    ResourceType.MEAT: {"name": "Мясо", "color": DARK_RED, "food": 25, "health": 10},
    ResourceType.MANURE: {"name": "Навоз", "color": BROWN, "food": 0, "health": -5},
    ResourceType.SILK: {"name": "Паутина", "color": WHITE, "food": 0, "health": 0},
}

# === ТИПЫ ПРЕДМЕТОВ ===
ITEMS = {
    "axe": {"name": "Топор", "damage": 15, "durability": 100, "type": "weapon"},
    "pickaxe": {"name": "Кирка", "damage": 12, "durability": 100, "type": "weapon"},
    "spear": {"name": "Копьё", "damage": 20, "durability": 150, "type": "weapon"},
    "log_suit": {"name": "Доспех", "defense": 80, "durability": 200, "type": "armor"},
    "campfire": {"name": "Костер", "fuel": 180, "type": "placeable"},
    "torch": {"name": "Факел", "fuel": 60, "type": "tool"},
}

# === ВРАГИ ===
class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.width = 30
        self.height = 30
        
        if enemy_type == "spider":
            self.health = 100
            self.max_health = 100
            self.damage = 10
            self.speed = 1.5
            self.color = BLACK
            self.exp = 20
            self.drops = {ResourceType.MEAT: 1, ResourceType.SILK: 1}
        elif enemy_type == "pigman":
            self.health = 150
            self.max_health = 150
            self.damage = 15
            self.speed = 1.2
            self.color = PINK
            self.exp = 30
            self.drops = {ResourceType.MEAT: 2, ResourceType.MANURE: 1}
        elif enemy_type == "hound":
            self.health = 120
            self.max_health = 120
            self.damage = 12
            self.speed = 1.8
            self.color = DARK_GRAY
            self.exp = 25
            self.drops = {ResourceType.MEAT: 1, ResourceType.FLINT: 1}
            
        self.target = None
        self.attack_cooldown = 0
        self.vel_y = 0
        self.on_ground = False
        
    def update(self, player, world):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        if self.target:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            
            if dist > 30:
                if dist > 0:
                    self.x += self.speed * dx / dist
                    self.y += self.speed * dy / dist
            elif self.attack_cooldown == 0:
                player.take_damage(self.damage)
                self.attack_cooldown = 60
                
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        ground_y = self.find_ground_level(world)
        if self.y + self.height >= ground_y:
            self.y = ground_y - self.height
            self.vel_y = 0
            self.on_ground = True
            
    def find_ground_level(self, world):
        tile_x = int(self.x // TILE_SIZE)
        for tile_y in range(WORLD_HEIGHT):
            if world.get_tile(tile_x, tile_y) != 0:
                return tile_y * TILE_SIZE
        return WORLD_HEIGHT * TILE_SIZE
                            
    def draw(self, camera_x, camera_y):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        
        if (screen_x < -50 or screen_x > WIDTH + 50 or 
            screen_y < -50 or screen_y > HEIGHT + 50):
            return
        
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height, self.width, self.height))
        pygame.draw.circle(screen, RED, (screen_x - 8, screen_y - 25), 3)
        pygame.draw.circle(screen, RED, (screen_x + 8, screen_y - 25), 3)
        
        bar_width = 40
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - 20, screen_y - 35, bar_width, 4))
        pygame.draw.rect(screen, GREEN, (screen_x - 20, screen_y - 35, bar_width * hp_ratio, 4))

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
        self.facing_right = True
        
        self.health = 150
        self.max_health = 150
        self.hunger = 150
        self.max_hunger = 150
        self.sanity = 150
        self.max_sanity = 150
        
        self.inventory = {res: 0 for res in RESOURCES}
        self.items = {item: 0 for item in ITEMS}
        self.equipped_weapon = None
        self.equipped_armor = None
        
        self.exp = 0
        self.level = 1
        self.exp_to_next = 100
        self.day = 1
        self.kills = 0
        
        # Начальные ресурсы
        self.inventory[ResourceType.GRASS] = 10
        self.inventory[ResourceType.TWIGS] = 10
        self.inventory[ResourceType.WOOD] = 5
        self.inventory[ResourceType.BERRIES] = 5
        self.inventory[ResourceType.FLINT] = 2
        
        self.attack_cooldown = 0
        self.invincible_timer = 0
        self.campfire_active = False
        self.campfire_timer = 0
        self.campfire_x = 0
        self.campfire_y = 0
        
    def move(self, dx):
        """Установка скорости движения"""
        self.vel_x = dx * PLAYER_SPEED
        if dx != 0:
            self.facing_right = dx > 0
        
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            self.on_ground = False
            
    def update(self, world, day_time):
        # Применяем гравитацию
        self.vel_y += GRAVITY
        
        # Движение по X с плавными коллизиями
        new_x = self.x + self.vel_x
        
        # Проверяем коллизии по X
        if self.vel_x != 0:
            # Создаем прямоугольник для новой позиции
            player_rect = pygame.Rect(new_x, self.y, self.width, self.height)
            
            # Проверяем только ближайшие тайлы
            left_tile = int(player_rect.left // TILE_SIZE)
            right_tile = int(player_rect.right // TILE_SIZE)
            top_tile = int(player_rect.top // TILE_SIZE)
            bottom_tile = int(player_rect.bottom // TILE_SIZE)
            
            collision_x = False
            for tile_y in range(top_tile, bottom_tile + 1):
                for tile_x in range(left_tile, right_tile + 1):
                    if world.get_tile(tile_x, tile_y) != 0:
                        tile_rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        if player_rect.colliderect(tile_rect):
                            if self.vel_x > 0:  # Движение вправо
                                new_x = tile_rect.left - self.width
                            else:  # Движение влево
                                new_x = tile_rect.right
                            self.vel_x = 0
                            collision_x = True
                            break
                if collision_x:
                    break
                    
            self.x = new_x
        
        # Движение по Y с плавными коллизиями
        new_y = self.y + self.vel_y
        
        # Проверяем коллизии по Y
        player_rect = pygame.Rect(self.x, new_y, self.width, self.height)
        
        left_tile = int(player_rect.left // TILE_SIZE)
        right_tile = int(player_rect.right // TILE_SIZE)
        top_tile = int(player_rect.top // TILE_SIZE)
        bottom_tile = int(player_rect.bottom // TILE_SIZE)
        
        self.on_ground = False
        collision_y = False
        for tile_y in range(top_tile, bottom_tile + 1):
            for tile_x in range(left_tile, right_tile + 1):
                if world.get_tile(tile_x, tile_y) != 0:
                    tile_rect = pygame.Rect(tile_x * TILE_SIZE, tile_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if player_rect.colliderect(tile_rect):
                        if self.vel_y > 0:  # Падение
                            new_y = tile_rect.top - self.height
                            self.vel_y = 0
                            self.on_ground = True
                        elif self.vel_y < 0:  # Прыжок
                            new_y = tile_rect.bottom
                            self.vel_y = 0
                        collision_y = True
                        break
            if collision_y:
                break
                
        self.y = new_y
        
        # Ограничения мира
        self.x = max(0, min(self.x, WORLD_WIDTH * TILE_SIZE - self.width))
        self.y = max(0, min(self.y, WORLD_HEIGHT * TILE_SIZE - self.height))
        
        # Голод
        self.hunger -= HUNGER_DRAIN
        if self.hunger <= 0:
            self.hunger = 0
            if random.random() < 0.02:
                self.take_damage(1)
            
        # Рассудок
        if day_time > DAY_NIGHT_CYCLE // 2:
            self.sanity -= SANITY_DRAIN_NIGHT
        else:
            self.sanity += SANITY_GAIN_DAY
        self.sanity = max(0, min(self.max_sanity, self.sanity))
        
        # Костер
        if self.campfire_active:
            self.campfire_timer -= 1
            dist_to_fire = math.hypot(self.x - self.campfire_x, self.y - self.campfire_y)
            if dist_to_fire < 100:
                self.sanity = min(self.max_sanity, self.sanity + 0.1)
            
            if self.campfire_timer <= 0:
                self.campfire_active = False
                
        # Кулдауны
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            if self.equipped_armor and self.equipped_armor in ITEMS:
                defense = ITEMS[self.equipped_armor].get("defense", 0)
                damage = damage * (1 - defense / 100)
            
            self.health -= int(damage)
            self.invincible_timer = 30
            return self.health <= 0
        return False
        
    def attack(self):
        if self.attack_cooldown <= 0:
            weapon = self.equipped_weapon
            damage = 10
            
            if weapon and weapon in ITEMS:
                damage = ITEMS[weapon].get("damage", 10)
            
            attack_range = 50
            attack_x = self.x + (30 if self.facing_right else -30)
            attack_y = self.y
            
            self.attack_cooldown = 30
            return {"damage": damage, "x": attack_x, "y": attack_y, "range": attack_range}
        return None
        
    def eat(self):
        best_food = None
        best_value = 0
        
        for res, amount in self.inventory.items():
            if amount > 0 and RESOURCES[res]["food"] > 0:
                if RESOURCES[res]["food"] > best_value:
                    best_food = res
                    best_value = RESOURCES[res]["food"]
        
        if best_food:
            self.hunger = min(self.max_hunger, self.hunger + RESOURCES[best_food]["food"])
            self.health = min(self.max_health, self.health + RESOURCES[best_food]["health"])
            self.inventory[best_food] -= 1
            return best_food
        return None
        
    def gather_nearby(self, world):
        for res in world.resources[:]:
            dist = math.hypot(self.x - res[0], self.y - res[1])
            if dist < 60:
                self.add_resource(res[2], 1)
                world.resources.remove(res)
                return res[2]
        return None
        
    def add_resource(self, resource_type, amount):
        if resource_type in self.inventory:
            self.inventory[resource_type] += amount
        
    def add_exp(self, amount):
        self.exp += amount
        while self.exp >= self.exp_to_next:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.2)
        self.max_health += 20
        self.health = self.max_health
        self.max_hunger += 20
        self.hunger = self.max_hunger
        self.max_sanity += 20
        self.sanity = self.max_sanity
        
    def equip_item(self, item_name):
        if item_name in self.items and self.items[item_name] > 0:
            item_type = ITEMS[item_name].get("type")
            if item_type == "weapon":
                self.equipped_weapon = item_name
                return True
            elif item_type == "armor":
                self.equipped_armor = item_name
                return True
        return False
        
    def use_item(self, item_name):
        if item_name == "campfire" and self.items.get(item_name, 0) > 0:
            self.campfire_active = True
            self.campfire_timer = ITEMS[item_name]["fuel"] * 60
            self.campfire_x = self.x
            self.campfire_y = self.y
            self.items[item_name] -= 1
            return True
        return False
        
    def draw(self, camera_x, camera_y, day_time):
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)
        
        # Тело
        pygame.draw.rect(screen, (200, 150, 100), (screen_x - 15, screen_y - 30, 30, 40))
        # Голова
        pygame.draw.circle(screen, (255, 200, 150), (screen_x, screen_y - 35), 12)
        
        # Глаза
        eye_color = WHITE if day_time <= DAY_NIGHT_CYCLE // 2 else RED
        if self.facing_right:
            pygame.draw.circle(screen, eye_color, (screen_x + 3, screen_y - 38), 3)
            pygame.draw.circle(screen, eye_color, (screen_x + 8, screen_y - 38), 3)
        else:
            pygame.draw.circle(screen, eye_color, (screen_x - 3, screen_y - 38), 3)
            pygame.draw.circle(screen, eye_color, (screen_x - 8, screen_y - 38), 3)
        
        # Оружие
        if self.equipped_weapon:
            if self.facing_right:
                pygame.draw.line(screen, GRAY, (screen_x + 15, screen_y - 25), (screen_x + 30, screen_y - 35), 4)
            else:
                pygame.draw.line(screen, GRAY, (screen_x - 15, screen_y - 25), (screen_x - 30, screen_y - 35), 4)
                
        # Броня
        if self.equipped_armor == "log_suit":
            pygame.draw.rect(screen, BROWN, (screen_x - 18, screen_y - 25, 36, 25))
            
        # Костер
        if self.campfire_active:
            fire_screen_x = int(self.campfire_x - camera_x)
            fire_screen_y = int(self.campfire_y - camera_y)
            pygame.draw.circle(screen, ORANGE, (fire_screen_x, fire_screen_y), 15)
            pygame.draw.circle(screen, YELLOW, (fire_screen_x, fire_screen_y), 10)
            
        # Полоски статуса
        bar_width = 50
        hp_ratio = max(0, self.health / self.max_health)
        hunger_ratio = max(0, self.hunger / self.max_hunger)
        sanity_ratio = max(0, self.sanity / self.max_sanity)
        
        # HP
        pygame.draw.rect(screen, RED, (screen_x - 25, screen_y - 55, bar_width, 6))
        pygame.draw.rect(screen, GREEN, (screen_x - 25, screen_y - 55, bar_width * hp_ratio, 6))
        # Голод
        pygame.draw.rect(screen, (100, 100, 100), (screen_x - 25, screen_y - 47, bar_width, 6))
        pygame.draw.rect(screen, ORANGE, (screen_x - 25, screen_y - 47, bar_width * hunger_ratio, 6))
        # Рассудок
        pygame.draw.rect(screen, (50, 50, 150), (screen_x - 25, screen_y - 39, bar_width, 6))
        pygame.draw.rect(screen, CYAN, (screen_x - 25, screen_y - 39, bar_width * sanity_ratio, 6))

# === МИР ===
class World:
    def __init__(self):
        self.tiles = [[0 for _ in range(WORLD_HEIGHT)] for _ in range(WORLD_WIDTH)]
        self.resources = []
        self.enemies = []
        self.generate()
        
    def generate(self):
        # Генерация более плавного ландшафта
        for x in range(WORLD_WIDTH):
            # Используем более плавную функцию для генерации
            height = 30 + int(8 * math.sin(x / 30)) + int(4 * math.sin(x / 15))
            height = max(15, min(height, WORLD_HEIGHT - 10))
                
            for y in range(WORLD_HEIGHT):
                if y > height:
                    self.tiles[x][y] = 2  # Земля
                elif y == height:
                    self.tiles[x][y] = 1  # Трава
                    
        # Деревья (реже, чтобы не создавать препятствий)
        for x in range(10, WORLD_WIDTH - 10, 12):
            for y in range(WORLD_HEIGHT):
                if self.tiles[x][y] == 1:
                    for i in range(3):
                        if y - i - 1 >= 0:
                            self.tiles[x][y - i - 1] = 4
                    break
                        
        # Ресурсы
        for _ in range(400):  # Больше ресурсов
            x = random.randint(5, WORLD_WIDTH - 5)
            for y in range(WORLD_HEIGHT):
                if self.tiles[x][y] == 1:
                    res_y = y - random.randint(1, 3)
                    if res_y > 0:
                        res_type = random.choice([
                            ResourceType.GRASS, ResourceType.TWIGS, ResourceType.BERRIES,
                            ResourceType.CARROTS, ResourceType.FLINT, ResourceType.STONE
                        ])
                        self.resources.append((x * TILE_SIZE + random.randint(5, 35), 
                                              res_y * TILE_SIZE + random.randint(5, 35), res_type))
                    break
            
        # Враги (меньше и дальше от спавна)
        for _ in range(15):
            x = random.randint(20, WORLD_WIDTH - 20)
            for y in range(WORLD_HEIGHT):
                if self.tiles[x][y] == 1:
                    enemy_type = random.choice(["spider", "pigman", "hound"])
                    self.enemies.append(Enemy(x * TILE_SIZE + TILE_SIZE//2, y * TILE_SIZE - 30, enemy_type))
                    break
            
    def get_tile(self, x, y):
        if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT:
            return self.tiles[x][y]
        return 0
        
    def draw(self, camera_x, camera_y):
        start_x = max(0, int(camera_x // TILE_SIZE))
        end_x = min(WORLD_WIDTH, int((camera_x + WIDTH) // TILE_SIZE) + 2)
        start_y = max(0, int(camera_y // TILE_SIZE))
        end_y = min(WORLD_HEIGHT, int((camera_y + HEIGHT) // TILE_SIZE) + 2)
        
        colors = {
            1: GREEN,
            2: BROWN,
            3: GRAY,
            4: (101, 67, 33)
        }
        
        for x in range(start_x, end_x):
            for y in range(start_y, end_y):
                tile = self.tiles[x][y]
                if tile != 0 and tile in colors:
                    color = colors[tile]
                    screen_x = int(x * TILE_SIZE - camera_x)
                    screen_y = int(y * TILE_SIZE - camera_y)
                    pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                    # Добавляем сетку для визуальной обратной связи
                    if tile == 1:  # Только для травы
                        pygame.draw.rect(screen, (0, 100, 0), (screen_x, screen_y, TILE_SIZE, TILE_SIZE), 1)
                    
        # Ресурсы
        for res in self.resources:
            screen_x = int(res[0] - camera_x)
            screen_y = int(res[1] - camera_y)
            if 0 <= screen_x <= WIDTH and 0 <= screen_y <= HEIGHT:
                color = RESOURCES[res[2]]["color"]
                pygame.draw.circle(screen, color, (screen_x, screen_y), 8)
                # Подпись ресурса
                name = RESOURCES[res[2]]["name"][0]
                text = small_font.render(name, True, WHITE)
                screen.blit(text, (screen_x - 4, screen_y - 6))

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.message_color = YELLOW
        self.show_inventory = False
        self.show_crafting = False
        self.crafting_recipes = {
            "axe": {ResourceType.TWIGS: 2, ResourceType.FLINT: 1, ResourceType.WOOD: 2},
            "pickaxe": {ResourceType.TWIGS: 2, ResourceType.FLINT: 2, ResourceType.WOOD: 2},
            "spear": {ResourceType.TWIGS: 3, ResourceType.FLINT: 2, ResourceType.WOOD: 3},
            "log_suit": {ResourceType.WOOD: 8, ResourceType.GRASS: 4},
            "campfire": {ResourceType.WOOD: 3, ResourceType.GRASS: 3},
            "torch": {ResourceType.TWIGS: 1, ResourceType.GRASS: 2},
        }
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, camera_x, camera_y, day_time):
        # Верхняя панель статистики
        stat_y = 10
        stats = [
            f"HP: {int(player.health)}/{player.max_health}",
            f"Голод: {int(player.hunger)}/{player.max_hunger}",
            f"Рассудок: {int(player.sanity)}/{player.max_sanity}",
            f"Уровень: {player.level} | Опыт: {player.exp}/{player.exp_to_next}",
            f"День: {player.day} | Убито: {player.kills}",
        ]
        
        for text in stats:
            stat_text = small_font.render(text, True, WHITE)
            pygame.draw.rect(screen, (0, 0, 0, 128), (WIDTH - 250, stat_y - 2, 240, 22))
            screen.blit(stat_text, (WIDTH - 245, stat_y))
            stat_y += 25
            
        # Экипировка
        equip_y = 10
        equip_texts = []
        if player.equipped_weapon:
            equip_texts.append(f"Оружие: {ITEMS[player.equipped_weapon]['name']}")
        else:
            equip_texts.append("Оружие: нет")
            
        if player.equipped_armor:
            equip_texts.append(f"Броня: {ITEMS[player.equipped_armor]['name']}")
        else:
            equip_texts.append("Броня: нет")
            
        for text in equip_texts:
            equip_text = small_font.render(text, True, YELLOW)
            screen.blit(equip_text, (10, equip_y))
            equip_y += 25
            
        # Нижняя панель управления
        panel_y = HEIGHT - 100
        pygame.draw.rect(screen, (30, 30, 30, 200), (0, panel_y, WIDTH, 100))
        
        # Инвентарь
        items_list = [(res, amount) for res, amount in player.inventory.items() if amount > 0][:8]
        for i, (res, amount) in enumerate(items_list):
            x = 20 + i * 70
            color = RESOURCES[res]["color"]
            pygame.draw.rect(screen, color, (x, panel_y + 10, 50, 50))
            count_text = small_font.render(str(amount), True, WHITE)
            screen.blit(count_text, (x + 35, panel_y + 45))
            name_text = small_font.render(RESOURCES[res]["name"][:3], True, WHITE)
            screen.blit(name_text, (x + 5, panel_y + 25))
            
        # Предметы
        items_list = [(item, amount) for item, amount in player.items.items() if amount > 0][:4]
        for i, (item, amount) in enumerate(items_list):
            x = 600 + i * 70
            color = GRAY if ITEMS[item].get("type") != "weapon" else GOLD
            pygame.draw.rect(screen, color, (x, panel_y + 10, 50, 50))
            count_text = small_font.render(str(amount), True, WHITE)
            screen.blit(count_text, (x + 35, panel_y + 45))
            name_text = small_font.render(ITEMS[item]["name"][:4], True, WHITE)
            screen.blit(name_text, (x + 5, panel_y + 25))
            
        # Подсказки управления
        controls = [
            "WASD/Стрелки - Движение",
            "SPACE - Прыжок",
            "E - Собрать ресурсы",
            "F - Съесть еду",
            "ЛКМ - Атака",
            "I - Инвентарь",
            "C - Крафт",
            "1-6 - Использовать предмет",
        ]
        
        for i, text in enumerate(controls):
            ctrl_text = small_font.render(text, True, YELLOW)
            if i < 4:
                screen.blit(ctrl_text, (20, panel_y + 65 + i * 15))
            else:
                screen.blit(ctrl_text, (250, panel_y + 65 + (i-4) * 15))
            
        # Сообщения
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            text_bg = pygame.Surface((msg_text.get_width() + 20, msg_text.get_height() + 10))
            text_bg.set_alpha(200)
            text_bg.fill(BLACK)
            screen.blit(text_bg, (WIDTH//2 - msg_text.get_width()//2 - 10, HEIGHT - 130))
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 125))
            self.message_timer -= 1
            
        # Окна инвентаря и крафта
        if self.show_inventory:
            self.draw_inventory(player)
        if self.show_crafting:
            self.draw_crafting(player)
            
    def draw_inventory(self, player):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        title = big_font.render("ИНВЕНТАРЬ (I - закрыть)", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        y = 100
        res_title = font.render("Ресурсы:", True, YELLOW)
        screen.blit(res_title, (50, y))
        y += 30
        
        for res, amount in player.inventory.items():
            if amount > 0:
                text = f"{RESOURCES[res]['name']}: {amount}"
                if RESOURCES[res]['food'] > 0:
                    text += f" (+{RESOURCES[res]['food']} еды)"
                t = small_font.render(text, True, WHITE)
                screen.blit(t, (70, y))
                y += 20
                
        y += 20
        items_title = font.render("Предметы (клик для экипировки):", True, YELLOW)
        screen.blit(items_title, (50, y))
        y += 30
        
        for item, amount in player.items.items():
            if amount > 0:
                item_type = ITEMS[item].get("type", "")
                text = f"{ITEMS[item]['name']}: {amount} ({item_type})"
                if player.equipped_weapon == item:
                    text += " [ОРУЖИЕ]"
                elif player.equipped_armor == item:
                    text += " [БРОНЯ]"
                t = small_font.render(text, True, WHITE)
                screen.blit(t, (70, y))
                y += 20
                
    def draw_crafting(self, player):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        title = big_font.render("КРАФТ (C - закрыть)", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        y = 120
        for item_name, recipe in self.crafting_recipes.items():
            can_craft = all(player.inventory.get(res, 0) >= amt for res, amt in recipe.items())
            
            color = GREEN if can_craft else RED
            text = f"{ITEMS[item_name]['name']} - "
            text += ", ".join([f"{RESOURCES[res]['name']} x{amt}" for res, amt in recipe.items()])
            
            t = font.render(text, True, color)
            screen.blit(t, (100, y))
            
            if can_craft:
                craft_text = small_font.render("[КЛИК ДЛЯ СОЗДАНИЯ]", True, GREEN)
                screen.blit(craft_text, (600, y))
                
            y += 40

# === ИГРА ===
class Game:
    def __init__(self):
        self.world = World()
        # Размещаем игрока на поверхности
        spawn_x = WIDTH // 2
        spawn_y = 200
        # Находим поверхность для спавна
        tile_x = int(spawn_x // TILE_SIZE)
        for tile_y in range(WORLD_HEIGHT):
            if self.world.get_tile(tile_x, tile_y) == 1:  # Трава
                spawn_y = tile_y * TILE_SIZE - 50  # Над травой
                break
        
        self.player = Player(spawn_x, spawn_y)
        self.ui = UI()
        self.camera_x = 0
        self.camera_y = 0
        self.day_time = 0
        self.running = True
        self.game_over = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN and not self.game_over:
                if event.key == pygame.K_SPACE:
                    self.player.jump()
                    
                elif event.key == pygame.K_e:
                    if not self.ui.show_inventory and not self.ui.show_crafting:
                        resource = self.player.gather_nearby(self.world)
                        if resource:
                            self.ui.show_message(f"Собрано: {RESOURCES[resource]['name']}", GREEN)
                        else:
                            self.ui.show_message("Нет ресурсов поблизости", RED)
                            
                elif event.key == pygame.K_f:
                    if not self.ui.show_inventory and not self.ui.show_crafting:
                        food = self.player.eat()
                        if food:
                            self.ui.show_message(f"Съедено: {RESOURCES[food]['name']}", GREEN)
                        else:
                            self.ui.show_message("Нет еды в инвентаре", RED)
                            
                elif event.key == pygame.K_i:
                    self.ui.show_inventory = not self.ui.show_inventory
                    self.ui.show_crafting = False
                    
                elif event.key == pygame.K_c:
                    self.ui.show_crafting = not self.ui.show_crafting
                    self.ui.show_inventory = False
                    
                elif event.key == pygame.K_ESCAPE:
                    self.ui.show_inventory = False
                    self.ui.show_crafting = False
                    
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6]:
                    item_index = event.key - pygame.K_1
                    items_with_amount = [(item, amt) for item, amt in self.player.items.items() if amt > 0]
                    if item_index < len(items_with_amount):
                        item_name = items_with_amount[item_index][0]
                        item_type = ITEMS[item_name].get("type")
                        
                        if item_type in ["weapon", "armor"]:
                            if self.player.equip_item(item_name):
                                self.ui.show_message(f"Экипировано: {ITEMS[item_name]['name']}", GREEN)
                        elif item_name == "campfire":
                            if self.player.use_item(item_name):
                                self.ui.show_message("Костер разведен!", ORANGE)
                                
            if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                
                if self.ui.show_crafting:
                    recipes_list = list(self.ui.crafting_recipes.items())
                    for i, (item_name, recipe) in enumerate(recipes_list):
                        y = 120 + i * 40
                        if 100 <= mouse_x <= 700 and y <= mouse_y <= y + 30:
                            can_craft = all(self.player.inventory.get(res, 0) >= amt for res, amt in recipe.items())
                            if can_craft:
                                for res, amt in recipe.items():
                                    self.player.inventory[res] -= amt
                                self.player.items[item_name] = self.player.items.get(item_name, 0) + 1
                                self.ui.show_message(f"Создано: {ITEMS[item_name]['name']}!", GREEN)
                            else:
                                self.ui.show_message("Недостаточно ресурсов!", RED)
                            break
                            
                elif self.ui.show_inventory:
                    y = 220
                    for item, amount in self.player.items.items():
                        if amount > 0:
                            if 70 <= mouse_x <= 600 and y <= mouse_y <= y + 20:
                                item_type = ITEMS[item].get("type")
                                if item_type in ["weapon", "armor"]:
                                    if self.player.equip_item(item):
                                        self.ui.show_message(f"Экипировано: {ITEMS[item]['name']}", GREEN)
                                elif item == "campfire":
                                    if self.player.use_item(item):
                                        self.ui.show_message("Костер разведен!", ORANGE)
                                break
                            y += 20
                            
                elif event.button == 1:  # Левая кнопка мыши - атака
                    attack_data = self.player.attack()
                    if attack_data:
                        for enemy in self.world.enemies[:]:
                            dist = math.hypot(attack_data["x"] - enemy.x, attack_data["y"] - enemy.y)
                            if dist < attack_data["range"]:
                                enemy.health -= attack_data["damage"]
                                if enemy.health <= 0:
                                    for drop, amount in enemy.drops.items():
                                        self.player.add_resource(drop, amount)
                                    self.player.add_exp(enemy.exp)
                                    self.player.kills += 1
                                    self.world.enemies.remove(enemy)
                                    self.ui.show_message(f"Враг убит! +{enemy.exp} XP", GOLD)
                                else:
                                    self.ui.show_message(f"-{attack_data['damage']} HP", RED)
                                break
                                
    def update(self):
        if self.game_over:
            return
            
        # Плавное движение
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        self.player.move(dx)
        
        # Обновление игрока
        self.player.update(self.world, self.day_time)
        
        # Обновление врагов
        for enemy in self.world.enemies:
            enemy.update(self.player, self.world)
        
        # Плавная камера с небольшим сглаживанием
        target_camera_x = self.player.x - WIDTH // 2
        target_camera_y = self.player.y - HEIGHT // 2
        
        # Сглаживание камеры (убирает рывки)
        self.camera_x += (target_camera_x - self.camera_x) * 0.1
        self.camera_y += (target_camera_y - self.camera_y) * 0.1
        
        # Ограничения камеры
        self.camera_x = max(0, min(self.camera_x, WORLD_WIDTH * TILE_SIZE - WIDTH))
        self.camera_y = max(0, min(self.camera_y, WORLD_HEIGHT * TILE_SIZE - HEIGHT))
        
        # Проверка смерти
        if self.player.health <= 0:
            self.game_over = True
            self.ui.show_message("Вы умерли! Нажмите R для рестарта", RED)
            
        # Респавн ресурсов
        if random.random() < 0.001:
            x = random.randint(5, WORLD_WIDTH - 5)
            for y in range(WORLD_HEIGHT):
                if self.world.tiles[x][y] == 1:
                    res_type = random.choice([ResourceType.GRASS, ResourceType.TWIGS, ResourceType.BERRIES, ResourceType.CARROTS])
                    self.world.resources.append((x * TILE_SIZE + random.randint(5, 35), 
                                              (y-1) * TILE_SIZE + random.randint(5, 35), res_type))
                    break
                    
    def draw(self):
        # Фон
        if self.day_time < DAY_NIGHT_CYCLE // 2:
            screen.fill(LIGHT_BLUE)
        else:
            screen.fill(NIGHT_BLUE)
            
        # Звезды
        if self.day_time > DAY_NIGHT_CYCLE // 2:
            for _ in range(30):
                star_x = random.randint(0, WIDTH)
                star_y = random.randint(0, HEIGHT // 2)
                pygame.draw.circle(screen, WHITE, (star_x, star_y), 1)
                
        # Отрисовка
        self.world.draw(self.camera_x, self.camera_y)
        
        for enemy in self.world.enemies:
            enemy.draw(self.camera_x, self.camera_y)
            
        self.player.draw(self.camera_x, self.camera_y, self.day_time)
        self.ui.draw(self.player, self.camera_x, self.camera_y, self.day_time)
        
        # Экран смерти
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = huge_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 80))
            
            stats_text = [
                f"Дней: {self.player.day}",
                f"Убито врагов: {self.player.kills}",
                f"Уровень: {self.player.level}",
            ]
            
            for i, text in enumerate(stats_text):
                t = big_font.render(text, True, WHITE)
                screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 + 20 + i * 40))
                
            restart_text = font.render("R - Рестарт | ESC - Выход", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 160))
            
    def run(self):
        clock = pygame.time.Clock()
        
        while self.running:
            dt = clock.tick(FPS)
            
            # Время суток
            if not self.game_over:
                self.day_time += dt
                if self.day_time >= DAY_NIGHT_CYCLE:
                    self.day_time = 0
                    self.player.day += 1
                    self.ui.show_message(f"День {self.player.day} начался!", GOLD)
            
            self.handle_events()
            
            # Рестарт
            if self.game_over:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_r]:
                    self.__init__()
                    continue
                elif keys[pygame.K_ESCAPE]:
                    self.running = False
                    break
            else:
                self.update()
                
            self.draw()
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()