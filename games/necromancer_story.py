import pygame
import random
import sys
import math
import json
import os
from datetime import datetime
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 700
FPS = 60
GRAVITY = 0.8
JUMP_POWER = -12
WORLD_WIDTH = 5000  # Увеличен мир в 2 раза

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
DARK_RED = (150, 0, 0)
DARK_PURPLE = (75, 0, 130)
PURPLE = (128, 0, 128)
LIGHT_PURPLE = (200, 150, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
DARK_GREEN = (0, 100, 0)
LIGHT_BLUE = (173, 216, 230)
PINK = (255, 192, 203)
DARK_BLUE = (0, 0, 100)
LIME = (50, 205, 50)
TEAL = (0, 128, 128)
CORAL = (255, 127, 80)

screen = None
clock = None
font = None
big_font = None
title_font = None
small_font = None
huge_font = None

# === ДОСТИЖЕНИЯ ===
ACHIEVEMENTS = {
    "first_kill": {"name": "Первая кровь", "desc": "Убейте первого врага", "reward": 50, "unlocked": False},
    "summoner": {"name": "Призыватель", "desc": "Призовите 10 миньонов", "reward": 100, "unlocked": False, "count": 0, "need": 10},
    "master_summoner": {"name": "Мастер призыва", "desc": "Призовите 50 миньонов", "reward": 500, "unlocked": False, "count": 0, "need": 50},
    "killer": {"name": "Убийца", "desc": "Убейте 20 врагов", "reward": 150, "unlocked": False, "count": 0, "need": 20},
    "master_killer": {"name": "Мастер убийств", "desc": "Убейте 100 врагов", "reward": 1000, "unlocked": False, "count": 0, "need": 100},
    "wave_5": {"name": "Выживший", "desc": "Пройдите 5 волн", "reward": 200, "unlocked": False},
    "wave_10": {"name": "Ветеран", "desc": "Пройдите 10 волн", "reward": 500, "unlocked": False},
    "wave_20": {"name": "Легенда", "desc": "Пройдите 20 волн", "reward": 2000, "unlocked": False},
    "rich": {"name": "Богач", "desc": "Соберите 1000 душ", "reward": 300, "unlocked": False},
    "millionaire": {"name": "Миллионер", "desc": "Соберите 10000 душ", "reward": 5000, "unlocked": False},
    "max_skill": {"name": "Мастер навыков", "desc": "Улучшите любой навык до максимума", "reward": 500, "unlocked": False},
    "perfect": {"name": "Идеал", "desc": "Повысьте уровень до 50", "reward": 10000, "unlocked": False},
}

# === ЗВУКИ (заглушка) ===
try:
    pygame.mixer.init()
    sound_attack = pygame.mixer.Sound("assets/attack.wav")
    sound_summon = pygame.mixer.Sound("assets/summon.wav")
    sound_levelup = pygame.mixer.Sound("assets/levelup.wav")
    sound_chest = pygame.mixer.Sound("assets/chest.wav")
    sound_skill = pygame.mixer.Sound("assets/skill.wav")
except:
    class DummySound:
        def play(self): pass
    sound_attack = sound_summon = sound_levelup = sound_chest = sound_skill = DummySound()

# === СИСТЕМА СОХРАНЕНИЯ ===
SAVE_FILE = "necromancer_save.json"

def save_game(player, wave, kills, achievements):
    data = {
        "level": player.level,
        "exp": player.exp,
        "souls": player.souls,
        "max_health": player.max_health,
        "max_mana": player.max_mana,
        "wave": wave,
        "kills": kills,
        "summons": player.summons,
        "critical_chance": player.critical_chance,
        "critical_damage": player.critical_damage,
        "skills": {
            "raise_dead": player.skills["raise_dead"]["level"],
            "shadow_bolt": player.skills["shadow_bolt"]["level"],
            "dark_shield": player.skills["dark_shield"]["level"],
            "soul_steal": player.skills["soul_steal"]["level"],
            "blood_lust": player.skills["blood_lust"]["level"],
        },
        "achievements": achievements,
        "pet": player.pet_type if hasattr(player, 'pet_type') else None,
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)
    return True

def load_game(player):
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
        player.level = data["level"]
        player.exp = data["exp"]
        player.souls = data["souls"]
        player.max_health = data["max_health"]
        player.health = player.max_health
        player.max_mana = data["max_mana"]
        player.mana = player.max_mana
        player.summons = data.get("summons", 0)
        player.critical_chance = data.get("critical_chance", 10)
        player.critical_damage = data.get("critical_damage", 50)
        player.skills["raise_dead"]["level"] = data["skills"]["raise_dead"]
        player.skills["shadow_bolt"]["level"] = data["skills"]["shadow_bolt"]
        player.skills["dark_shield"]["level"] = data["skills"]["dark_shield"]
        player.skills["soul_steal"]["level"] = data["skills"]["soul_steal"]
        player.skills["blood_lust"]["level"] = data["skills"]["blood_lust"]
        return data["wave"], data["kills"], data.get("achievements", {})
    return 1, 0, {}

# === ТЕКСТ УРОНА ===
class DamageText:
    def __init__(self, x, y, damage, is_critical=False, is_heal=False):
        self.x = x
        self.y = y
        self.damage = damage
        self.is_critical = is_critical
        self.is_heal = is_heal
        self.lifetime = 30
        
    def update(self):
        self.lifetime -= 1
        self.y -= 1
        return self.lifetime > 0
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        if small_font:
            if self.is_heal:
                color = GREEN
                text = small_font.render(f"+{self.damage}", True, color)
            else:
                color = GOLD if self.is_critical else RED
                text = small_font.render(str(self.damage), True, color)
            screen.blit(text, (screen_x, screen_y))

# === ПАРТИКЛЫ ===
class Particle:
    def __init__(self, x, y, color, velocity=None, lifetime=30, size=3):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        if velocity:
            self.vx, self.vy = velocity
        else:
            self.vx = random.uniform(-3, 3)
            self.vy = random.uniform(-3, 3)
            
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        alpha = self.lifetime / self.max_lifetime
        size = max(1, int(self.size * alpha))
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), size)

# === ПИТОМЕЦ ===
class Pet:
    def __init__(self, pet_type, player):
        self.type = pet_type
        self.player = player
        self.x = player.x
        self.y = player.y
        self.attack_cooldown = 0
        
        pets_data = {
            "bat": {"damage": 10, "speed": 4, "color": DARK_PURPLE, "icon": "🦇"},
            "wolf": {"damage": 20, "speed": 3, "color": GRAY, "icon": "🐺"},
            "raven": {"damage": 15, "speed": 5, "color": BLACK, "icon": "🐦"},
            "dragonling": {"damage": 35, "speed": 2.5, "color": RED, "icon": "🐉"},
        }
        self.data = pets_data.get(pet_type, pets_data["bat"])
        
    def update(self, enemies):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        # Следует за игроком
        self.x = self.player.x + 40
        self.y = self.player.y - 20
        
        # Атакует ближайшего врага
        if self.attack_cooldown == 0 and enemies:
            nearest = min(enemies, key=lambda e: abs(e.x - self.x))
            if abs(nearest.x - self.x) < 150:
                nearest.health -= self.data["damage"]
                self.attack_cooldown = 60
                return True
        return False
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.circle(screen, self.data["color"], (int(screen_x), int(screen_y)), 12)
        if small_font:
            icon = small_font.render(self.data["icon"], True, WHITE)
            screen.blit(icon, (screen_x - 8, screen_y - 8))

# === СУНДУК ===
class Chest:
    def __init__(self, x, y, chest_type="normal"):
        self.x = x
        self.y = y
        self.type = chest_type
        self.opened = False
        
        chests_data = {
            "normal": {"color": GOLD, "souls": (20, 80)},
            "golden": {"color": YELLOW, "souls": (100, 300)},
            "legendary": {"color": PURPLE, "souls": (300, 800)},
            "cursed": {"color": DARK_RED, "souls": (-50, -20), "damage": 30},
        }
        self.data = chests_data.get(chest_type, chests_data["normal"])
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.rect(screen, self.data["color"], (screen_x - 15, screen_y - 15, 30, 30))
        if not self.opened:
            pygame.draw.line(screen, BLACK, (screen_x - 10, screen_y), (screen_x + 10, screen_y), 3)
            if self.type == "legendary":
                pygame.draw.circle(screen, GOLD, (screen_x, screen_y - 5), 5)
            elif self.type == "cursed":
                pygame.draw.circle(screen, BLACK, (screen_x, screen_y - 5), 5)
            
    def open(self, player):
        if not self.opened:
            self.opened = True
            if self.type == "cursed":
                player.health -= self.data["damage"]
                return -self.data["damage"], self.type
            else:
                souls = random.randint(*self.data["souls"])
                player.souls += souls
                return souls, self.type
        return 0, None

# === АЛТАРЬ ===
class Altar:
    def __init__(self, x, y, altar_type="health"):
        self.x = x
        self.y = y
        self.type = altar_type
        self.used = False
        
        altars_data = {
            "health": {"cost": 50, "bonus": 25, "color": RED, "text": "Здоровье +25"},
            "mana": {"cost": 40, "bonus": 20, "color": BLUE, "text": "Мана +20"},
            "crit": {"cost": 100, "bonus": 5, "color": GOLD, "text": "Шанс крита +5%"},
            "speed": {"cost": 80, "bonus": 0.5, "color": CYAN, "text": "Скорость +0.5"},
        }
        self.data = altars_data.get(altar_type, altars_data["health"])
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        color = self.data["color"] if not self.used else GRAY
        pygame.draw.rect(screen, color, (screen_x - 20, screen_y - 25, 40, 50))
        pygame.draw.circle(screen, WHITE, (screen_x, screen_y - 15), 10)
        if self.type == "health":
            pygame.draw.circle(screen, RED, (screen_x, screen_y - 15), 5)
        elif self.type == "mana":
            pygame.draw.circle(screen, BLUE, (screen_x, screen_y - 15), 5)
        elif self.type == "crit":
            pygame.draw.circle(screen, GOLD, (screen_x, screen_y - 15), 5)
        
    def interact(self, player):
        if not self.used and player.souls >= self.data["cost"]:
            player.souls -= self.data["cost"]
            if self.type == "health":
                player.max_health += self.data["bonus"]
                player.health = player.max_health
            elif self.type == "mana":
                player.max_mana += self.data["bonus"]
                player.mana = player.max_mana
            elif self.type == "crit":
                player.critical_chance += self.data["bonus"]
            elif self.type == "speed":
                player.speed += self.data["bonus"]
            self.used = True
            return self.type, self.data["bonus"]
        return None, 0

# === ИГРОК (НЕКРОМАНТ) ===
class Necromancer:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.health = 100
        self.max_health = 100
        self.mana = 100
        self.max_mana = 100
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        self.souls = 150
        self.speed = 5
        self.invincible_timer = 0
        self.attack_cooldown = 0
        self.cast_cooldown = 0
        self.kills = 0
        self.summons = 0
        self.critical_chance = 10
        self.critical_damage = 50
        self.pet_type = None
        self.pet = None
        self.blood_lust_timer = 0
        self.blood_lust_mult = 1
        
        # НОВЫЕ НАВЫКИ
        self.skills = {
            "raise_dead": {"level": 1, "cost": 20, "cooldown": 60, "name": "Поднятие мертвецов", "max_level": 10, "upgrade_cost": 30, "icon": "💀"},
            "shadow_bolt": {"level": 1, "cost": 15, "cooldown": 30, "damage": 25, "name": "Теневой сгусток", "max_level": 10, "upgrade_cost": 40, "icon": "🔮"},
            "dark_shield": {"level": 1, "cost": 30, "cooldown": 180, "duration": 300, "name": "Тёмный щит", "max_level": 5, "upgrade_cost": 50, "icon": "🛡️"},
            "soul_steal": {"level": 1, "cost": 25, "cooldown": 120, "damage": 30, "name": "Кража душ", "max_level": 5, "upgrade_cost": 60, "icon": "💀✨"},
            "blood_lust": {"level": 1, "cost": 40, "cooldown": 300, "duration": 600, "name": "Кровавая жажда", "max_level": 5, "upgrade_cost": 80, "icon": "🩸"},
        }
        
    def upgrade_skill(self, skill_name):
        skill = self.skills.get(skill_name)
        if skill and skill["level"] < skill["max_level"] and self.souls >= skill["upgrade_cost"]:
            self.souls -= skill["upgrade_cost"]
            skill["level"] += 1
            if skill_name == "shadow_bolt":
                skill["damage"] += 10
            elif skill_name == "dark_shield":
                skill["duration"] += 60
            elif skill_name == "raise_dead":
                skill["cost"] = max(10, skill["cost"] - 2)
            elif skill_name == "soul_steal":
                skill["damage"] += 8
                skill["cost"] = max(15, skill["cost"] - 2)
            elif skill_name == "blood_lust":
                skill["duration"] += 60
            return True
        return False
        
    def move(self, dx):
        current_speed = self.speed * (1.5 if self.blood_lust_timer > 0 else 1)
        self.vel_x = dx * current_speed
        self.facing_right = dx > 0 if dx != 0 else self.facing_right
        
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            
    def update(self, platforms):
        self.vel_y += GRAVITY
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.x = max(20, min(WORLD_WIDTH - 20, self.x))
        
        if self.y > HEIGHT + 100:
            self.health = 0
            return True
            
        self.on_ground = False
        for platform in platforms:
            if self.collide(platform):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = platform.y + platform.height
                    self.vel_y = 0
                    
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.cast_cooldown > 0:
            self.cast_cooldown -= 1
        if self.blood_lust_timer > 0:
            self.blood_lust_timer -= 1
            if self.blood_lust_timer <= 0:
                self.blood_lust_mult = 1
            
        if self.mana < self.max_mana:
            self.mana += 0.3
            
        # Обновление питомца
        if self.pet:
            self.pet.update(self.target_enemies if hasattr(self, 'target_enemies') else [])
            
        return False
        
    def collide(self, platform):
        return (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y)
                
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            actual_damage = damage // 2 if self.blood_lust_timer > 0 else damage
            self.health -= actual_damage
            self.invincible_timer = 60
            return self.health <= 0
        return False
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.15)
        self.max_health += 15
        self.health = self.max_health
        self.max_mana += 10
        self.mana = self.max_mana
        self.critical_chance += 1
        sound_levelup.play()
        
    def cast_skill(self, skill_name, targets):
        skill = self.skills.get(skill_name)
        if skill and self.mana >= skill["cost"] and self.cast_cooldown <= 0:
            self.mana -= skill["cost"]
            self.cast_cooldown = skill["cooldown"]
            return skill
        return None
        
    def cast_soul_steal(self, targets):
        skill = self.cast_skill("soul_steal", targets)
        if skill and targets:
            for target in targets[:3]:
                damage = skill["damage"] * skill["level"]
                final_damage, is_critical = self.get_damage_with_crit(damage)
                target.health -= final_damage
                if target.health <= 0:
                    self.souls += target.soul_reward * 2
                return final_damage, is_critical, len(targets)
        return 0, False, 0
        
    def cast_blood_lust(self):
        skill = self.cast_skill("blood_lust", None)
        if skill:
            self.blood_lust_timer = skill["duration"] * skill["level"]
            self.blood_lust_mult = 1.5
            return True
        return False
        
    def get_damage_with_crit(self, base_damage):
        damage = base_damage * self.blood_lust_mult
        if random.randint(1, 100) <= self.critical_chance:
            return int(damage * (1 + self.critical_damage / 100)), True
        return int(damage), False
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Эффект кровавой жажды
        if self.blood_lust_timer > 0:
            pygame.draw.circle(screen, RED, (screen_x, screen_y - 20), 25, 3)
        
        pygame.draw.rect(screen, DARK_PURPLE, (screen_x - self.width//2, screen_y - self.height, self.width, self.height))
        
        pygame.draw.polygon(screen, PURPLE, [
            (screen_x - self.width//2 - 5, screen_y - self.height + 10),
            (screen_x - self.width//2, screen_y - self.height),
            (screen_x - self.width//2 - 10, screen_y - 5)
        ])
        
        eye_color = RED if self.mana > 50 else ORANGE
        pygame.draw.circle(screen, eye_color, (screen_x - 8, screen_y - self.height + 12), 4)
        pygame.draw.circle(screen, eye_color, (screen_x + 8, screen_y - self.height + 12), 4)
        
        pygame.draw.line(screen, BROWN, (screen_x + 15, screen_y - self.height + 10), 
                        (screen_x + 35, screen_y - self.height - 10), 5)
        pygame.draw.circle(screen, PURPLE, (screen_x + 35, screen_y - self.height - 10), 8)
        
        bar_width = 60
        hp_ratio = self.health / self.max_health
        mp_ratio = self.mana / self.max_mana
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width, 6))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width * hp_ratio, 6))
        pygame.draw.rect(screen, BLUE, (screen_x - bar_width//2, screen_y - self.height - 9, bar_width, 4))
        pygame.draw.rect(screen, CYAN, (screen_x - bar_width//2, screen_y - self.height - 9, bar_width * mp_ratio, 4))
        
        exp_ratio = self.exp / self.exp_to_next
        pygame.draw.rect(screen, GOLD, (screen_x - bar_width//2, screen_y - self.height - 4, bar_width * exp_ratio, 3))

# === МИНИОН ===
class Minion:
    def __init__(self, x, y, minion_type="skeleton", level=1):
        self.x = x
        self.y = y
        self.type = minion_type
        self.level = level
        self.width = 25
        self.height = 35
        
        stats = {
            "skeleton": {"health": 50, "damage": 15, "speed": 2, "color": GRAY, "icon": "💀", "desc": "Базовый воин"},
            "zombie": {"health": 80, "damage": 20, "speed": 1.5, "color": DARK_GREEN, "icon": "🧟", "desc": "Живучий танк"},
            "ghost": {"health": 40, "damage": 12, "speed": 3, "color": LIGHT_PURPLE, "icon": "👻", "desc": "Быстрый ассасин"},
            "skeleton_archer": {"health": 45, "damage": 18, "speed": 2.2, "color": SILVER, "icon": "🏹", "desc": "Дальний бой"},
            "death_knight": {"health": 120, "damage": 30, "speed": 1.2, "color": DARK_RED, "icon": "⚔️", "desc": "Элитный воин"},
            "lich": {"health": 90, "damage": 25, "speed": 1.8, "color": PURPLE, "icon": "🧙", "desc": "Магический урон"},
            "vampire": {"health": 70, "damage": 22, "speed": 2.5, "color": DARK_RED, "icon": "🧛", "desc": "Вампиризм"},
        }
        
        s = stats.get(minion_type, stats["skeleton"])
        self.health = s["health"] + level * 10
        self.max_health = self.health
        self.damage = s["damage"] + level * 3
        self.speed = s["speed"]
        self.color = s["color"]
        self.icon = s["icon"]
        self.desc = s["desc"]
            
        self.target = None
        self.attack_cooldown = 0
        self.vel_y = 0
        self.on_ground = False
        self.critical_chance = 5
        
    def update(self, enemies, platforms):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        if not self.target or self.target.health <= 0:
            self.find_target(enemies)
            
        if self.target:
            dx = self.target.x - self.x
            if abs(dx) > 10:
                self.x += self.speed * (1 if dx > 0 else -1)
                
            if abs(dx) < 30 and self.attack_cooldown == 0:
                damage = self.damage
                if random.randint(1, 100) <= self.critical_chance:
                    damage *= 2
                self.target.health -= damage
                self.attack_cooldown = 60
                
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        self.on_ground = False
        for platform in platforms:
            if (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                    
    def find_target(self, enemies):
        nearest = None
        min_dist = 300
        for enemy in enemies:
            dist = abs(self.x - enemy.x)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        self.target = nearest
        
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height, self.width, self.height))
        
        pygame.draw.circle(screen, RED, (screen_x - 7, screen_y - self.height + 8), 3)
        pygame.draw.circle(screen, RED, (screen_x + 7, screen_y - self.height + 8), 3)
        
        if small_font:
            icon_text = small_font.render(self.icon, True, WHITE)
            screen.blit(icon_text, (screen_x - 8, screen_y - self.height - 5))
        
        bar_width = 30
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 10, bar_width, 3))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 10, bar_width * hp_ratio, 3))

# === ВРАГ ===
class Enemy:
    def __init__(self, x, y, enemy_type, wave=1):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.wave = wave
        self.width = 30
        self.height = 40
        
        stats = {
            "knight": {"health": 100, "damage": 15, "speed": 1.5, "color": SILVER, "icon": "⚔️", "exp": 50, "souls": 10, "desc": "Обычный рыцарь"},
            "archer": {"health": 70, "damage": 12, "speed": 2, "color": GREEN, "icon": "🏹", "exp": 40, "souls": 8, "desc": "Стреляет издалека"},
            "mage": {"health": 80, "damage": 20, "speed": 1.8, "color": BLUE, "icon": "🔮", "exp": 60, "souls": 12, "desc": "Магические атаки"},
            "boss": {"health": 500, "damage": 30, "speed": 1.2, "color": DARK_RED, "icon": "👑", "exp": 500, "souls": 150, "desc": "Могучий босс"},
            "dark_knight": {"health": 200, "damage": 25, "speed": 1.6, "color": BLACK, "icon": "🗡️", "exp": 150, "souls": 40, "desc": "Тёмный воин"},
            "dragon": {"health": 800, "damage": 50, "speed": 1, "color": RED, "icon": "🐉", "exp": 1000, "souls": 300, "desc": "Легендарный дракон"},
            "necromancer": {"health": 150, "damage": 18, "speed": 1.4, "color": PURPLE, "icon": "🧙", "exp": 200, "souls": 60, "desc": "Вражеский некромант"},
            "assassin": {"health": 60, "damage": 35, "speed": 3, "color": BLACK, "icon": "🗡️", "exp": 80, "souls": 20, "desc": "Быстрый убийца"},
        }
        
        s = stats.get(enemy_type, stats["knight"])
        self.health = s["health"] + wave * 15
        self.max_health = self.health
        self.damage = s["damage"] + wave // 5
        self.speed = s["speed"]
        self.color = s["color"]
        self.icon = s["icon"]
        self.exp_reward = s["exp"] + wave * 8
        self.soul_reward = s["souls"] + wave // 2
        self.desc = s["desc"]
            
        self.target = None
        self.attack_cooldown = 0
        self.vel_y = 0
        self.on_ground = False
        self.projectiles = []
        
    def update(self, player, minions, platforms):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        if not self.target or self.target.health <= 0:
            self.find_target(player, minions)
            
        if self.target:
            dx = self.target.x - self.x
            if abs(dx) > 20:
                self.x += self.speed * (1 if dx > 0 else -1)
                
            if abs(dx) < 40 and self.attack_cooldown == 0:
                if self.type in ["archer", "mage", "necromancer"]:
                    self.projectiles.append(Projectile(self.x, self.y - 20, self.target.x, self.target.y - 20, self.damage))
                    self.attack_cooldown = 60
                else:
                    self.target.health -= self.damage
                    self.attack_cooldown = 60
                    
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        self.on_ground = False
        for platform in platforms:
            if (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                    
        for proj in self.projectiles[:]:
            proj.update()
            if proj.active:
                if (abs(proj.x - player.x) < 20 and abs(proj.y - player.y) < 30):
                    player.health -= proj.damage
                    proj.active = False
                    self.projectiles.remove(proj)
            else:
                self.projectiles.remove(proj)
                    
    def find_target(self, player, minions):
        self.target = player
        if player.health <= 0:
            for m in minions:
                if m.health > 0:
                    self.target = m
                    break
                    
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height, self.width, self.height))
        
        if small_font:
            icon_text = small_font.render(self.icon, True, WHITE)
            screen.blit(icon_text, (screen_x - 8, screen_y - self.height - 5))
        
        pygame.draw.rect(screen, DARK_GRAY, (screen_x - 12, screen_y - self.height - 5, 24, 10))
        
        bar_width = 40
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width, 4))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width * hp_ratio, 4))

# === СНАРЯД ===
class Projectile:
    def __init__(self, x, y, target_x, target_y, damage):
        self.x = x
        self.y = y
        self.target_x = target_x
        self.target_y = target_y
        self.damage = damage
        self.speed = 8
        self.active = True
        
        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.vx = self.speed * dx / dist
            self.vy = self.speed * dy / dist
        else:
            self.vx = self.vy = 0
            
    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < 0 or self.x > WIDTH or self.y < 0 or self.y > HEIGHT:
            self.active = False
            
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.circle(screen, RED, (int(screen_x), int(screen_y)), 5)

# === ПЛАТФОРМА ===
class Platform:
    def __init__(self, x, y, width, height, color=GRAY):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.special = False
        self.special_type = None
        
    def make_special(self, special_type):
        self.special = True
        self.special_type = special_type
        if special_type == "heal":
            self.color = GREEN
        elif special_type == "mana":
            self.color = BLUE
        elif special_type == "speed":
            self.color = CYAN
            
    def draw(self, camera_x, camera_y, screen):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.rect(screen, self.color, (screen_x, screen_y, self.width, self.height))
        pygame.draw.rect(screen, DARK_GRAY, (screen_x, screen_y, self.width, 3))

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self, player):
        self.player = player
        self.message = ""
        self.message_timer = 0
        self.damage_texts = []
        self.particles = []
        self.show_skill_menu = False
        self.show_achievements = False
        self.selected_skill = 0
        self.achievements = {}
        
    def add_damage_text(self, x, y, damage, is_critical=False, is_heal=False):
        self.damage_texts.append(DamageText(x, y, damage, is_critical, is_heal))
        
    def add_particle(self, x, y, color, size=3):
        self.particles.append(Particle(x, y, color, lifetime=30, size=size))
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def update(self):
        for text in self.damage_texts[:]:
            if not text.update():
                self.damage_texts.remove(text)
        for particle in self.particles[:]:
            if not particle.update():
                self.particles.remove(particle)
                
    def check_achievements(self, player, wave):
        updated = []
        # Достижения за убийства
        if not self.achievements.get("first_kill", {}).get("unlocked", False) and player.kills >= 1:
            self.unlock_achievement("first_kill", player)
            updated.append("first_kill")
        if not self.achievements.get("killer", {}).get("unlocked", False) and player.kills >= 20:
            self.unlock_achievement("killer", player)
            updated.append("killer")
        if not self.achievements.get("master_killer", {}).get("unlocked", False) and player.kills >= 100:
            self.unlock_achievement("master_killer", player)
            updated.append("master_killer")
            
        # Достижения за призывы
        if not self.achievements.get("summoner", {}).get("unlocked", False) and player.summons >= 10:
            self.unlock_achievement("summoner", player)
            updated.append("summoner")
        if not self.achievements.get("master_summoner", {}).get("unlocked", False) and player.summons >= 50:
            self.unlock_achievement("master_summoner", player)
            updated.append("master_summoner")
            
        # Достижения за волны
        if not self.achievements.get("wave_5", {}).get("unlocked", False) and wave >= 5:
            self.unlock_achievement("wave_5", player)
            updated.append("wave_5")
        if not self.achievements.get("wave_10", {}).get("unlocked", False) and wave >= 10:
            self.unlock_achievement("wave_10", player)
            updated.append("wave_10")
        if not self.achievements.get("wave_20", {}).get("unlocked", False) and wave >= 20:
            self.unlock_achievement("wave_20", player)
            updated.append("wave_20")
            
        # Достижения за души
        if not self.achievements.get("rich", {}).get("unlocked", False) and player.souls >= 1000:
            self.unlock_achievement("rich", player)
            updated.append("rich")
        if not self.achievements.get("millionaire", {}).get("unlocked", False) and player.souls >= 10000:
            self.unlock_achievement("millionaire", player)
            updated.append("millionaire")
            
        # Достижение за уровень
        if not self.achievements.get("perfect", {}).get("unlocked", False) and player.level >= 50:
            self.unlock_achievement("perfect", player)
            updated.append("perfect")
            
        return updated
        
    def unlock_achievement(self, ach_id, player):
        ach = ACHIEVEMENTS[ach_id]
        ach["unlocked"] = True
        player.souls += ach["reward"]
        self.add_particle(player.x, player.y, GOLD, 5)
        self.show_message(f"🏆 ДОСТИЖЕНИЕ: {ach['name']} +{ach['reward']} душ!", GOLD)
        sound_chest.play()
        
    def load_achievements(self, saved):
        for ach_id, data in saved.items():
            if ach_id in ACHIEVEMENTS:
                ACHIEVEMENTS[ach_id]["unlocked"] = data.get("unlocked", False)
                ACHIEVEMENTS[ach_id]["count"] = data.get("count", 0)
        self.achievements = ACHIEVEMENTS.copy()
                
    def draw_skill_menu(self, screen):
        if not self.show_skill_menu:
            return
            
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(230)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        if title_font:
            title = title_font.render("УЛУЧШЕНИЕ НАВЫКОВ", True, GOLD)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        
        skills = [
            ("1", "Поднятие мертвецов", self.player.skills["raise_dead"]["level"], 
             self.player.skills["raise_dead"]["max_level"], 
             self.player.skills["raise_dead"]["upgrade_cost"],
             "Уменьшает стоимость призыва на 2", "💀"),
            ("2", "Теневой сгусток", self.player.skills["shadow_bolt"]["level"], 
             self.player.skills["shadow_bolt"]["max_level"], 
             self.player.skills["shadow_bolt"]["upgrade_cost"],
             f"+10 к урону (сейчас {20 + self.player.skills['shadow_bolt']['level'] * 10})", "🔮"),
            ("3", "Тёмный щит", self.player.skills["dark_shield"]["level"], 
             self.player.skills["dark_shield"]["max_level"], 
             self.player.skills["dark_shield"]["upgrade_cost"],
             f"+1 сек длительности", "🛡️"),
            ("4", "Кража душ", self.player.skills["soul_steal"]["level"], 
             self.player.skills["soul_steal"]["max_level"], 
             self.player.skills["soul_steal"]["upgrade_cost"],
             f"+8 к урону, крадёт души", "💀✨"),
            ("5", "Кровавая жажда", self.player.skills["blood_lust"]["level"], 
             self.player.skills["blood_lust"]["max_level"], 
             self.player.skills["blood_lust"]["upgrade_cost"],
             f"+1 сек к длительности берсерка", "🩸"),
        ]
        
        y_offset = 100
        for i, (key, name, level, max_level, cost, bonus, icon) in enumerate(skills):
            color = GREEN if level < max_level and self.player.souls >= cost else RED if level >= max_level else GRAY
            pygame.draw.rect(screen, (50, 50, 50), (80, y_offset + i * 110, WIDTH - 160, 95))
            pygame.draw.rect(screen, color, (80, y_offset + i * 110, WIDTH - 160, 95), 2)
            
            if big_font and font and small_font:
                # Иконка
                icon_text = big_font.render(icon, True, WHITE)
                screen.blit(icon_text, (100, y_offset + i * 110 + 15))
                
                name_text = big_font.render(f"{name} Lv.{level}/{max_level}", True, WHITE)
                screen.blit(name_text, (160, y_offset + i * 110 + 10))
                
                bonus_text = small_font.render(f"Бонус: {bonus}", True, CYAN)
                screen.blit(bonus_text, (160, y_offset + i * 110 + 45))
                
                if level < max_level:
                    cost_text = font.render(f"Стоимость: {cost} душ", True, YELLOW)
                    screen.blit(cost_text, (160, y_offset + i * 110 + 65))
                    upgrade_text = big_font.render(key, True, GOLD)
                    screen.blit(upgrade_text, (WIDTH - 100, y_offset + i * 110 + 35))
                else:
                    max_text = font.render("МАКСИМУМ", True, GREEN)
                    screen.blit(max_text, (WIDTH - 150, y_offset + i * 110 + 40))
        
        if small_font:
            controls = small_font.render("1-5 - улучшить навык | K - закрыть | ДУШИ: " + str(int(self.player.souls)), True, GRAY)
            screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 40))
            
    def draw_achievements_menu(self, screen):
        if not self.show_achievements:
            return
            
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(230)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        if title_font:
            title = title_font.render("ДОСТИЖЕНИЯ", True, GOLD)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        
        y_offset = 80
        cols = 2
        items_per_col = 6
        
        achievements_list = list(ACHIEVEMENTS.items())
        for idx, (ach_id, ach) in enumerate(achievements_list):
            col = idx // items_per_col
            row = idx % items_per_col
            x = 100 + col * 500
            y = y_offset + row * 95
            
            color = GREEN if ach["unlocked"] else GRAY
            pygame.draw.rect(screen, (50, 50, 50), (x, y, 450, 80))
            pygame.draw.rect(screen, color, (x, y, 450, 80), 2)
            
            if big_font and font and small_font:
                # Иконка достижения
                icon = "🏆" if ach["unlocked"] else "❓"
                icon_text = big_font.render(icon, True, color)
                screen.blit(icon_text, (x + 15, y + 15))
                
                name_text = big_font.render(ach["name"], True, WHITE)
                screen.blit(name_text, (x + 60, y + 10))
                
                desc_text = small_font.render(ach["desc"], True, GRAY)
                screen.blit(desc_text, (x + 60, y + 40))
                
                if ach["unlocked"]:
                    reward_text = small_font.render(f"+{ach['reward']} душ", True, YELLOW)
                    screen.blit(reward_text, (x + 60, y + 60))
                else:
                    reward_text = small_font.render(f"Награда: {ach['reward']} душ", True, GRAY)
                    screen.blit(reward_text, (x + 60, y + 60))
        
        if small_font:
            controls = small_font.render("TAB - закрыть", True, GRAY)
            screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 40))
                
    def draw(self, screen, camera_x, camera_y):
        # Верхняя информация
        if big_font:
            level_text = big_font.render(f"Уровень {self.player.level}", True, GOLD)
            screen.blit(level_text, (10, 10))
        
        if font:
            souls_text = font.render(f"Души: {int(self.player.souls)} 💀", True, PURPLE)
            screen.blit(souls_text, (10, 50))
            
            health_text = font.render(f"❤️ {self.player.health}/{self.player.max_health}", True, RED)
            screen.blit(health_text, (WIDTH - 180, 10))
            
            mana_text = font.render(f"💙 {int(self.player.mana)}/{self.player.max_mana}", True, BLUE)
            screen.blit(mana_text, (WIDTH - 180, 40))
            
            crit_text = font.render(f"⚡ Шанс крита: {self.player.critical_chance}%", True, YELLOW)
            screen.blit(crit_text, (WIDTH - 250, 70))
            
            if self.player.pet:
                pet_text = font.render(f"Питомец: {self.player.pet_type}", True, CYAN)
                screen.blit(pet_text, (10, 80))
        
        # Панель способностей
        skill_y = HEIGHT - 95
        pygame.draw.rect(screen, (30, 30, 30), (0, skill_y - 5, WIDTH, 100))
        
        skills = [
            ("1", "Призыв", self.player.skills["raise_dead"]["cost"], self.player.mana >= self.player.skills["raise_dead"]["cost"], "💀"),
            ("2", "Сгусток", self.player.skills["shadow_bolt"]["cost"], self.player.mana >= self.player.skills["shadow_bolt"]["cost"], "🔮"),
            ("3", "Щит", self.player.skills["dark_shield"]["cost"], self.player.mana >= self.player.skills["dark_shield"]["cost"], "🛡️"),
            ("4", "Кража", self.player.skills["soul_steal"]["cost"], self.player.mana >= self.player.skills["soul_steal"]["cost"], "💀"),
            ("5", "Ярость", self.player.skills["blood_lust"]["cost"], self.player.mana >= self.player.skills["blood_lust"]["cost"], "🩸"),
            ("K", "Навыки", 0, True, "⭐"),
            ("A", "Достиж.", 0, True, "🏆"),
            ("S", "Сохранить", 0, True, "💾"),
        ]
        
        for i, (key, name, cost, available, icon) in enumerate(skills):
            x = 20 + i * 125
            color = GREEN if available else GRAY
            if key in ["K", "A", "S"]:
                color = GOLD
            pygame.draw.rect(screen, (50, 50, 50), (x, skill_y, 115, 45))
            pygame.draw.rect(screen, color, (x, skill_y, 115, 45), 2)
            
            if big_font and small_font:
                icon_text = small_font.render(icon, True, YELLOW)
                screen.blit(icon_text, (x + 8, skill_y + 8))
                
                name_text = small_font.render(key, True, WHITE)
                screen.blit(name_text, (x + 40, skill_y + 15))
                
                if key not in ["K", "A", "S"]:
                    cost_text = small_font.render(f"{cost}", True, CYAN)
                    screen.blit(cost_text, (x + 40, skill_y + 32))
        
        # Текст урона и частицы
        for text in self.damage_texts:
            text.draw(camera_x, camera_y, screen)
        for particle in self.particles:
            particle.draw(camera_x, camera_y, screen)
            
        # Сообщения
        if self.message_timer > 0 and font:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 80))
            self.message_timer -= 1
        
        # Управление
        if small_font:
            controls = small_font.render("A/D/←/→ - движение | ПРОБЕЛ - прыжок | 1,2,3,4,5 - действия", True, GRAY)
            screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 28))
        
        # Меню
        self.draw_skill_menu(screen)
        self.draw_achievements_menu(screen)

# === СОЗДАНИЕ УРОВНЯ ===
def create_level():
    platforms = [
        Platform(0, HEIGHT - 50, WORLD_WIDTH, 50, DARK_GRAY),
        Platform(150, HEIGHT - 150, 200, 20, BROWN),
        Platform(400, HEIGHT - 200, 200, 20, BROWN),
        Platform(650, HEIGHT - 250, 200, 20, BROWN),
        Platform(900, HEIGHT - 150, 200, 20, BROWN),
        Platform(100, HEIGHT - 350, 150, 20, BROWN),
        Platform(500, HEIGHT - 400, 150, 20, BROWN),
        Platform(850, HEIGHT - 350, 150, 20, BROWN),
        Platform(1100, HEIGHT - 300, 150, 20, BROWN),
        Platform(1400, HEIGHT - 200, 200, 20, BROWN),
        Platform(1800, HEIGHT - 350, 150, 20, BROWN),
        Platform(2100, HEIGHT - 250, 200, 20, BROWN),
        Platform(2400, HEIGHT - 300, 150, 20, BROWN),
        Platform(2700, HEIGHT - 200, 200, 20, BROWN),
        Platform(3000, HEIGHT - 400, 150, 20, BROWN),
        Platform(3300, HEIGHT - 250, 200, 20, BROWN),
        Platform(3600, HEIGHT - 350, 150, 20, BROWN),
        Platform(3900, HEIGHT - 200, 200, 20, BROWN),
        Platform(4200, HEIGHT - 300, 150, 20, BROWN),
        Platform(4500, HEIGHT - 250, 200, 20, BROWN),
    ]
    
    # Добавляем специальные платформы
    special_positions = [(500, HEIGHT - 400), (1500, HEIGHT - 200), (2800, HEIGHT - 300), (4000, HEIGHT - 250)]
    for i, (x, y) in enumerate(special_positions):
        p = Platform(x, y - 20, 150, 20, BROWN)
        types = ["heal", "mana", "speed", "heal"]
        p.make_special(types[i])
        platforms.append(p)
        
    return platforms

# === СОЗДАНИЕ ОБЪЕКТОВ ===
def create_objects():
    objects = []
    # Обычные сундуки (8 штук)
    for i in range(8):
        x = random.randint(200, WORLD_WIDTH - 200)
        y = HEIGHT - 100
        for platform in create_level():
            if platform.x < x < platform.x + platform.width:
                y = platform.y - 20
                break
        objects.append(Chest(x, y, "normal"))
    # Золотые сундуки (4 штуки)
    for i in range(4):
        x = random.randint(500, WORLD_WIDTH - 500)
        y = HEIGHT - 100
        for platform in create_level():
            if platform.x < x < platform.x + platform.width:
                y = platform.y - 20
                break
        objects.append(Chest(x, y, "golden"))
    # Легендарные сундуки (2 штуки)
    for i in range(2):
        x = random.randint(1000, WORLD_WIDTH - 1000)
        y = HEIGHT - 100
        for platform in create_level():
            if platform.x < x < platform.x + platform.width:
                y = platform.y - 20
                break
        objects.append(Chest(x, y, "legendary"))
    # Проклятые сундуки (2 штуки)
    for i in range(2):
        x = random.randint(800, WORLD_WIDTH - 800)
        y = HEIGHT - 100
        for platform in create_level():
            if platform.x < x < platform.x + platform.width:
                y = platform.y - 20
                break
        objects.append(Chest(x, y, "cursed"))
    
    # Алтари (разные типы)
    altar_positions = [
        (300, "health"), (800, "mana"), (1300, "crit"), 
        (2000, "health"), (2600, "mana"), (3200, "crit"),
        (3800, "speed"), (4400, "health")
    ]
    for x, altar_type in altar_positions:
        y = HEIGHT - 100
        for platform in create_level():
            if platform.x < x < platform.x + platform.width:
                y = platform.y - 25
                break
        objects.append(Altar(x, y, altar_type))
    
    return objects

# === ОСНОВНАЯ ИГРА ===
def main():
    global screen, clock, font, big_font, title_font, small_font, huge_font
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("ИСТОРИЯ НЕКРОМАНТА - МЕГА-УЛУЧШЕННАЯ ВЕРСИЯ")
    clock = pygame.time.Clock()
    
    font = pygame.font.SysFont("Arial", 24)
    big_font = pygame.font.SysFont("Arial", 36)
    title_font = pygame.font.SysFont("Arial", 48)
    small_font = pygame.font.SysFont("Arial", 16)
    huge_font = pygame.font.SysFont("Arial", 60)
    
    player = Necromancer(WIDTH//2, HEIGHT - 150)
    platforms = create_level()
    objects = create_objects()
    minions = []
    enemies = []
    ui = UI(player)
    
    # Загрузка сохранения
    loaded_wave, loaded_kills, saved_achievements = load_game(player)
    wave = loaded_wave
    player.kills = loaded_kills
    ui.load_achievements(saved_achievements)
    
    # Добавляем питомца за достижения
    if player.level >= 10:
        player.pet_type = "bat"
        player.pet = Pet("bat", player)
    elif player.level >= 20:
        player.pet_type = "wolf"
        player.pet = Pet("wolf", player)
    elif player.level >= 30:
        player.pet_type = "raven"
        player.pet = Pet("raven", player)
    elif player.level >= 40:
        player.pet_type = "dragonling"
        player.pet = Pet("dragonling", player)
    
    camera_x = 0
    camera_y = 0
    
    wave = 1
    enemies_to_spawn = 3
    enemies_spawned = 0
    wave_timer = 180
    wave_in_progress = False
    spawn_timer = 0
    boss_spawned = False
    wave_counter = 0
    
    running = True
    game_over = False
    last_time = pygame.time.get_ticks()
    
    while running:
        dt = clock.tick(FPS)
        current_time = pygame.time.get_ticks()
        
        # Градиентный фон
        for i in range(HEIGHT):
            color = (30 + i // 10, 20 + i // 15, 80 + i // 20)
            pygame.draw.line(screen, color, (0, i), (WIDTH, i))
        
        # Облака
        cloud_x = (current_time // 100) % (WIDTH + 200) - 100
        pygame.draw.ellipse(screen, (200, 200, 230, 100), (cloud_x, 50, 100, 50))
        pygame.draw.ellipse(screen, (200, 200, 230, 100), (cloud_x + 300, 80, 120, 60))
        pygame.draw.ellipse(screen, (200, 200, 230, 100), (cloud_x + 600, 40, 90, 45))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_SPACE:
                    player.jump()
                    
                if event.key == pygame.K_s:
                    if save_game(player, wave, player.kills, ui.achievements):
                        ui.show_message("Игра сохранена!", GREEN)
                        
                if event.key == pygame.K_k:
                    ui.show_skill_menu = not ui.show_skill_menu
                    ui.show_achievements = False
                    
                if event.key == pygame.K_a:
                    ui.show_achievements = not ui.show_achievements
                    ui.show_skill_menu = False
                    
                if ui.show_skill_menu:
                    if event.key == pygame.K_1:
                        if player.upgrade_skill("raise_dead"):
                            ui.show_message("Навык улучшен!", GOLD)
                            sound_levelup.play()
                        else:
                            ui.show_message("Недостаточно душ или достигнут максимум!", RED)
                    elif event.key == pygame.K_2:
                        if player.upgrade_skill("shadow_bolt"):
                            ui.show_message("Навык улучшен!", GOLD)
                            sound_levelup.play()
                        else:
                            ui.show_message("Недостаточно душ или достигнут максимум!", RED)
                    elif event.key == pygame.K_3:
                        if player.upgrade_skill("dark_shield"):
                            ui.show_message("Навык улучшен!", GOLD)
                            sound_levelup.play()
                        else:
                            ui.show_message("Недостаточно душ или достигнут максимум!", RED)
                    elif event.key == pygame.K_4:
                        if player.upgrade_skill("soul_steal"):
                            ui.show_message("Навык улучшен!", GOLD)
                            sound_levelup.play()
                        else:
                            ui.show_message("Недостаточно душ или достигнут максимум!", RED)
                    elif event.key == pygame.K_5:
                        if player.upgrade_skill("blood_lust"):
                            ui.show_message("Навык улучшен!", GOLD)
                            sound_levelup.play()
                        else:
                            ui.show_message("Недостаточно душ или достигнут максимум!", RED)
                    elif event.key == pygame.K_ESCAPE:
                        ui.show_skill_menu = False
                        
                elif event.key == pygame.K_1 and not ui.show_skill_menu and not ui.show_achievements:
                    skill = player.cast_skill("raise_dead", None)
                    if skill and player.souls >= 10:
                        player.souls -= 10
                        minion_types = ["skeleton", "zombie", "ghost", "skeleton_archer", "death_knight", "lich", "vampire"]
                        weights = [0.3, 0.2, 0.12, 0.12, 0.1, 0.08, 0.08]
                        minion_type = random.choices(minion_types, weights=weights)[0]
                        minion = Minion(player.x + random.randint(-50, 50), player.y - 50, minion_type, player.level // 5 + 1)
                        minions.append(minion)
                        player.summons += 1
                        ui.add_particle(player.x, player.y, PURPLE, 4)
                        ui.show_message(f"Призван {minion_type.replace('_', ' ').title()} Lv.{minion.level}!", GREEN)
                        sound_summon.play()
                    elif player.souls < 10:
                        ui.show_message("Недостаточно душ! Нужно 10", RED)
                    elif not skill:
                        ui.show_message("Недостаточно маны!", RED)
                        
                elif event.key == pygame.K_2 and not ui.show_skill_menu and not ui.show_achievements:
                    skill = player.cast_skill("shadow_bolt", None)
                    if skill:
                        if enemies:
                            nearest = min(enemies, key=lambda e: abs(e.x - player.x))
                            if abs(nearest.x - player.x) < 400:
                                damage = skill["damage"] * skill["level"]
                                final_damage, is_critical = player.get_damage_with_crit(damage)
                                nearest.health -= final_damage
                                ui.add_damage_text(nearest.x, nearest.y, final_damage, is_critical)
                                ui.add_particle(nearest.x, nearest.y, PURPLE, 3)
                                if is_critical:
                                    ui.show_message(f"КРИТИЧЕСКИЙ УРОН! {final_damage}", GOLD)
                                if nearest.health <= 0:
                                    player.add_exp(nearest.exp_reward)
                                    player.souls += nearest.soul_reward
                                    enemies.remove(nearest)
                                    player.kills += 1
                                    ui.show_message(f"+{nearest.exp_reward} XP, +{nearest.soul_reward} душ", YELLOW)
                                sound_attack.play()
                            else:
                                ui.show_message("Нет врагов поблизости!", RED)
                        else:
                            ui.show_message("Нет врагов!", RED)
                    else:
                        ui.show_message("Недостаточно маны!", RED)
                        
                elif event.key == pygame.K_3 and not ui.show_skill_menu and not ui.show_achievements:
                    skill = player.cast_skill("dark_shield", None)
                    if skill:
                        player.invincible_timer = skill["duration"] * skill["level"]
                        ui.add_particle(player.x, player.y, GOLD, 5)
                        ui.show_message("Тёмный щит активирован!", GOLD)
                        sound_skill.play()
                    else:
                        ui.show_message("Недостаточно маны!", RED)
                        
                elif event.key == pygame.K_4 and not ui.show_skill_menu and not ui.show_achievements:
                    damage, is_critical, count = player.cast_soul_steal(enemies)
                    if damage > 0:
                        ui.add_damage_text(player.x, player.y - 30, damage, is_critical)
                        ui.add_particle(player.x, player.y, DARK_RED, 4)
                        ui.show_message(f"Украдено {damage} HP и души!", PURPLE)
                        sound_skill.play()
                    else:
                        ui.show_message("Нет врагов или недостаточно маны!", RED)
                        
                elif event.key == pygame.K_5 and not ui.show_skill_menu and not ui.show_achievements:
                    if player.cast_blood_lust():
                        ui.add_particle(player.x, player.y, RED, 6)
                        ui.show_message("КРОВАВАЯ ЖАЖДА АКТИВИРОВАНА!", RED)
                        sound_skill.play()
                    else:
                        ui.show_message("Недостаточно маны!", RED)
                        
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        player.move(dx)
        
        if player.update(platforms):
            game_over = True
        
        # Взаимодействие со специальными платформами
        for platform in platforms:
            if platform.special and player.collide(platform) and player.on_ground:
                if platform.special_type == "heal" and current_time - last_time > 5000:
                    player.health = min(player.max_health, player.health + 20)
                    ui.add_damage_text(player.x, player.y, 20, False, True)
                    ui.show_message("Исцеляющая платформа! +20 HP", GREEN)
                    last_time = current_time
                elif platform.special_type == "mana" and current_time - last_time > 5000:
                    player.mana = min(player.max_mana, player.mana + 20)
                    ui.show_message("Магическая платформа! +20 MP", BLUE)
                    last_time = current_time
                elif platform.special_type == "speed" and current_time - last_time > 10000:
                    player.speed += 1
                    ui.show_message("Платформа скорости! Скорость +1", CYAN)
                    last_time = current_time
        
        # Взаимодействие с объектами
        for obj in objects[:]:
            if abs(player.x - obj.x) < 40 and abs(player.y - obj.y) < 40:
                if isinstance(obj, Chest):
                    souls, chest_type = obj.open(player)
                    if souls:
                        color = GOLD if chest_type == "golden" else PURPLE if chest_type == "legendary" else DARK_RED if chest_type == "cursed" else YELLOW
                        if souls > 0:
                            ui.show_message(f"+{souls} душ из {chest_type} сундука!", color)
                        else:
                            ui.show_message(f"{chest_type} сундук нанёс {abs(souls)} урона!", RED)
                        objects.remove(obj)
                        ui.add_particle(obj.x, obj.y, GOLD, 5)
                        sound_chest.play()
                elif isinstance(obj, Altar):
                    result, value = obj.interact(player)
                    if result:
                        ui.show_message(f"{result.upper()} +{value}!", GREEN)
                        objects.remove(obj)
                        ui.add_particle(obj.x, obj.y, GREEN, 4)
                        sound_levelup.play()
        
        # Волны врагов
        if not wave_in_progress and not game_over and not ui.show_skill_menu and not ui.show_achievements:
            wave_in_progress = True
            wave_timer = 180
            enemies_to_spawn = 3 + wave // 2
            enemies_spawned = 0
            boss_spawned = False
            ui.show_message(f"ВОЛНА {wave} НАЧАЛАСЬ!", RED)
            
        if wave_in_progress:
            if wave_timer > 0:
                wave_timer -= 1
            elif enemies_spawned < enemies_to_spawn:
                if spawn_timer <= 0:
                    # Выбор типа врага с учётом волны
                    if wave % 10 == 0 and not boss_spawned and enemies_spawned == enemies_to_spawn - 1:
                        enemy_type = "dragon"
                        boss_spawned = True
                    elif wave % 5 == 0 and not boss_spawned and enemies_spawned == enemies_to_spawn - 1:
                        enemy_type = "boss"
                        boss_spawned = True
                    elif wave >= 15 and random.random() < 0.2:
                        enemy_type = "dark_knight"
                    elif wave >= 10 and random.random() < 0.25:
                        enemy_type = "necromancer"
                    elif wave >= 7 and random.random() < 0.3:
                        enemy_type = "assassin"
                    elif wave >= 5 and random.random() < 0.35:
                        enemy_type = "mage"
                    elif wave >= 3 and random.random() < 0.4:
                        enemy_type = "archer"
                    else:
                        enemy_type = "knight"
                        
                    spawn_x = random.choice([-50, WORLD_WIDTH + 50])
                    spawn_y = 0
                    for platform in platforms:
                        if platform.x < spawn_x < platform.x + platform.width:
                            spawn_y = platform.y - 40
                            break
                    if spawn_y == 0:
                        spawn_y = HEIGHT - 100
                        
                    enemies.append(Enemy(spawn_x, spawn_y, enemy_type, wave))
                    enemies_spawned += 1
                    spawn_timer = 90
                else:
                    spawn_timer -= 1
                    
            elif len(enemies) == 0:
                wave_in_progress = False
                wave += 1
                wave_counter += 1
                bonus = 50 + wave * 10
                player.souls += bonus
                ui.show_message(f"ВОЛНА {wave} ПРОЙДЕНА! +{bonus} душ", GOLD)
                # Проверка достижений
                new_achievements = ui.check_achievements(player, wave)
                for ach in new_achievements:
                    ui.show_message(f"🏆 ДОСТИЖЕНИЕ ПОЛУЧЕНО!", GOLD)
                # Шанс спавна сундука
                if random.random() < 0.3:
                    chest = Chest(player.x + random.randint(-100, 100), player.y - 50, 
                                  random.choices(["normal", "golden", "legendary"], weights=[0.6, 0.3, 0.1])[0])
                    objects.append(chest)
                    ui.show_message("Появился сундук с сокровищами!", GOLD)
        
        # Обновление миньонов
        player.target_enemies = enemies
        for minion in minions[:]:
            minion.update(enemies, platforms)
            if minion.health <= 0:
                minions.remove(minion)
                
        # Обновление врагов
        for enemy in enemies[:]:
            enemy.update(player, minions, platforms)
            if enemy.health <= 0:
                player.add_exp(enemy.exp_reward)
                player.souls += enemy.soul_reward
                player.kills += 1
                ui.add_damage_text(enemy.x, enemy.y, f"+{enemy.exp_reward} XP")
                ui.add_particle(enemy.x, enemy.y, YELLOW, 3)
                enemies.remove(enemy)
                ui.show_message(f"+{enemy.exp_reward} XP, +{enemy.soul_reward} душ", YELLOW)
                
        # Обновление питомца
        if player.pet:
            player.pet.update(enemies)
        
        # Проверка смерти
        if player.health <= 0:
            game_over = True
            
        # Камера
        camera_x = player.x - WIDTH//2
        camera_x = max(0, min(camera_x, WORLD_WIDTH - WIDTH))
        camera_y = player.y - HEIGHT//2
        camera_y = max(-100, min(camera_y, HEIGHT))
        
        # Отрисовка
        for platform in platforms:
            platform.draw(camera_x, camera_y, screen)
            
        for obj in objects:
            obj.draw(camera_x, camera_y, screen)
            
        for enemy in enemies:
            enemy.draw(camera_x, camera_y, screen)
            for proj in enemy.projectiles:
                proj.draw(camera_x, camera_y, screen)
                
        for minion in minions:
            minion.draw(camera_x, camera_y, screen)
            
        if player.pet:
            player.pet.draw(camera_x, camera_y, screen)
            
        player.draw(camera_x, camera_y, screen)
        
        ui.update()
        ui.draw(screen, camera_x, camera_y)
        
        if small_font:
            stats_text = small_font.render(f"💀 Миньоны: {len(minions)} | 👾 Враги: {len(enemies)} | 🌊 Волна: {wave} | ⚔️ Убито: {player.kills} | 📜 Призывов: {player.summons}", True, WHITE)
            screen.blit(stats_text, (WIDTH//2 - stats_text.get_width()//2, 80))
        
        # Эффект берсерка
        if player.blood_lust_timer > 0:
            berserk_text = huge_font.render("BERSERK MODE!", True, RED)
            berserk_text.set_alpha(min(255, player.blood_lust_timer * 2))
            screen.blit(berserk_text, (WIDTH//2 - berserk_text.get_width()//2, HEIGHT//2 - 100))
        
        # Экран Game Over
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if title_font and big_font and font and huge_font:
                game_over_text = huge_font.render("GAME OVER", True, RED)
                score_text = big_font.render(f"Уровень: {player.level} | Убито: {player.kills} | Волна: {wave}", True, WHITE)
                souls_text = font.render(f"Души собрано: {int(player.souls)}", True, PURPLE)
                restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
                
                screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 120))
                screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 30))
                screen.blit(souls_text, (WIDTH//2 - souls_text.get_width()//2, HEIGHT//2 + 20))
                screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 80))
            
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