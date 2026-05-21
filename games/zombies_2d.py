import pygame
import random
import sys
import math
import json
import os
from datetime import datetime
from pathlib import Path

pygame.init()

# === Константы ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
GRAY = (80, 80, 80)
DARK_RED = (150, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)
GOLD = (255, 215, 0)
BULLET_SIZE = 4
ZOMBIE_SIZE = 25
PLAYER_SIZE = 30
WAVE_INTERVAL = 60000
ZOMBIE_BULLET_SPEED = 5
SHOP_WAVE_INTERVAL = 5
BOSS_WAVE_INTERVAL = 10

# === Настройка экрана ===
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🧟 ЗОМБИ — ВЫЖИВАНИЕ | ROGUELITE EDITION")
clock = pygame.time.Clock()

# === Загрузка сохранений ===
def load_data():
    if os.path.exists("save.json"):
        with open("save.json", "r") as f:
            return json.load(f)
    return {"total_coins": 0, "achievements": [], "daily_bonus": None, "total_kills": 0, "max_wave": 0}

def save_data(data):
    with open("save.json", "w") as f:
        json.dump(data, f)

# === Достижения ===
ACHIEVEMENTS = {
    "first_kill": {"name": "Первый кровь", "desc": "Убейте первого зомби", "reward": 50, "condition": lambda s: s["total_kills"] >= 1},
    "killer_10": {"name": "Массовый убийца", "desc": "Убейте 10 зомби", "reward": 100, "condition": lambda s: s["total_kills"] >= 10},
    "killer_100": {"name": "Легенда", "desc": "Убейте 100 зомби", "reward": 500, "condition": lambda s: s["total_kills"] >= 100},
    "wave_5": {"name": "Выживший", "desc": "Дойдите до 5 волны", "reward": 200, "condition": lambda s: s["max_wave"] >= 5},
    "wave_10": {"name": "Ветеран", "desc": "Дойдите до 10 волны", "reward": 500, "condition": lambda s: s["max_wave"] >= 10},
    "rich": {"name": "Богач", "desc": "Соберите 1000 монет", "reward": 200, "condition": lambda s: s["total_coins"] >= 1000},
}

# === Звуки ===
try:
    shoot_sound = pygame.mixer.Sound("assets/shoot.wav")
    hit_sound = pygame.mixer.Sound("assets/hit.wav")
    zombie_spawn = pygame.mixer.Sound("assets/zombie_spawn.wav")
    level_up_sound = pygame.mixer.Sound("assets/levelup.wav")
    pygame.mixer.music.load("assets/background.mp3")
    pygame.mixer.music.play(-1)
except:
    print("⚠️ Звуковые файлы не найдены")
    shoot_sound = hit_sound = zombie_spawn = level_up_sound = None

# === Оружие ===
SHOP_WEAPONS = [
    {"name": "Меч", "damage": 50, "fire_rate": 200, "bullet_speed": 10, "color": WHITE, "price": 100, "type": "melee"},
    {"name": "Лук", "damage": 60, "fire_rate": 400, "bullet_speed": 15, "color": YELLOW, "price": 150, "type": "ranged"},
    {"name": "Винтовка", "damage": 45, "fire_rate": 80, "bullet_speed": 20, "color": CYAN, "price": 200, "type": "ranged"},
    {"name": "Огнемёт", "damage": 35, "fire_rate": 50, "bullet_speed": 12, "color": ORANGE, "price": 250, "type": "elemental"},
    {"name": "Электрошокер", "damage": 70, "fire_rate": 300, "bullet_speed": 18, "color": BLUE, "price": 300, "type": "elemental"},
    {"name": "Топор", "damage": 90, "fire_rate": 500, "bullet_speed": 8, "color": GRAY, "price": 350, "type": "melee"},
    {"name": "Дробовик", "damage": 60, "fire_rate": 600, "bullet_speed": 12, "color": RED, "price": 400, "type": "shotgun"},
    {"name": "Пулемёт", "damage": 40, "fire_rate": 60, "bullet_speed": 22, "color": GREEN, "price": 450, "type": "ranged"},
    {"name": "Лазерная пушка", "damage": 100, "fire_rate": 400, "bullet_speed": 25, "color": PURPLE, "price": 500, "type": "energy"},
    {"name": "Ракетница", "damage": 150, "fire_rate": 1000, "bullet_speed": 10, "color": RED, "price": 600, "type": "explosive"},
    {"name": "Плазмаган", "damage": 85, "fire_rate": 150, "bullet_speed": 20, "color": CYAN, "price": 550, "type": "energy"},
    {"name": "Молот Тора", "damage": 120, "fire_rate": 700, "bullet_speed": 9, "color": YELLOW, "price": 700, "type": "legendary"},
    {"name": "Посох магии", "damage": 85, "fire_rate": 250, "bullet_speed": 16, "color": PURPLE, "price": 480, "type": "magic"},
    {"name": "Ледяной посох", "damage": 75, "fire_rate": 280, "bullet_speed": 17, "color": CYAN, "price": 450, "type": "magic"},
    {"name": "Катана", "damage": 105, "fire_rate": 400, "bullet_speed": 11, "color": WHITE, "price": 500, "type": "melee"},
]

# === Броня ===
SHOP_ARMOR = [
    {"name": "Кожаная броня", "health_bonus": 50, "defense": 10, "price": 100, "color": GRAY},
    {"name": "Железная броня", "health_bonus": 100, "defense": 20, "price": 200, "color": BLUE},
    {"name": "Стальная броня", "health_bonus": 150, "defense": 30, "price": 300, "color": CYAN},
    {"name": "Золотая броня", "health_bonus": 200, "defense": 40, "price": 400, "color": YELLOW},
    {"name": "Алмазная броня", "health_bonus": 300, "defense": 60, "price": 600, "color": WHITE},
    {"name": "Титановая броня", "health_bonus": 400, "defense": 80, "price": 800, "color": PURPLE},
    {"name": "Демоническая броня", "health_bonus": 500, "defense": 100, "price": 1000, "color": RED},
]

# === Питомцы ===
PETS = [
    {"name": "🐕 Собака", "damage": 10, "health": 50, "price": 200, "desc": "Атакует ближайшего врага"},
    {"name": "🐦 Ворон", "damage": 15, "health": 30, "price": 300, "desc": "Атакует с воздуха"},
    {"name": "🐺 Волк", "damage": 25, "health": 80, "price": 500, "desc": "Сильная атака"},
    {"name": "🐉 Дракон", "damage": 50, "health": 150, "price": 1000, "desc": "Огненное дыхание"},
]

# === Частицы ===
class Particle:
    def __init__(self, x, y, color, lifetime=30, velocity=None):
        self.x = x
        self.y = y
        self.color = color
        self.life = lifetime
        self.max_life = lifetime
        if velocity:
            self.vx, self.vy = velocity
        else:
            self.vx = random.uniform(-2, 2)
            self.vy = random.uniform(-2, 2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life > 0

    def draw(self):
        alpha = self.life / self.max_life
        color = tuple(int(c * alpha) for c in self.color)
        size = max(1, int(3 * alpha))
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), size)

# === Питомец ===
class Pet:
    def __init__(self, pet_data, player):
        self.data = pet_data
        self.x = player.x
        self.y = player.y
        self.health = pet_data["health"]
        self.max_health = pet_data["health"]
        self.attack_cooldown = 0
        self.player = player
        
    def update(self, player_x, player_y, enemies):
        self.x = player_x + 30 * math.cos(pygame.time.get_ticks() / 500)
        self.y = player_y + 30 * math.sin(pygame.time.get_ticks() / 500)
        
        if self.attack_cooldown <= 0:
            for enemy in enemies:
                if math.hypot(self.x - enemy.x, self.y - enemy.y) < 100:
                    enemy.take_damage(self.data["damage"])
                    self.attack_cooldown = 60
                    break
        else:
            self.attack_cooldown -= 1
            
    def draw(self):
        pygame.draw.circle(screen, GOLD, (int(self.x), int(self.y)), 15)
        pygame.draw.circle(screen, BLACK, (int(self.x - 5), int(self.y - 5)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + 5), int(self.y - 5)), 3)

# === Игрок ===
class Player:
    def __init__(self, x, y, name, color, speed, health, bullet_speed, fire_rate):
        self.x = x
        self.y = y
        self.name = name
        self.color = color
        self.speed = speed
        self.health = health
        self.max_health = health
        self.bullet_speed = bullet_speed
        self.fire_rate = fire_rate
        self.angle = 0
        self.bullets = []
        self.score = 0
        self.coins = 0
        self.last_shot = 0
        self.invulnerable = 0
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        self.skill_points = 0
        self.wave = 1
        self.base_damage = 0
        self.defense = 0
        self.crit_chance = 5
        self.crit_damage = 50
        self.skills = {"damage": 0, "speed": 0, "health": 0, "crit": 0}
        
        self.weapons = [
            {"name": "Пистолет", "fire_rate": 300, "damage": 20, "bullet_speed": 12, "color": WHITE},
            {"name": "Автомат", "fire_rate": 100, "damage": 15, "bullet_speed": 15, "color": BLUE},
            {"name": "Дробовик", "fire_rate": 800, "damage": 40, "bullet_speed": 8, "color": RED},
        ]
        self.weapon_index = 0
        self.current_weapon = self.weapons[self.weapon_index]
        self.owned_weapons = [0, 1, 2]
        self.owned_armor = []
        self.current_armor = None
        self.pet = None
        self.ultimate_cooldown = 0
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.2)
        self.skill_points += 1
        self.health = min(self.max_health, self.health + 20)
        if level_up_sound:
            level_up_sound.play()
            
    def use_ultimate(self):
        if self.ultimate_cooldown <= 0:
            self.ultimate_cooldown = 1800  # 30 секунд
            return True
        return False

    def update(self, keys, zombie_bullets):
        if keys[pygame.K_w]:
            self.x += self.speed * math.cos(math.radians(-self.angle))
            self.y += self.speed * math.sin(math.radians(-self.angle))
        if keys[pygame.K_s]:
            self.x -= self.speed * math.cos(math.radians(-self.angle))
            self.y -= self.speed * math.sin(math.radians(-self.angle))
        if keys[pygame.K_a]:
            self.angle += 3
        if keys[pygame.K_d]:
            self.angle -= 3

        self.x = max(PLAYER_SIZE, min(WIDTH - PLAYER_SIZE, self.x))
        self.y = max(PLAYER_SIZE, min(HEIGHT - PLAYER_SIZE, self.y))

        for i in range(min(10, len(self.owned_weapons))):
            if keys[getattr(pygame, f'K_{i}')] if i < 10 else False:
                if i < len(self.owned_weapons) and self.owned_weapons[i] < len(self.weapons):
                    self.weapon_index = self.owned_weapons[i]
                    self.current_weapon = self.weapons[self.weapon_index]

        if keys[pygame.K_SPACE] and pygame.time.get_ticks() - self.last_shot > self.current_weapon["fire_rate"]:
            self.shoot()
            self.last_shot = pygame.time.get_ticks()
            if shoot_sound:
                shoot_sound.play()
                
        if keys[pygame.K_e] and self.use_ultimate():
            # Ультимейт - взрывная волна
            for _ in range(50):
                Particle(self.x, self.y, YELLOW, 30, 
                        (random.uniform(-10, 10), random.uniform(-10, 10)))

        for bullet in self.bullets[:]:
            bullet[0] += self.current_weapon["bullet_speed"] * math.cos(math.radians(-bullet[2]))
            bullet[1] += self.current_weapon["bullet_speed"] * math.sin(math.radians(-bullet[2]))
            if not (0 <= bullet[0] <= WIDTH and 0 <= bullet[1] <= HEIGHT):
                self.bullets.remove(bullet)

        if self.invulnerable > 0:
            self.invulnerable -= 1
            
        if self.ultimate_cooldown > 0:
            self.ultimate_cooldown -= 1

        for bullet in zombie_bullets[:]:
            if math.hypot(bullet[0] - self.x, bullet[1] - self.y) < PLAYER_SIZE:
                self.take_damage(10)
                zombie_bullets.remove(bullet)

    def shoot(self):
        damage = self.current_weapon["damage"] + self.base_damage + self.skills["damage"] * 5
        if random.randint(1, 100) <= self.crit_chance + self.skills["crit"]:
            damage *= (1 + (self.crit_damage + self.skills["crit"] * 5) / 100)
        bullet_x = self.x + 25 * math.cos(math.radians(-self.angle))
        bullet_y = self.y + 25 * math.sin(math.radians(-self.angle))
        self.bullets.append([bullet_x, bullet_y, self.angle, damage])

    def take_damage(self, amount):
        if self.invulnerable > 0:
            return False
        actual_damage = max(1, amount - self.defense - self.skills["health"] * 2)
        self.health -= actual_damage
        self.invulnerable = 30
        if self.health <= 0:
            self.health = 0
            return True
        if hit_sound:
            hit_sound.play()
        return False

    def draw(self):
        points = [
            (self.x + 15 * math.cos(math.radians(-self.angle)), self.y + 15 * math.sin(math.radians(-self.angle))),
            (self.x + 10 * math.cos(math.radians(-self.angle + 135)), self.y + 10 * math.sin(math.radians(-self.angle + 135))),
            (self.x + 10 * math.cos(math.radians(-self.angle - 135)), self.y + 10 * math.sin(math.radians(-self.angle - 135)))
        ]
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), PLAYER_SIZE // 4)

        if self.invulnerable <= 0 or self.invulnerable % 5 >= 3:
            head_x = self.x + 12 * math.cos(math.radians(-self.angle))
            head_y = self.y + 12 * math.sin(math.radians(-self.angle))
            pygame.draw.circle(screen, WHITE, (int(head_x), int(head_y)), 6)

        for bullet in self.bullets:
            pygame.draw.circle(screen, self.current_weapon["color"], (int(bullet[0]), int(bullet[1])), BULLET_SIZE)

        bar_width = 80
        bar_height = 8
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, BLACK, (self.x - bar_width//2, self.y - PLAYER_SIZE - 15, bar_width, bar_height))
        pygame.draw.rect(screen, RED, (self.x - bar_width//2, self.y - PLAYER_SIZE - 15, bar_width * (1 - hp_ratio), bar_height))
        pygame.draw.rect(screen, GREEN, (self.x - bar_width//2 + bar_width * (1 - hp_ratio), self.y - PLAYER_SIZE - 15, bar_width * hp_ratio, bar_height))
        
        # Полоса опыта
        exp_ratio = self.exp / self.exp_to_next
        pygame.draw.rect(screen, BLACK, (self.x - bar_width//2, self.y - PLAYER_SIZE - 25, bar_width, 5))
        pygame.draw.rect(screen, BLUE, (self.x - bar_width//2, self.y - PLAYER_SIZE - 25, bar_width * exp_ratio, 5))

# === Зомби ===
class Zombie:
    def __init__(self, player_x, player_y, wave, is_boss=False):
        self.wave = wave
        self.is_boss = is_boss
        self.x = random.randint(ZOMBIE_SIZE, WIDTH - ZOMBIE_SIZE)
        self.y = random.randint(ZOMBIE_SIZE, HEIGHT - ZOMBIE_SIZE)
        while math.hypot(self.x - player_x, self.y - player_y) < 150:
            self.x = random.randint(ZOMBIE_SIZE, WIDTH - ZOMBIE_SIZE)
            self.y = random.randint(ZOMBIE_SIZE, HEIGHT - ZOMBIE_SIZE)

        self.angle = 0
        base_speed = 1.0 + random.random() * 0.5
        self.speed = min(3.0, base_speed + (wave * 0.05))
        
        if is_boss:
            base_health = 500 + wave * 50
            self.speed *= 0.5
            self.size = 50
            self.color = GOLD
        else:
            base_health = 30 + wave * 5
            self.size = ZOMBIE_SIZE
            self.type = random.choice(["walker", "runner", "tank"])
            if self.type == "runner":
                self.speed *= 1.5
                base_health = max(15, base_health - 10)
                self.color = ORANGE
            elif self.type == "tank":
                self.speed *= 0.6
                base_health *= 2
                self.color = DARK_RED
            else:
                self.color = RED
                
        self.health = base_health
        self.max_health = self.health
        self.last_attack = 0
        self.attack_cooldown = 1000
        self.particles = []
        self.shoot_cooldown = 0

    def update(self, player_x, player_y, zombie_bullets):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = max(1, math.hypot(dx, dy))
        self.angle = math.degrees(math.atan2(dy, dx))
        self.x += self.speed * dx / dist
        self.y += self.speed * dy / dist

        if math.hypot(dx, dy) < PLAYER_SIZE + self.size and pygame.time.get_ticks() - self.last_attack > self.attack_cooldown:
            self.last_attack = pygame.time.get_ticks()
            return "attack"

        if not self.is_boss and self.type == "tank" and pygame.time.get_ticks() - self.shoot_cooldown > 3000:
            if random.random() < 0.01:
                self.shoot_cooldown = pygame.time.get_ticks()
                zombie_bullets.append([self.x, self.y, self.angle])
                
        if self.is_boss and pygame.time.get_ticks() - self.shoot_cooldown > 2000:
            self.shoot_cooldown = pygame.time.get_ticks()
            for i in range(3):
                angle = self.angle + random.uniform(-30, 30)
                zombie_bullets.append([self.x, self.y, angle])

        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)

        if self.health <= 0:
            return "dead"
        return None

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
        
        if not self.is_boss:
            eye_offset = 6
            pygame.draw.circle(screen, BLACK, (int(self.x - eye_offset), int(self.y - eye_offset)), 3)
            pygame.draw.circle(screen, BLACK, (int(self.x + eye_offset), int(self.y - eye_offset)), 3)
        else:
            eye_offset = 10
            pygame.draw.circle(screen, RED, (int(self.x - eye_offset), int(self.y - eye_offset)), 5)
            pygame.draw.circle(screen, RED, (int(self.x + eye_offset), int(self.y - eye_offset)), 5)
            # Корона босса
            pygame.draw.polygon(screen, GOLD, [
                (self.x, self.y - self.size//2 - 10),
                (self.x - 10, self.y - self.size//2),
                (self.x + 10, self.y - self.size//2)
            ])

        bar_width = self.size
        bar_height = 5
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (self.x - bar_width//2, self.y - self.size//2 - 10, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (self.x - bar_width//2, self.y - self.size//2 - 10, bar_width * hp_ratio, bar_height))

        for p in self.particles:
            p.draw()

    def take_damage(self, amount):
        self.health -= amount
        for _ in range(3):
            self.particles.append(Particle(self.x, self.y, YELLOW if self.is_boss else RED, 20))
        return self.health <= 0

# === Сундук ===
class Chest:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 30
        self.opened = False
        
    def draw(self):
        if not self.opened:
            pygame.draw.rect(screen, GOLD, (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
            pygame.draw.line(screen, BROWN, (self.x - self.size//2, self.y), (self.x + self.size//2, self.y), 3)
            
    def open(self, player):
        if not self.opened:
            self.opened = True
            reward = random.randint(50, 200)
            player.coins += reward
            return reward
        return 0

# === Меню навыков ===
def skill_menu(player):
    running = True
    font = pygame.font.SysFont("Arial", 28)
    
    while running:
        screen.fill(BLACK)
        title = font.render(f"ДРЕВО НАВЫКОВ - Очки: {player.skill_points}", True, YELLOW)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        
        skills = [
            {"name": "Сила", "effect": f"+5 к урону", "stat": "damage", "cost": 1, "level": player.skills["damage"]},
            {"name": "Скорость", "effect": f"+0.3 к скорости", "stat": "speed", "cost": 1, "level": player.skills["speed"]},
            {"name": "Живучесть", "effect": f"+2 к защите", "stat": "health", "cost": 1, "level": player.skills["health"]},
            {"name": "Критический удар", "effect": f"+5% к шансу крита", "stat": "crit", "cost": 1, "level": player.skills["crit"]},
        ]
        
        for i, skill in enumerate(skills):
            y = 150 + i * 80
            color = GREEN if player.skill_points > 0 else GRAY
            name_text = font.render(f"{i+1}. {skill['name']} Lv.{skill['level']}", True, WHITE)
            effect_text = font.render(skill['effect'], True, GRAY)
            screen.blit(name_text, (200, y))
            screen.blit(effect_text, (200, y + 30))
            
            if player.skill_points > 0:
                buy_text = font.render(f"[КУПИТЬ - {skill['cost']}]", True, color)
                screen.blit(buy_text, (WIDTH - 200, y + 15))
        
        controls = font.render("1-4 - купить навык | ESC - выйти", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 50))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif pygame.K_1 <= event.key <= pygame.K_4:
                    idx = event.key - pygame.K_1
                    if player.skill_points > 0:
                        skill = skills[idx]
                        player.skill_points -= skill["cost"]
                        player.skills[skill["stat"]] += 1
                        if skill["stat"] == "damage":
                            player.base_damage += 5
                        elif skill["stat"] == "speed":
                            player.speed += 0.3
                        elif skill["stat"] == "health":
                            player.defense += 2
                        elif skill["stat"] == "crit":
                            player.crit_chance += 5

# === Магазин ===
def shop_menu(player, wave):
    running = True
    font = pygame.font.SysFont("Arial", 24)
    big_font = pygame.font.SysFont("Arial", 36)
    tab = "weapons"
    scroll = 0
    
    while running:
        screen.fill(BLACK)
        
        title = big_font.render(f"МАГАЗИН - Волна {wave}", True, YELLOW)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        
        coins_text = font.render(f"💰 Монет: {player.coins}", True, YELLOW)
        screen.blit(coins_text, (WIDTH - 200, 20))
        
        weapons_tab = font.render("ОРУЖИЕ", True, WHITE if tab == "weapons" else GRAY)
        armor_tab = font.render("БРОНЯ", True, WHITE if tab == "armor" else GRAY)
        pets_tab = font.render("ПИТОМЦЫ", True, WHITE if tab == "pets" else GRAY)
        screen.blit(weapons_tab, (WIDTH//2 - 200, 80))
        screen.blit(armor_tab, (WIDTH//2 - 50, 80))
        screen.blit(pets_tab, (WIDTH//2 + 100, 80))
        
        y_offset = 130
        if tab == "weapons":
            items = SHOP_WEAPONS
        elif tab == "armor":
            items = SHOP_ARMOR
        else:
            items = PETS
            
        for i, item in enumerate(items[scroll:scroll+8]):
            owned = False
            if tab == "weapons":
                owned = i + scroll in player.owned_weapons
            elif tab == "armor":
                owned = item["name"] in [a["name"] for a in player.owned_armor]
            else:
                owned = player.pet is not None and player.pet.data["name"] == item["name"]
            
            if owned:
                color = GREEN
                status = "✅ КУПЛЕНО"
            else:
                color = WHITE
                status = f"💰 {item['price']} монет"
            
            if tab == "weapons":
                name_text = font.render(f"{i+1+scroll}. {item['name']} (Урон: {item['damage']})", True, color)
            elif tab == "armor":
                name_text = font.render(f"{i+1+scroll}. {item['name']} (HP: +{item['health_bonus']}, Защита: +{item['defense']})", True, color)
            else:
                name_text = font.render(f"{i+1+scroll}. {item['name']} (Урон: {item['damage']}, HP: {item['health']})", True, color)
            screen.blit(name_text, (100, y_offset + i * 45))
            
            status_text = font.render(status, True, color if owned else YELLOW)
            screen.blit(status_text, (WIDTH - 200, y_offset + i * 45))
        
        controls = font.render("TAB - переключить вкладку | 1-8 - покупка | ESC - выйти", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 50))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_TAB:
                    tabs = ["weapons", "armor", "pets"]
                    tab = tabs[(tabs.index(tab) + 1) % len(tabs)]
                    scroll = 0
                elif pygame.K_1 <= event.key <= pygame.K_8:
                    idx = event.key - pygame.K_1 + scroll
                    if tab == "weapons" and idx < len(SHOP_WEAPONS):
                        if idx not in player.owned_weapons and player.coins >= SHOP_WEAPONS[idx]["price"]:
                            player.coins -= SHOP_WEAPONS[idx]["price"]
                            player.owned_weapons.append(idx)
                            player.owned_weapons.sort()
                            if len(player.weapons) <= idx:
                                player.weapons.append(SHOP_WEAPONS[idx])
                            else:
                                player.weapons[idx] = SHOP_WEAPONS[idx]
                    elif tab == "armor" and idx < len(SHOP_ARMOR):
                        armor = SHOP_ARMOR[idx]
                        if armor["name"] not in [a["name"] for a in player.owned_armor] and player.coins >= armor["price"]:
                            player.coins -= armor["price"]
                            player.owned_armor.append(armor)
                            player.max_health += armor["health_bonus"]
                            player.health += armor["health_bonus"]
                            player.defense += armor["defense"]
                    elif tab == "pets" and idx < len(PETS) and player.pet is None:
                        pet_data = PETS[idx]
                        if player.coins >= pet_data["price"]:
                            player.coins -= pet_data["price"]
                            player.pet = Pet(pet_data, player)

# === Главное меню ===
def main_menu():
    running = True
    font = pygame.font.SysFont("Arial", 48)
    small_font = pygame.font.SysFont("Arial", 24)
    
    save_data = load_data()
    
    while running:
        screen.fill(BLACK)
        
        title = font.render("ZOMBIE SURVIVOR", True, RED)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        
        start = small_font.render("Нажмите SPACE для начала", True, WHITE)
        screen.blit(start, (WIDTH//2 - start.get_width()//2, 300))
        
        stats = small_font.render(f"Всего монет: {save_data['total_coins']} | Убито зомби: {save_data['total_kills']} | Макс волна: {save_data['max_wave']}", True, YELLOW)
        screen.blit(stats, (WIDTH//2 - stats.get_width()//2, 400))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                running = False
                
        clock.tick(FPS)

# === Основная игра ===
def main():
    main_menu()
    
    # Выбор персонажа
    players = [
        Player(WIDTH//2, HEIGHT//2, "Солдат", GREEN, 5, 120, 12, 300),
        Player(WIDTH//2, HEIGHT//2, "Снайпер", CYAN, 4, 80, 18, 800),
        Player(WIDTH//2, HEIGHT//2, "Берсерк", RED, 6, 100, 8, 150)
    ]
    selected = 0
    choosing = True
    font = pygame.font.SysFont("Arial", 36)
    small_font = pygame.font.SysFont("Arial", 24)

    while choosing:
        screen.fill(BLACK)
        title = font.render("Выберите персонажа:", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))

        for i, p in enumerate(players):
            color = WHITE if i == selected else GRAY
            name = small_font.render(f"{p.name} — {p.health} HP | Скорость: {p.speed}", True, color)
            screen.blit(name, (WIDTH//2 - name.get_width()//2, 200 + i * 50))

        instruction = small_font.render("Используйте W/S для выбора, SPACE для подтверждения", True, GRAY)
        screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, 400))

        pygame.display.flip()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    selected = (selected - 1) % len(players)
                if event.key == pygame.K_s:
                    selected = (selected + 1) % len(players)
                if event.key == pygame.K_SPACE:
                    choosing = False

    player = players[selected]
    save_data = load_data()

    # === Инициализация игры ===
    zombies = [Zombie(player.x, player.y, 1) for _ in range(5)]
    zombie_bullets = []
    particles = []
    chests = []
    wave = 1
    last_wave_time = pygame.time.get_ticks()
    game_over = False
    last_achievement_check = 0
    total_kills = 0

    # === Основной игровой цикл ===
    while not game_over:
        screen.fill(BLACK)
        keys = pygame.key.get_pressed()
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_data["total_coins"] += player.coins
                save_data["total_kills"] += total_kills
                save_data["max_wave"] = max(save_data["max_wave"], wave)
                save_data(save_data)
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:  # Кнопка навыков
                    skill_menu(player)
                if event.key == pygame.K_TAB:  # Магазин
                    shop_menu(player, wave)

        # Обновление игрока
        player.update(keys, zombie_bullets)

        # Проверка попаданий
        for bullet in player.bullets[:]:
            bullet_rect = pygame.Rect(bullet[0] - BULLET_SIZE, bullet[1] - BULLET_SIZE, 
                                       BULLET_SIZE*2, BULLET_SIZE*2)
            for zombie in zombies[:]:
                zombie_rect = pygame.Rect(zombie.x - zombie.size//2, zombie.y - zombie.size//2,
                                           zombie.size, zombie.size)
                if bullet_rect.colliderect(zombie_rect):
                    if bullet in player.bullets:
                        player.bullets.remove(bullet)
                    damage = bullet[3] if len(bullet) > 3 else player.current_weapon["damage"]
                    if zombie.take_damage(damage):
                        player.score += 10 * (5 if zombie.is_boss else 1)
                        player.coins += 20 if zombie.is_boss else 10
                        player.add_exp(20 if zombie.is_boss else 10)
                        total_kills += 1
                        if zombie.is_boss:
                            chests.append(Chest(zombie.x, zombie.y))
                        zombies.remove(zombie)
                        for _ in range(15):
                            particles.append(Particle(zombie.x, zombie.y, GOLD if zombie.is_boss else YELLOW, 40))
                    break

        # Обновление зомби
        for zombie in zombies[:]:
            result = zombie.update(player.x, player.y, zombie_bullets)
            if result == "dead":
                player.score += 10
                player.coins += 10
                player.add_exp(10)
                total_kills += 1
                zombies.remove(zombie)
                for _ in range(8):
                    particles.append(Particle(zombie.x, zombie.y, YELLOW, 40))
            elif result == "attack":
                player.take_damage(15 if zombie.is_boss else 5 + wave//2)

        # Обновление питомца
        if player.pet:
            player.pet.update(player.x, player.y, zombies)

        # Обновление пуль зомби
        for bullet in zombie_bullets[:]:
            bullet[0] += ZOMBIE_BULLET_SPEED * math.cos(math.radians(-bullet[2]))
            bullet[1] += ZOMBIE_BULLET_SPEED * math.sin(math.radians(-bullet[2]))
            if not (0 <= bullet[0] <= WIDTH and 0 <= bullet[1] <= HEIGHT):
                zombie_bullets.remove(bullet)

        # Обновление сундуков
        for chest in chests[:]:
            if math.hypot(chest.x - player.x, chest.y - player.y) < 40:
                reward = chest.open(player)
                for _ in range(20):
                    particles.append(Particle(chest.x, chest.y, GOLD, 30))
                chests.remove(chest)

        # Обновление частиц
        for p in particles[:]:
            if not p.update():
                particles.remove(p)

        # Спавн новой волны
        if current_time - last_wave_time > WAVE_INTERVAL:
            wave += 1
            last_wave_time = current_time
            
            # Босс каждые 10 волн
            if wave % BOSS_WAVE_INTERVAL == 0:
                zombies.append(Zombie(player.x, player.y, wave, True))
                for _ in range(50):
                    particles.append(Particle(player.x, player.y, GOLD, 50))
            else:
                new_zombies_count = 5 + wave // 2
                for _ in range(new_zombies_count):
                    zombies.append(Zombie(player.x, player.y, wave))

        # Проверка достижений
        if current_time - last_achievement_check > 1000:
            for ach_id, ach in ACHIEVEMENTS.items():
                if ach_id not in save_data["achievements"] and ach["condition"](save_data):
                    save_data["achievements"].append(ach_id)
                    player.coins += ach["reward"]
                    for _ in range(30):
                        particles.append(Particle(WIDTH//2, HEIGHT//2, GOLD, 60))
            last_achievement_check = current_time

        # Проверка проигрыша
        if player.health <= 0:
            game_over = True
            break

        # Отрисовка
        player.draw()
        if player.pet:
            player.pet.draw()
        for zombie in zombies:
            zombie.draw()
        for chest in chests:
            chest.draw()
        for bullet in zombie_bullets:
            pygame.draw.circle(screen, RED, (int(bullet[0]), int(bullet[1])), BULLET_SIZE)
        for p in particles:
            p.draw()

        # Интерфейс
        ui_font = pygame.font.SysFont("Arial", 20)
        score_text = ui_font.render(f"Счёт: {player.score}", True, WHITE)
        coins_text = ui_font.render(f"💰 {player.coins}", True, YELLOW)
        wave_text = ui_font.render(f"Волна: {wave}", True, WHITE)
        health_text = ui_font.render(f"❤️ {player.health}/{player.max_health}", True, GREEN)
        weapon_text = ui_font.render(f"⚔️ {player.current_weapon['name']}", True, player.current_weapon["color"])
        level_text = ui_font.render(f"Уровень: {player.level} ({player.exp}/{player.exp_to_next})", True, CYAN)
        skill_text = ui_font.render(f"Очки навыков: {player.skill_points}", True, PURPLE)
        kills_text = ui_font.render(f"Убито: {total_kills}", True, WHITE)
        
        if player.ultimate_cooldown > 0:
            ult_text = ui_font.render(f"Ультимейт: {player.ultimate_cooldown//60}с", True, RED)
            screen.blit(ult_text, (WIDTH - 150, 60))

        screen.blit(score_text, (10, 10))
        screen.blit(coins_text, (10, 35))
        screen.blit(wave_text, (10, 60))
        screen.blit(health_text, (10, 85))
        screen.blit(weapon_text, (10, 110))
        screen.blit(level_text, (10, 135))
        screen.blit(skill_text, (10, 160))
        screen.blit(kills_text, (10, 185))

        # Подсказки
        hint1 = ui_font.render("T - навыки | TAB - магазин | E - ультимейт", True, GRAY)
        screen.blit(hint1, (WIDTH//2 - hint1.get_width()//2, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(FPS)

       # Сохранение
    game_data = load_data()  # загружаем данные
    game_data["total_coins"] += player.coins
    game_data["total_kills"] += total_kills
    game_data["max_wave"] = max(game_data["max_wave"], wave)
    save_data(game_data)  # сохраняем данные

    # === Экран Game Over ===
    while True:
        screen.fill(BLACK)
        game_over_text = font.render("ИГРА ОКОНЧЕНА!", True, RED)
        score_text = small_font.render(f"Счёт: {player.score}", True, WHITE)
        coins_text = small_font.render(f"Монет: {player.coins}", True, YELLOW)
        kills_text = small_font.render(f"Убито зомби: {total_kills}", True, WHITE)
        wave_text = small_font.render(f"Волна: {wave}", True, WHITE)
        level_text = small_font.render(f"Уровень: {player.level}", True, CYAN)
        restart_text = small_font.render("Нажмите R для перезапуска или ESC для выхода", True, GRAY)
        
        screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 150))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 80))
        screen.blit(coins_text, (WIDTH//2 - coins_text.get_width()//2, HEIGHT//2 - 50))
        screen.blit(kills_text, (WIDTH//2 - kills_text.get_width()//2, HEIGHT//2 - 20))
        screen.blit(wave_text, (WIDTH//2 - wave_text.get_width()//2, HEIGHT//2 + 10))
        screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, HEIGHT//2 + 40))
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 100))
        
        pygame.display.flip()
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

if __name__ == "__main__":
    while True:
        main()