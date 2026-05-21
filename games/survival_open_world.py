import pygame
import random
import sys
import math
import json
import os
from enum import Enum
from datetime import datetime

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1400, 800
FPS = 60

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
LIGHT_BLUE = (173, 216, 230)
SAND = (238, 214, 175)
DARK_RED = (150, 0, 0)
GOLD = (255, 215, 0)
METAL = (192, 192, 192)
WOOD_COLOR = (160, 82, 45)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SURVIVAL WORLD - СТРОИТЕЛЬСТВО И ПУШКИ")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 20)
big_font = pygame.font.SysFont("Arial", 30)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ТИПЫ РЕСУРСОВ ===
class ResourceType(Enum):
    WOOD = "wood"
    STONE = "stone"
    IRON = "iron"
    GOLD = "gold"
    FOOD = "food"
    WATER = "water"
    LEATHER = "leather"
    COTTON = "cotton"
    DIAMOND = "diamond"

RESOURCES = {
    ResourceType.WOOD: {"name": "Древесина", "color": BROWN, "price": 5, "icon": "🪵"},
    ResourceType.STONE: {"name": "Камень", "color": GRAY, "price": 8, "icon": "🪨"},
    ResourceType.IRON: {"name": "Железо", "color": METAL, "price": 15, "icon": "⚙️"},
    ResourceType.GOLD: {"name": "Золото", "color": YELLOW, "price": 50, "icon": "💰"},
    ResourceType.FOOD: {"name": "Еда", "color": GREEN, "price": 10, "icon": "🍗"},
    ResourceType.WATER: {"name": "Вода", "color": BLUE, "price": 8, "icon": "💧"},
    ResourceType.LEATHER: {"name": "Кожа", "color": BROWN, "price": 12, "icon": "🧶"},
    ResourceType.COTTON: {"name": "Хлопок", "color": WHITE, "price": 7, "icon": "🪡"},
    ResourceType.DIAMOND: {"name": "Алмаз", "color": CYAN, "price": 200, "icon": "💎"},
}

# === ПУШКИ ===
class Cannon:
    def __init__(self, x, y, owner):
        self.x = x
        self.y = y
        self.owner = owner
        self.damage = 30
        self.range = 350
        self.cooldown = 0
        self.target = None
        
    def update(self, enemies, bullets, camera_x, camera_y):
        if self.cooldown > 0:
            self.cooldown -= 1
            
        if not self.target or self.target.health <= 0:
            self.target = self.find_target(enemies)
            
        if self.target and self.cooldown == 0:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            if dist < self.range:
                bullets.append(CannonBall(self.x, self.y, math.degrees(math.atan2(dy, dx)), self.damage, self.owner))
                self.cooldown = 60
                
    def find_target(self, enemies):
        nearest = None
        min_dist = self.range
        for enemy in enemies:
            if hasattr(enemy, 'is_bot') or (hasattr(enemy, 'type') and enemy.type != "mob"):
                dist = math.hypot(self.x - enemy.x, self.y - enemy.y)
                if dist < min_dist:
                    min_dist = dist
                    nearest = enemy
        return nearest
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.rect(screen, METAL, (screen_x - 15, screen_y - 15, 30, 30))
        pygame.draw.circle(screen, DARK_RED, (screen_x, screen_y), 10)
        pygame.draw.rect(screen, GRAY, (screen_x, screen_y - 5, 20, 10))

class CannonBall:
    def __init__(self, x, y, angle, damage, owner):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 10
        self.damage = damage
        self.owner = owner
        self.size = 5
        
    def update(self):
        self.x += self.speed * math.cos(math.radians(self.angle))
        self.y += self.speed * math.sin(math.radians(self.angle))
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.circle(screen, YELLOW, (int(screen_x), int(screen_y)), self.size)

# === СТРОЕНИЯ ===
class Building:
    def __init__(self, x, y, building_type, owner):
        self.x = x
        self.y = y
        self.type = building_type
        self.owner = owner
        self.health = 100
        self.max_health = 100
        
        if building_type == "wall":
            self.size = 35
            self.color = WOOD_COLOR
            self.cost = {ResourceType.WOOD: 20}
        elif building_type == "chest":
            self.size = 30
            self.color = GOLD
            self.cost = {ResourceType.WOOD: 15, ResourceType.IRON: 5}
            # Генерация случайного лута для сундука врага
            self.inventory = {}
            if owner != "player":
                self.generate_random_loot()
        elif building_type == "cannon":
            self.size = 35
            self.color = METAL
            self.cost = {ResourceType.IRON: 30, ResourceType.STONE: 20}
            self.cannon = Cannon(x, y, owner)
            
    def generate_random_loot(self):
        """Генерация случайного лута для сундука врага"""
        loot_items = [
            (ResourceType.WOOD, random.randint(10, 30)),
            (ResourceType.STONE, random.randint(5, 20)),
            (ResourceType.IRON, random.randint(3, 15)),
            (ResourceType.GOLD, random.randint(1, 8)),
            (ResourceType.FOOD, random.randint(5, 20)),
            (ResourceType.WATER, random.randint(5, 20)),
            (ResourceType.DIAMOND, random.randint(0, 3)),
        ]
        # Выбираем 3-6 случайных ресурсов
        for _ in range(random.randint(3, 6)):
            res, amount = random.choice(loot_items)
            if amount > 0:
                self.inventory[res] = self.inventory.get(res, 0) + amount
                
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if self.type == "wall":
            pygame.draw.rect(screen, self.color, (screen_x - self.size//2, screen_y - self.size//2, self.size, self.size))
            pygame.draw.line(screen, BROWN, (screen_x - 15, screen_y), (screen_x + 15, screen_y), 4)
            pygame.draw.line(screen, BROWN, (screen_x, screen_y - 15), (screen_x, screen_y + 15), 4)
        elif self.type == "chest":
            pygame.draw.rect(screen, self.color, (screen_x - self.size//2, screen_y - self.size//2, self.size, self.size))
            pygame.draw.line(screen, BLACK, (screen_x - 15, screen_y), (screen_x + 15, screen_y), 3)
            pygame.draw.line(screen, BLACK, (screen_x, screen_y - 15), (screen_x, screen_y + 15), 3)
            pygame.draw.circle(screen, GOLD, (screen_x, screen_y), 6)
        elif self.type == "cannon":
            self.cannon.draw(camera_x, camera_y)
            
    def update(self, enemies, bullets, camera_x, camera_y):
        if self.type == "cannon":
            self.cannon.update(enemies, bullets, camera_x, camera_y)

# === БАЗА ===
class Base:
    def __init__(self, x, y, owner, is_enemy=False):
        self.x = x
        self.y = y
        self.owner = owner
        self.is_enemy = is_enemy
        self.buildings = []
        self.radius = 150 if is_enemy else 100  # У врагов база больше
        
    def add_building(self, building_type, x, y):
        building = Building(x, y, building_type, self.owner)
        self.buildings.append(building)
        return building
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Рисуем территорию базы
        radius = self.radius
        pygame.draw.circle(screen, (80, 80, 80, 100), (int(screen_x), int(screen_y)), radius, 3)
        
        # Рисуем флаг
        flag_color = RED if self.owner == "player" else DARK_RED
        pygame.draw.rect(screen, flag_color, (screen_x - 8, screen_y - 40, 16, 40))
        pygame.draw.polygon(screen, flag_color, 
                           [(screen_x - 8, screen_y - 40), (screen_x + 20, screen_y - 30), (screen_x - 8, screen_y - 20)])
        
        # Рисуем строения
        for building in self.buildings:
            building.draw(camera_x, camera_y)
            
        # Название базы
        name_text = small_font.render(f"База {self.owner}", True, flag_color)
        screen.blit(name_text, (screen_x - name_text.get_width()//2, screen_y - 55))
            
    def update(self, enemies, bullets, camera_x, camera_y):
        for building in self.buildings:
            building.update(enemies, bullets, camera_x, camera_y)

# === ИГРОК ===
class Player:
    def __init__(self, x, y, name, color, is_bot=False):
        self.x = x
        self.y = y
        self.name = name
        self.color = color
        self.is_bot = is_bot
        self.width = 30
        self.height = 30
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.hunger = 100
        self.thirst = 100
        self.inventory = {res: 0 for res in ResourceType}
        self.equipment = {"weapon": None, "armor": None}
        self.invincible_timer = 0
        self.score = 0
        self.level = 1
        self.exp = 0
        self.kills = 0
        self.base = None
        self.bullets = []
        self.attack_cooldown = 0
        self.building_mode = False
        self.selected_building = "wall"
        
        # Начальные ресурсы
        if not is_bot:
            self.inventory[ResourceType.WOOD] = 500000000000
            self.inventory[ResourceType.STONE] = 30000000
            self.inventory[ResourceType.IRON] = 20000000000
            self.inventory[ResourceType.FOOD] = 3000000000000
            self.inventory[ResourceType.WATER] = 3000000000
        
    def can_build(self, building_type):
        if building_type == "wall":
            return self.inventory[ResourceType.WOOD] >= 20
        elif building_type == "chest":
            return self.inventory[ResourceType.WOOD] >= 15 and self.inventory[ResourceType.IRON] >= 5
        elif building_type == "cannon":
            return self.inventory[ResourceType.IRON] >= 30 and self.inventory[ResourceType.STONE] >= 20
        return False
        
    def build(self, building_type, x, y):
        if self.base and self.can_build(building_type):
            building = self.base.add_building(building_type, x, y)
            if building_type == "wall":
                self.inventory[ResourceType.WOOD] -= 20
            elif building_type == "chest":
                self.inventory[ResourceType.WOOD] -= 15
                self.inventory[ResourceType.IRON] -= 5
            elif building_type == "cannon":
                self.inventory[ResourceType.IRON] -= 30
                self.inventory[ResourceType.STONE] -= 20
            return True
        return False
        
    def move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = max(50, min(2500 - 50, self.x))
        self.y = max(50, min(2500 - 50, self.y))
        
    def add_resource(self, resource_type, amount):
        self.inventory[resource_type] += amount
        self.score += amount * RESOURCES[resource_type]["price"]
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.level * 100:
            self.level += 1
            self.max_health += 20
            self.health = self.max_health
            
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            self.health -= damage
            self.invincible_timer = 60
            return True
        return False
        
    def attack(self, target, damage=20):
        if self.attack_cooldown <= 0 and target:
            target.take_damage(damage)
            self.attack_cooldown = 30
            return True
        return False
        
    def update(self):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height//2, self.width, self.height))
        pygame.draw.circle(screen, (255, 200, 150), (screen_x, screen_y - 15), 12)
        pygame.draw.circle(screen, BLACK, (screen_x - 8, screen_y - 18), 3)
        pygame.draw.circle(screen, BLACK, (screen_x + 8, screen_y - 18), 3)
        
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x - name_text.get_width()//2, screen_y - 45))
        
        bar_width = 50
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - 35, bar_width * (self.health/self.max_health), 5))
        
        if self.building_mode:
            pygame.draw.circle(screen, GREEN, (screen_x, screen_y), 25, 3)

# === МОБ ===
class Mob:
    def __init__(self, x, y, mob_type):
        self.x = x
        self.y = y
        self.type = mob_type
        self.width = 25
        self.height = 25
        self.aggro_range = 150  # Расстояние агрра (моб атакует только когда игрок близко)
        
        if mob_type == "wolf":
            self.health = 40
            self.damage = 10
            self.speed = 2.5
            self.color = GRAY
            self.reward = 20
        elif mob_type == "bear":
            self.health = 80
            self.damage = 15
            self.speed = 1.8
            self.color = BROWN
            self.reward = 40
        else:  # spider
            self.health = 30
            self.damage = 8
            self.speed = 3
            self.color = PURPLE
            self.reward = 15
            
        self.max_health = self.health
        self.target = None
        self.attack_cooldown = 0
        
    def update(self, players):
        # Поиск ближайшего игрока в радиусе агрра
        if not self.target or self.target.health <= 0:
            min_dist = float('inf')
            for player in players:
                dist = math.hypot(self.x - player.x, self.y - player.y)
                if dist < self.aggro_range and dist < min_dist:
                    min_dist = dist
                    self.target = player
                    
        if self.target:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = max(1, math.hypot(dx, dy))
            
            # Если цель вышла из радиуса агрра - отпускаем
            if dist > self.aggro_range:
                self.target = None
                return
                
            self.x += self.speed * dx / dist
            self.y += self.speed * dy / dist
            
            if dist < 30 and self.attack_cooldown <= 0:
                self.target.take_damage(self.damage)
                self.attack_cooldown = 60
                
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height//2, self.width, self.height))
        
        eye_offset = 6
        pygame.draw.circle(screen, BLACK, (screen_x - eye_offset, screen_y - 5), 3)
        pygame.draw.circle(screen, BLACK, (screen_x + eye_offset, screen_y - 5), 3)
        
        bar_width = 35
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - 20, bar_width * hp_ratio, 4))

# === РЕСУРСЫ ===
class ResourceNode:
    def __init__(self, x, y, resource_type, amount=30):
        self.x = x
        self.y = y
        self.type = resource_type
        self.amount = amount
        self.size = 15
        
    def gather(self):
        if self.amount > 0:
            gathered = min(self.amount, random.randint(1, 3))
            self.amount -= gathered
            return gathered
        return 0
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        color = RESOURCES[self.type]["color"]
        
        if self.type == ResourceType.WOOD:
            pygame.draw.rect(screen, color, (screen_x - 5, screen_y - 10, 10, 20))
            pygame.draw.circle(screen, GREEN, (screen_x, screen_y - 12), 8)
        else:
            pygame.draw.circle(screen, color, (screen_x, screen_y), self.size)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self, player):
        self.player = player
        self.message = ""
        self.message_timer = 0
        self.building_menu = False
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self):
        pygame.draw.rect(screen, (30, 30, 30), (0, 0, WIDTH, 100))
        
        stats = [
            f"❤️ {int(self.player.health)}/{int(self.player.max_health)}",
            f"⭐ Lv.{self.player.level}",
            f"💀 Убито: {self.player.kills}",
            f"💰 {self.player.score}",
        ]
        
        x_pos = 10
        for stat in stats:
            text = font.render(stat, True, WHITE)
            screen.blit(text, (x_pos, 10))
            x_pos += 130
            
        y_pos = 45
        for i, (res, amount) in enumerate(self.player.inventory.items()):
            if amount > 0:
                text = small_font.render(f"{RESOURCES[res]['icon']} {amount}", True, WHITE)
                screen.blit(text, (10 + i * 70, y_pos))
                
        if self.player.building_mode:
            build_text = big_font.render("РЕЖИМ СТРОИТЕЛЬСТВА", True, GREEN)
            screen.blit(build_text, (WIDTH//2 - build_text.get_width()//2, 50))
            
            y_offset = HEIGHT - 150
            pygame.draw.rect(screen, (50, 50, 50), (0, y_offset, WIDTH, 150))
            
            buildings = [
                ("1", "Стена", "🪵 20", self.player.can_build("wall")),
                ("2", "Сундук", "🪵15 ⚙️5", self.player.can_build("chest")),
                ("3", "Пушка", "⚙️30 🪨20", self.player.can_build("cannon")),
                ("B", "Выход", "", True),
            ]
            
            for i, (key, name, cost, available) in enumerate(buildings):
                color = GREEN if available else GRAY
                text = font.render(f"[{key}] {name}: {cost}", True, color)
                screen.blit(text, (50 + i * 250, y_offset + 30))
                
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 80))
            self.message_timer -= 1

# === ГЕНЕРАЦИЯ МИРА ===
def generate_world():
    resources = []
    
    for _ in range(40):
        x = random.randint(100, 2400)
        y = random.randint(100, 2400)
        res_type = random.choice([ResourceType.WOOD, ResourceType.STONE, ResourceType.IRON, ResourceType.FOOD, ResourceType.GOLD])
        resources.append(ResourceNode(x, y, res_type, random.randint(20, 50)))
        
    return resources

# === ОСНОВНАЯ ИГРА ===
def main():
    # Создание игрока
    player = Player(500, 500, "Герой", BLUE, False)
    player.base = Base(player.x, player.y, "player")
    
    # Создание 2 врагов-ботов с большими базами
    bots = []
    bot_positions = [(1800, 500), (1200, 2000)]
    bot_names = ["Король Варваров", "Властелин Севера"]
    
    for i, (x, y) in enumerate(bot_positions):
        bot = Player(x, y, bot_names[i], RED, True)
        # У врагов база больше и больше построек
        bot.base = Base(x, y, bot_names[i], is_enemy=True)
        bot.base.radius = 180  # Большая база
        
        # Добавляем больше построек врагам
        # Стены вокруг базы
        for angle in range(0, 360, 45):
            wall_x = x + 120 * math.cos(math.radians(angle))
            wall_y = y + 120 * math.sin(math.radians(angle))
            bot.base.add_building("wall", wall_x, wall_y)
            
        # 2-3 пушки
        for angle in [0, 120, 240][:random.randint(2, 3)]:
            cannon_x = x + 80 * math.cos(math.radians(angle))
            cannon_y = y + 80 * math.sin(math.radians(angle))
            bot.base.add_building("cannon", cannon_x, cannon_y)
            
        # 2-3 сундука со случайным лутом
        for _ in range(random.randint(2, 3)):
            chest_x = x + random.randint(-100, 100)
            chest_y = y + random.randint(-100, 100)
            bot.base.add_building("chest", chest_x, chest_y)
            
        # Даём боту ресурсы
        bot.inventory[ResourceType.WOOD] = random.randint(900, 6000)
        bot.inventory[ResourceType.STONE] = random.randint(2000, 4000)
        bot.inventory[ResourceType.IRON] = random.randint(105, 300)
        bot.inventory[ResourceType.GOLD] = random.randint(5, 15)
        
        bots.append(bot)
        
    # Создание 6 мобов
    mobs = []
    mob_types = ["wolf", "bear", "spider", "wolf", "bear", "wolf"]
    for i in range(6):
        x = random.randint(100, 2400)
        y = random.randint(100, 2400)
        mobs.append(Mob(x, y, mob_types[i]))
        
    resources = generate_world()
    bullets = []
    
    camera_x = player.x - WIDTH//2
    camera_y = player.y - HEIGHT//2
    ui = UI(player)
    
    running = True
    game_over = False
    clock_tick = pygame.time.Clock()
    
    while running:
        dt = clock_tick.tick(FPS)
        screen.fill(DARK_GREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_b:
                    player.building_mode = not player.building_mode
                    ui.show_message("Режим строительства " + ("включён" if player.building_mode else "выключен"))
                elif event.key == pygame.K_1 and player.building_mode:
                    player.selected_building = "wall"
                    ui.show_message("Выбрана стена", GREEN)
                elif event.key == pygame.K_2 and player.building_mode:
                    player.selected_building = "chest"
                    ui.show_message("Выбран сундук", GREEN)
                elif event.key == pygame.K_3 and player.building_mode:
                    player.selected_building = "cannon"
                    ui.show_message("Выбрана пушка", GREEN)
                elif event.key == pygame.K_ESCAPE:
                    player.building_mode = False
                    
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1
            
        if dx != 0 or dy != 0:
            player.move(dx, dy)
            
        camera_x = player.x - WIDTH//2
        camera_y = player.y - HEIGHT//2
        camera_x = max(0, min(2500 - WIDTH, camera_x))
        camera_y = max(0, min(2500 - HEIGHT, camera_y))
        
        # Строительство
        if pygame.mouse.get_pressed()[2] and player.building_mode:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            world_x = mouse_x + camera_x
            world_y = mouse_y + camera_y
            if player.build(player.selected_building, world_x, world_y):
                ui.show_message(f"Построено: {player.selected_building}", GREEN)
            else:
                ui.show_message("Недостаточно ресурсов!", RED)
                
        # Сбор ресурсов
        if pygame.mouse.get_pressed()[0] and not player.building_mode:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            world_x = mouse_x + camera_x
            world_y = mouse_y + camera_y
            
            for res in resources[:]:
                if math.hypot(world_x - res.x, world_y - res.y) < 30:
                    gathered = res.gather()
                    if gathered > 0:
                        player.add_resource(res.type, gathered)
                        ui.show_message(f"+{gathered} {RESOURCES[res.type]['name']}", CYAN)
                    if res.amount <= 0:
                        resources.remove(res)
                    break
                    
            # Атака мобов
            for mob in mobs[:]:
                if math.hypot(world_x - mob.x, world_y - mob.y) < 40:
                    if player.attack(mob):
                        if mob.health <= 0:
                            player.add_exp(mob.reward)
                            player.kills += 1
                            player.add_resource(ResourceType.FOOD, random.randint(1, 2))
                            player.add_resource(ResourceType.LEATHER, random.randint(1, 1))
                            mobs.remove(mob)
                            ui.show_message(f"+{mob.reward} XP", GOLD)
                    break
                    
            # Атака ботов
            for bot in bots[:]:
                if math.hypot(world_x - bot.x, world_y - bot.y) < 40:
                    if player.attack(bot):
                        if bot.health <= 0:
                            # Забираем ресурсы бота
                            for res, amount in bot.inventory.items():
                                if amount > 0:
                                    player.add_resource(res, amount)
                            player.add_exp(100)
                            player.kills += 1
                            ui.show_message(f"Победа над {bot.name}! +100 XP", GOLD)
                            bots.remove(bot)
                    break
                    
        # Обновление игрока
        player.update()
        
        # Обновление ботов (AI)
        for bot in bots:
            dx = player.x - bot.x
            dy = player.y - bot.y
            dist = math.hypot(dx, dy)
            if dist > 150:
                bot.x += bot.speed * dx / dist
                bot.y += bot.speed * dy / dist
            elif dist < 100:
                bot.attack(player)
            bot.update()
            bot.base.update([player] + bots, bullets, camera_x, camera_y)
            
        player.base.update(bots + mobs, bullets, camera_x, camera_y)
        
        # Обновление мобов (атакуют только если игрок близко)
        all_players = [player] + bots
        for mob in mobs[:]:
            mob.update(all_players)
            if mob.health <= 0:
                mobs.remove(mob)
                
        # Обновление пуль
        for bullet in bullets[:]:
            bullet.update()
            for mob in mobs[:]:
                if math.hypot(bullet.x - mob.x, bullet.y - mob.y) < 20:
                    if mob.take_damage(bullet.damage):
                        if bullet.owner == "player":
                            player.add_exp(mob.reward)
                            player.add_resource(ResourceType.FOOD, random.randint(1, 2))
                        mobs.remove(mob)
                    bullets.remove(bullet)
                    break
                    
            for bot in bots[:]:
                if math.hypot(bullet.x - bot.x, bullet.y - bot.y) < 20:
                    bot.take_damage(bullet.damage)
                    if bot.health <= 0:
                        for res, amount in bot.inventory.items():
                            if amount > 0:
                                player.add_resource(res, amount)
                        player.add_exp(100)
                        bots.remove(bot)
                    bullets.remove(bullet)
                    break
                    
        if player.health <= 0:
            game_over = True
            
        if game_over:
            game_over_text = title_font.render("GAME OVER!", True, RED)
            restart_text = big_font.render("Нажмите R для рестарта или ESC для выхода", True, WHITE)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 50))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 20))
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_ESCAPE:
                        return
            continue
            
        # Отрисовка
        for x in range(0, WIDTH, 50):
            for y in range(0, HEIGHT, 50):
                pygame.draw.rect(screen, DARK_GREEN, (x, y, 50, 50), 1)
                
        for res in resources:
            res.draw(camera_x, camera_y)
            
        player.base.draw(camera_x, camera_y)
        for bot in bots:
            bot.base.draw(camera_x, camera_y)
            
        for mob in mobs:
            mob.draw(camera_x, camera_y)
            
        for bullet in bullets:
            bullet.draw(camera_x, camera_y)
            
        player.draw(camera_x, camera_y)
        for bot in bots:
            bot.draw(camera_x, camera_y)
            
        ui.draw()
        
        info_text = small_font.render(f"🎯 Ресурсов: {len(resources)} | 👾 Мобов: {len(mobs)} | 🤖 Врагов: {len(bots)}", True, WHITE)
        screen.blit(info_text, (10, 80))
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()