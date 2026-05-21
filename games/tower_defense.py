import pygame
import random
import sys
import math
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1400, 800
FPS = 60
PASSIVE_INCOME = 10
INCOME_INTERVAL = 300
ENEMY_WAIT_TIME = 600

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
PINK = (255, 192, 203)
LIGHT_GREEN = (144, 238, 144)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ARMY BATTLE - Битва армий")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ТИПЫ ЮНИТОВ ===
class UnitType(Enum):
    SWORDSMAN = "swordsman"
    ARCHER = "archer"
    KNIGHT = "knight"
    MAGE = "mage"
    HEALER = "healer"
    ASSASSIN = "assassin"
    PALADIN = "paladin"
    NECROMANCER = "necromancer"
    DRUID = "druid"
    BERSERKER = "berserker"
    DRAGON = "dragon"
    ANGEL = "angel"
    DEMON = "demon"

UNITS = {
    UnitType.SWORDSMAN: {
        "name": "Мечник",
        "color": BLUE,
        "health": 100,
        "damage": 25,
        "speed": 2.5,
        "range": 40,
        "cooldown": 30,
        "price": 100,
        "icon": "⚔️",
        "skill_name": "Удар щитом",
        "skill_cooldown": 180,
        "skill_desc": "Оглушает врага на 2 секунды",
        "skill_icon": "🛡️"
    },
    UnitType.ARCHER: {
        "name": "Лучник",
        "color": GREEN,
        "health": 70,
        "damage": 20,
        "speed": 3,
        "range": 180,
        "cooldown": 40,
        "price": 120,
        "icon": "🏹",
        "skill_name": "Смертельный выстрел",
        "skill_cooldown": 200,
        "skill_desc": "Наносит тройной урон",
        "skill_icon": "💀"
    },
    UnitType.KNIGHT: {
        "name": "Рыцарь",
        "color": SILVER,
        "health": 150,
        "damage": 35,
        "speed": 2,
        "range": 40,
        "cooldown": 35,
        "price": 200,
        "icon": "🛡️",
        "skill_name": "Рывок",
        "skill_cooldown": 150,
        "skill_desc": "Быстро перемещается к врагу",
        "skill_icon": "⚡"
    },
    UnitType.MAGE: {
        "name": "Маг",
        "color": PURPLE,
        "health": 60,
        "damage": 40,
        "speed": 2.5,
        "range": 200,
        "cooldown": 50,
        "price": 250,
        "icon": "🔮",
        "skill_name": "Огненный шар",
        "skill_cooldown": 220,
        "skill_desc": "Урон по площади",
        "skill_icon": "🔥"
    },
    UnitType.HEALER: {
        "name": "Целитель",
        "color": PINK,
        "health": 50,
        "damage": 0,
        "heal": 25,
        "speed": 2.5,
        "range": 130,
        "cooldown": 60,
        "price": 180,
        "icon": "💚",
        "skill_name": "Массовое исцеление",
        "skill_cooldown": 250,
        "skill_desc": "Лечит всех союзников",
        "skill_icon": "💖"
    },
    UnitType.ASSASSIN: {
        "name": "Ассасин",
        "color": BLACK,
        "health": 60,
        "damage": 45,
        "speed": 4,
        "range": 40,
        "cooldown": 25,
        "price": 220,
        "icon": "🗡️",
        "skill_name": "Скрытность",
        "skill_cooldown": 180,
        "skill_desc": "Становится невидимым",
        "skill_icon": "👻"
    },
    UnitType.PALADIN: {
        "name": "Паладин",
        "color": GOLD,
        "health": 200,
        "damage": 30,
        "speed": 1.8,
        "range": 40,
        "cooldown": 40,
        "price": 300,
        "icon": "✨",
        "skill_name": "Божественный щит",
        "skill_cooldown": 300,
        "skill_desc": "Неуязвимость на 5 секунд",
        "skill_icon": "🛡️✨"
    },
    UnitType.NECROMANCER: {
        "name": "Некромант",
        "color": DARK_RED,
        "health": 70,
        "damage": 35,
        "speed": 2.5,
        "range": 170,
        "cooldown": 70,
        "price": 350,
        "icon": "💀",
        "skill_name": "Армия мертвецов",
        "skill_cooldown": 400,
        "skill_desc": "Призывает 3 скелетов",
        "skill_icon": "🧟"
    },
    UnitType.DRUID: {
        "name": "Друид",
        "color": DARK_GREEN,
        "health": 80,
        "damage": 25,
        "speed": 2.5,
        "range": 150,
        "cooldown": 55,
        "price": 280,
        "icon": "🌿",
        "skill_name": "Природа в помощь",
        "skill_cooldown": 200,
        "skill_desc": "Призывает волка",
        "skill_icon": "🐺"
    },
    UnitType.BERSERKER: {
        "name": "Берсерк",
        "color": ORANGE,
        "health": 120,
        "damage": 50,
        "speed": 3,
        "range": 40,
        "cooldown": 35,
        "price": 280,
        "icon": "💢",
        "skill_name": "Ярость берсерка",
        "skill_cooldown": 250,
        "skill_desc": "Удваивает урон на 5 секунд",
        "skill_icon": "💪"
    },
    UnitType.DRAGON: {
        "name": "Дракон",
        "color": RED,
        "health": 500,
        "damage": 80,
        "speed": 1.5,
        "range": 220,
        "cooldown": 80,
        "price": 1000,
        "icon": "🐉",
        "skill_name": "Дыхание дракона",
        "skill_cooldown": 350,
        "skill_desc": "Массовый урон огнём",
        "skill_icon": "🐉🔥"
    },
    UnitType.ANGEL: {
        "name": "Ангел",
        "color": WHITE,
        "health": 300,
        "damage": 60,
        "heal": 30,
        "speed": 3,
        "range": 160,
        "cooldown": 60,
        "price": 800,
        "icon": "👼",
        "skill_name": "Крылья ангела",
        "skill_cooldown": 280,
        "skill_desc": "Возрождает погибшего союзника",
        "skill_icon": "👼✨"
    },
    UnitType.DEMON: {
        "name": "Демон",
        "color": DARK_RED,
        "health": 400,
        "damage": 70,
        "speed": 2.5,
        "range": 40,
        "cooldown": 50,
        "price": 900,
        "icon": "👿",
        "skill_name": "Адское пламя",
        "skill_cooldown": 300,
        "skill_desc": "Обжигает всех врагов вокруг",
        "skill_icon": "😈🔥"
    },
}

# === ЗАМОК ===
class Castle:
    def __init__(self, x, y, owner, color):
        self.x = x
        self.y = y
        self.owner = owner
        self.color = color
        self.health = 1000
        self.max_health = 1000
        self.name = "Наш замок" if owner == "player" else "Вражеский замок"
        
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
        
    def draw(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.rect(screen, self.color, (screen_x - 60, screen_y - 70, 120, 90))
        pygame.draw.rect(screen, DARK_RED if self.owner == "enemy" else BLUE, 
                        (screen_x - 40, screen_y - 90, 80, 40))
        pygame.draw.rect(screen, BROWN, (screen_x - 25, screen_y - 20, 50, 40))
        pygame.draw.circle(screen, GOLD, (screen_x, screen_y), 8)
        
        for i in range(-50, 60, 20):
            pygame.draw.rect(screen, self.color, (screen_x + i, screen_y - 80, 15, 15))
            
        flag_color = BLUE if self.owner == "player" else RED
        pygame.draw.rect(screen, BROWN, (screen_x - 5, screen_y - 110, 10, 40))
        pygame.draw.polygon(screen, flag_color, 
                           [(screen_x - 5, screen_y - 110), (screen_x + 25, screen_y - 95), (screen_x - 5, screen_y - 80)])
        
        bar_width = 120
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - 130, bar_width, 10))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - 130, bar_width * hp_ratio, 10))
        
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x - name_text.get_width()//2, screen_y - 145))
        
        health_text = font.render(f"{int(self.health)}/{self.max_health}", True, WHITE)
        screen.blit(health_text, (screen_x - 40, screen_y - 125))

# === ЮНИТ ===
class Unit:
    def __init__(self, x, y, unit_type, owner, target_castle=None):
        self.x = x
        self.y = y
        self.type = unit_type
        self.owner = owner
        self.data = UNITS[unit_type]
        self.health = self.data["health"]
        self.max_health = self.health
        self.target = None
        self.cooldown = 0
        self.skill_cooldown = 0
        self.size = 25
        self.target_castle = target_castle
        self.is_controlled = False
        self.level = 1
        self.exp = 0
        self.invisible = False
        self.invincible = False
        self.invincible_timer = 0
        self.berserk_timer = 0
        self.berserk_mult = 1
        self.stunned = 0
        
    def move(self, dx, dy):
        if self.stunned <= 0:
            self.x += dx * self.data["speed"]
            self.y += dy * self.data["speed"]
            self.x = max(30, min(WIDTH - 30, self.x))
            self.y = max(30, min(HEIGHT - 30, self.y))
        
    def use_skill(self, enemies, allies):
        if self.skill_cooldown > 0 or self.stunned > 0:
            return None
            
        self.skill_cooldown = self.data["skill_cooldown"]
        result = None
        
        if self.type == UnitType.SWORDSMAN:
            if self.target:
                self.target.stunned = 120
                result = {"type": "skill", "effect": "stun", "target": self.target}
                
        elif self.type == UnitType.ARCHER:
            if self.target:
                damage = self.data["damage"] * 3
                self.target.health -= damage
                result = {"type": "damage", "target": self.target, "damage": damage, "attacker": self}
                
        elif self.type == UnitType.KNIGHT:
            if self.target:
                dx = self.target.x - self.x
                dy = self.target.y - self.y
                dist = math.hypot(dx, dy)
                if dist > 0:
                    self.x += min(dist, 150) * dx / dist
                    self.y += min(dist, 150) * dy / dist
                result = {"type": "skill", "effect": "dash"}
                
        elif self.type == UnitType.MAGE:
            damage = self.data["damage"] * 2
            for enemy in enemies:
                if self.target and math.hypot(self.target.x - enemy.x, self.target.y - enemy.y) < 100:
                    enemy.health -= damage
            result = {"type": "skill", "effect": "aoe"}
            
        elif self.type == UnitType.HEALER:
            for ally in allies:
                if ally.owner == self.owner:
                    ally.health = min(ally.max_health, ally.health + 30)
            result = {"type": "skill", "effect": "mass_heal"}
            
        elif self.type == UnitType.ASSASSIN:
            self.invisible = True
            import threading
            threading.Timer(3, lambda: setattr(self, 'invisible', False)).start()
            result = {"type": "skill", "effect": "invisible"}
            
        elif self.type == UnitType.PALADIN:
            self.invincible = True
            self.invincible_timer = 300
            result = {"type": "skill", "effect": "invincible"}
            
        elif self.type == UnitType.NECROMANCER:
            result = {"type": "summon_army", "count": 3}
            
        elif self.type == UnitType.DRUID:
            result = {"type": "summon", "unit_type": UnitType.SWORDSMAN}
            
        elif self.type == UnitType.BERSERKER:
            self.berserk_mult = 2
            self.berserk_timer = 300
            result = {"type": "skill", "effect": "berserk"}
            
        elif self.type == UnitType.DRAGON:
            damage = self.data["damage"] * 2
            for enemy in enemies:
                if math.hypot(self.x - enemy.x, self.y - enemy.y) < 150:
                    enemy.health -= damage
            result = {"type": "skill", "effect": "dragon_breath"}
            
        elif self.type == UnitType.ANGEL:
            result = {"type": "revive"}
            
        elif self.type == UnitType.DEMON:
            damage = self.data["damage"] * 1.5
            for enemy in enemies:
                if math.hypot(self.x - enemy.x, self.y - enemy.y) < 120:
                    enemy.health -= damage
                    enemy.stunned = 60
            result = {"type": "skill", "effect": "demon_fire"}
            
        return result
        
    def find_target(self, enemies):
        nearest = None
        min_dist = self.data["range"] + 100
        
        for enemy in enemies:
            dist = math.hypot(self.x - enemy.x, self.y - enemy.y)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        self.target = nearest
        
    def attack(self, enemies, allies):
        if self.stunned > 0:
            return None
            
        self.cooldown = self.data["cooldown"]
        damage = self.data["damage"] * self.berserk_mult
        
        if self.target and self.target.health > 0:
            self.target.health -= damage
            return {"type": "damage", "target": self.target, "damage": damage, "attacker": self}
        return None
        
    def attack_castle(self):
        self.cooldown = self.data["cooldown"]
        damage = self.data["damage"] * self.berserk_mult
        self.target_castle.take_damage(damage)
        return {"type": "castle_damage", "damage": damage, "attacker": self}
        
    def update_auto(self, enemies, allies):
        if self.stunned > 0:
            self.stunned -= 1
            
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.skill_cooldown > 0:
            self.skill_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
        if self.berserk_timer > 0:
            self.berserk_timer -= 1
            if self.berserk_timer <= 0:
                self.berserk_mult = 1
        
        # Поиск цели
        if not self.target or self.target.health <= 0:
            self.find_target(enemies)
            
        if self.target:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            
            if dist > self.data["range"]:
                if dist > 0:
                    move = min(self.data["speed"], dist)
                    self.x += move * dx / dist
                    self.y += move * dy / dist
            elif self.cooldown == 0:
                return self.attack(enemies, allies)
        elif self.target_castle:
            dx = self.target_castle.x - self.x
            dy = self.target_castle.y - self.y
            dist = math.hypot(dx, dy)
            
            if dist > 40:
                if dist > 0:
                    move = min(self.data["speed"], dist)
                    self.x += move * dx / dist
                    self.y += move * dy / dist
            elif self.cooldown == 0:
                return self.attack_castle()
        return None
        
    def take_damage(self, damage):
        if self.invincible:
            return False
        self.health -= damage
        return self.health <= 0
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.level * 100:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.max_health += 30
        self.health = self.max_health
        self.data["damage"] += 5
        
    def draw(self, camera_x=0, camera_y=0):
        if self.invisible:
            return
            
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if self.invincible:
            pygame.draw.circle(screen, GOLD, (screen_x, screen_y), self.size//2 + 5, 3)
        if self.berserk_timer > 0:
            pygame.draw.circle(screen, RED, (screen_x, screen_y), self.size//2 + 5, 2)
        if self.stunned > 0:
            pygame.draw.circle(screen, YELLOW, (screen_x, screen_y), self.size//2 + 5, 2)
        
        pygame.draw.rect(screen, self.data["color"], 
                        (screen_x - self.size//2, screen_y - self.size//2, self.size, self.size))
        
        icon_text = font.render(self.data["icon"], True, WHITE)
        screen.blit(icon_text, (screen_x - 10, screen_y - 12))
        
        eye_size = 4
        pygame.draw.circle(screen, WHITE, (screen_x - 7, screen_y - 5), eye_size)
        pygame.draw.circle(screen, WHITE, (screen_x + 7, screen_y - 5), eye_size)
        pygame.draw.circle(screen, BLACK, (screen_x - 7, screen_y - 5), eye_size//2)
        pygame.draw.circle(screen, BLACK, (screen_x + 7, screen_y - 5), eye_size//2)
        
        bar_width = self.size
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.size//2 - 8, bar_width, 4))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.size//2 - 8, bar_width * hp_ratio, 4))
        
        if self.skill_cooldown > 0:
            skill_ratio = self.skill_cooldown / self.data["skill_cooldown"]
            pygame.draw.rect(screen, PURPLE, (screen_x - bar_width//2, screen_y - self.size//2 - 13, bar_width * (1 - skill_ratio), 3))
        
        if self.is_controlled:
            pygame.draw.rect(screen, GOLD, 
                            (screen_x - self.size//2 - 3, screen_y - self.size//2 - 3, self.size + 6, self.size + 6), 3)
        else:
            border_color = BLUE if self.owner == "player" else RED
            pygame.draw.rect(screen, border_color, 
                            (screen_x - self.size//2 - 2, screen_y - self.size//2 - 2, self.size + 4, self.size + 4), 2)

# === ЭФФЕКТЫ ===
class Effect:
    def __init__(self, x, y, effect_type):
        self.x = x
        self.y = y
        self.type = effect_type
        self.lifetime = 30
        self.size = 20
        
    def update(self):
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if self.type == "heal":
            alpha = self.lifetime / 30
            size = int(self.size * (1 - alpha))
            pygame.draw.circle(screen, GREEN, (int(screen_x), int(screen_y)), size, 3)
        elif self.type == "damage":
            alpha = self.lifetime / 30
            size = int(self.size * (1 - alpha))
            pygame.draw.circle(screen, RED, (int(screen_x), int(screen_y)), size, 3)
        elif self.type == "skill":
            alpha = self.lifetime / 30
            size = int(self.size * (1 - alpha))
            pygame.draw.circle(screen, PURPLE, (int(screen_x), int(screen_y)), size, 3)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.selected_unit_type = None
        self.gold = 500
        self.wave = 1
        self.score = 0
        self.message = ""
        self.message_timer = 0
        self.income_timer = 0
        self.controlled_unit = None
        self.enemy_timer = ENEMY_WAIT_TIME
        self.attack_started = False
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def can_afford(self, unit_type):
        return self.gold >= UNITS[unit_type]["price"]
        
    def buy_unit(self, unit_type):
        if self.can_afford(unit_type):
            self.gold -= UNITS[unit_type]["price"]
            return True
        return False
        
    def update_income(self):
        self.income_timer += 1
        if self.income_timer >= INCOME_INTERVAL:
            self.income_timer = 0
            self.gold += PASSIVE_INCOME
            self.show_message(f"+{PASSIVE_INCOME} золота", GREEN)
            
    def update_enemy_timer(self):
        if not self.attack_started:
            self.enemy_timer -= 1
            if self.enemy_timer <= 0:
                self.attack_started = True
                self.show_message("ВРАГИ НАЧИНАЮТ АТАКУ!", RED)
                return True
        return False
        
    def draw(self):
        pygame.draw.rect(screen, (30, 30, 30), (0, HEIGHT - 200, WIDTH, 200))
        
        info = [
            f"💰 Золото: {self.gold} (+{PASSIVE_INCOME}/5с)",
            f"🌊 Волна: {self.wave}",
            f"🏆 Счёт: {self.score}",
        ]
        
        for i, text in enumerate(info):
            info_text = font.render(text, True, WHITE)
            screen.blit(info_text, (10, HEIGHT - 190 + i * 30))
            
        if not self.attack_started:
            seconds = self.enemy_timer // 60
            timer_text = font.render(f"⏰ До атаки: {seconds} сек", True, YELLOW)
            screen.blit(timer_text, (10, HEIGHT - 100))
            
        if self.controlled_unit:
            skill_text = f"Скилл: {UNITS[self.controlled_unit.type]['skill_name']} [Q]"
            if self.controlled_unit.skill_cooldown > 0:
                skill_text += f" ({self.controlled_unit.skill_cooldown//60+1}c)"
            unit_info = font.render(f"Управление: {UNITS[self.controlled_unit.type]['name']} Lv.{self.controlled_unit.level} | {skill_text} | ПРОБЕЛ - атака", True, GOLD)
            screen.blit(unit_info, (10, HEIGHT - 80))
            
        # Юниты для найма
        units_list = list(UNITS.items())
        rows = 4
        cols = 4
        
        for i, (unit_type, data) in enumerate(units_list[:16]):
            row = i // cols
            col = i % cols
            
            x = 250 + col * 115
            y = HEIGHT - 190 + row * 45
            
            color = GREEN if self.can_afford(unit_type) else GRAY
            pygame.draw.rect(screen, (50, 50, 50), (x, y, 105, 40))
            pygame.draw.rect(screen, color, (x, y, 105, 40), 2)
            
            icon_text = small_font.render(data["icon"], True, color)
            screen.blit(icon_text, (x + 8, y + 10))
            
            name_text = small_font.render(data["name"], True, color)
            screen.blit(name_text, (x + 30, y + 5))
            
            price_text = small_font.render(f"{data['price']}💰", True, YELLOW)
            screen.blit(price_text, (x + 30, y + 22))
            
            if self.can_afford(unit_type):
                pygame.draw.rect(screen, GREEN, (x + 88, y + 10, 12, 20))
                plus_text = small_font.render("+", True, BLACK)
                screen.blit(plus_text, (x + 91, y + 12))
            
        build_text = small_font.render("Нажмите на юнита для найма, затем на поле для призыва | ЛКМ на юнита - взять под контроль | Стрелки - движение | ПРОБЕЛ - атака | Q - способность", True, YELLOW)
        screen.blit(build_text, (WIDTH//2 - build_text.get_width()//2, HEIGHT - 25))
        
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 65))
            self.message_timer -= 1
            
        if self.selected_unit_type:
            preview_text = font.render(f"Призываем: {UNITS[self.selected_unit_type]['name']}", True, GREEN)
            screen.blit(preview_text, (WIDTH - 280, HEIGHT - 65))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player_castle = Castle(150, HEIGHT//2, "player", BLUE)
    enemy_castle = Castle(WIDTH - 150, HEIGHT//2, "enemy", DARK_RED)
    
    player_units = []
    enemy_units = []
    effects = []
    ui = UI()
    
    camera_x = 0
    camera_y = 0
    
    wave = 1
    enemies_to_spawn = 5
    enemies_spawned = 0
    wave_delay = 0
    wave_in_progress = False
    spawn_timer = 0
    
    running = True
    game_over = False
    
    while running:
        dt = clock_tick.tick(FPS)
        screen.fill(DARK_GREEN)
        
        for x in range(0, WIDTH, 50):
            for y in range(0, HEIGHT, 50):
                pygame.draw.rect(screen, LIGHT_GREEN, (x, y, 50, 50), 1)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_q and ui.controlled_unit:
                    result = ui.controlled_unit.use_skill(enemy_units, player_units)
                    if result:
                        if result.get("type") == "summon_army":
                            for _ in range(result["count"]):
                                skeleton = Unit(ui.controlled_unit.x + random.randint(-50, 50), 
                                               ui.controlled_unit.y + random.randint(-50, 50), 
                                               UnitType.SWORDSMAN, "player", enemy_castle)
                                skeleton.health = 30
                                skeleton.max_health = 30
                                skeleton.data["damage"] = 15
                                player_units.append(skeleton)
                            ui.show_message("Армия призвана!", PURPLE)
                        elif result.get("type") == "summon":
                            new_unit = Unit(ui.controlled_unit.x + random.randint(-30, 30), 
                                          ui.controlled_unit.y + random.randint(-30, 30), 
                                          result["unit_type"], "player", enemy_castle)
                            player_units.append(new_unit)
                            ui.show_message("Союзник призван!", PURPLE)
                        else:
                            ui.show_message(f"{UNITS[ui.controlled_unit.type]['skill_name']}!", PURPLE)
                        effects.append(Effect(ui.controlled_unit.x, ui.controlled_unit.y, "skill"))
                    else:
                        ui.show_message("Способность перезаряжается!", RED)
                        
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                world_x = mouse_x + camera_x
                world_y = mouse_y + camera_y
                
                if mouse_y > HEIGHT - 200:
                    units_list = list(UNITS.items())
                    for i, (unit_type, data) in enumerate(units_list[:16]):
                        row = i // 4
                        col = i % 4
                        x = 250 + col * 115
                        y = HEIGHT - 190 + row * 45
                        if x <= mouse_x <= x + 105 and y <= mouse_y <= y + 40:
                            if ui.can_afford(unit_type):
                                ui.selected_unit_type = unit_type
                                ui.show_message(f"Выбран {UNITS[unit_type]['name']}", GREEN)
                            else:
                                ui.show_message("Недостаточно золота!", RED)
                                
                elif ui.selected_unit_type and mouse_y < HEIGHT - 200 and event.button == 1:
                    if ui.buy_unit(ui.selected_unit_type):
                        new_unit = Unit(world_x, world_y, ui.selected_unit_type, "player", enemy_castle)
                        player_units.append(new_unit)
                        ui.show_message(f"Призван {UNITS[ui.selected_unit_type]['name']}", GREEN)
                        ui.selected_unit_type = None
                    else:
                        ui.show_message("Недостаточно золота!", RED)
                        
                elif event.button == 1 and mouse_y < HEIGHT - 200:
                    for unit in player_units:
                        unit.is_controlled = False
                    for unit in player_units:
                        if math.hypot(world_x - unit.x, world_y - unit.y) < 30:
                            unit.is_controlled = True
                            ui.controlled_unit = unit
                            ui.show_message(f"Управление: {UNITS[unit.type]['name']}", GOLD)
                            break
                    else:
                        ui.controlled_unit = None
        
        # Управление стрелками (для управляемого юнита)
        if ui.controlled_unit and not game_over:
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
                ui.controlled_unit.move(dx, dy)
            
            # Атака пробелом
            if keys[pygame.K_SPACE]:
                nearest_enemy = None
                min_dist = ui.controlled_unit.data["range"]
                for enemy in enemy_units:
                    dist = math.hypot(ui.controlled_unit.x - enemy.x, ui.controlled_unit.y - enemy.y)
                    if dist < min_dist:
                        min_dist = dist
                        nearest_enemy = enemy
                if nearest_enemy:
                    ui.controlled_unit.target = nearest_enemy
                    if ui.controlled_unit.cooldown == 0:
                        action = ui.controlled_unit.attack(enemy_units, player_units)
                        if action:
                            effects.append(Effect(action["target"].x, action["target"].y, "damage"))
                            if action["target"].health <= 0:
                                if action["target"] in enemy_units:
                                    enemy_units.remove(action["target"])
                                    ui.controlled_unit.add_exp(30)
                                    ui.gold += 50
                                    ui.score += 50
                                    ui.show_message(f"+50 золота, +30 XP", GREEN)
        
        # Обновление дохода и таймера
        ui.update_income()
        attack_started = ui.update_enemy_timer()
                # Волны врагов
        if attack_started:
            if not wave_in_progress and not game_over:
                wave_in_progress = True
                wave_delay = 120
                enemies_to_spawn = 3 + wave // 2
                enemies_spawned = 0
                ui.show_message(f"Волна {wave} началась!", RED)
                
            if wave_in_progress:
                if wave_delay > 0:
                    wave_delay -= 1
                elif enemies_spawned < enemies_to_spawn:
                    # Убираем spawn_timer - спавним сразу всех врагов
                    while enemies_spawned < enemies_to_spawn:
                        # Выбор типа врага
                        if wave >= 15 and random.random() < 0.1:
                            unit_type = UnitType.DRAGON
                        elif wave >= 12 and random.random() < 0.15:
                            unit_type = UnitType.DEMON
                        elif wave >= 10 and random.random() < 0.2:
                            unit_type = UnitType.PALADIN
                        elif wave >= 8 and random.random() < 0.25:
                            unit_type = UnitType.NECROMANCER
                        elif wave >= 6 and random.random() < 0.3:
                            unit_type = UnitType.ASSASSIN
                        elif wave >= 4 and random.random() < 0.35:
                            unit_type = UnitType.MAGE
                        elif wave >= 2 and random.random() < 0.4:
                            unit_type = UnitType.KNIGHT
                        else:
                            unit_type = UnitType.SWORDSMAN
                        
                        # Спавн врагов вокруг замка
                        angle = random.uniform(0, 360)
                        radius = random.uniform(100, 200)
                        spawn_x = enemy_castle.x + math.cos(math.radians(angle)) * radius
                        spawn_y = enemy_castle.y + math.sin(math.radians(angle)) * radius
                        spawn_x = max(50, min(WIDTH - 50, spawn_x))
                        spawn_y = max(50, min(HEIGHT - 50, spawn_y))
                        
                        enemy_units.append(Unit(spawn_x, spawn_y, unit_type, "enemy", player_castle))
                        enemies_spawned += 1
                        
                elif len(enemy_units) == 0:
                    wave_in_progress = False
                    wave += 1
                    ui.wave = wave
                    bonus = 200 + wave * 20
                    ui.gold += bonus
                    ui.score += bonus
                    ui.show_message(f"Волна {wave} пройдена! +{bonus} золота", GOLD)
        
        # ========== ОБНОВЛЕНИЕ СОЮЗНИКОВ ==========
        new_units = []
        for unit in player_units[:]:
            # Автоматическое обновление для всех союзников
            action = unit.update_auto(enemy_units, player_units)
            if action:
                if action.get("type") == "damage":
                    effects.append(Effect(action["target"].x, action["target"].y, "damage"))
                    if action["target"].health <= 0:
                        if action["target"] in enemy_units:
                            enemy_units.remove(action["target"])
                            unit.add_exp(30)
                            ui.gold += 50
                            ui.score += 50
                            ui.show_message(f"+50 золота, +30 XP", GREEN)
                elif action.get("type") == "heal":
                    effects.append(Effect(action["target"].x, action["target"].y, "heal"))
                elif action.get("type") == "skill":
                    effects.append(Effect(unit.x, unit.y, "skill"))
                elif action.get("type") == "castle_damage":
                    effects.append(Effect(enemy_castle.x, enemy_castle.y, "damage"))
                elif action.get("type") == "summon":
                    new_units.append(action["unit"])
            
            # Обновление статусов
            if unit.cooldown > 0:
                unit.cooldown -= 1
            if unit.skill_cooldown > 0:
                unit.skill_cooldown -= 1
            if unit.invincible_timer > 0:
                unit.invincible_timer -= 1
                if unit.invincible_timer <= 0:
                    unit.invincible = False
            if unit.berserk_timer > 0:
                unit.berserk_timer -= 1
                if unit.berserk_timer <= 0:
                    unit.berserk_mult = 1
            if unit.stunned > 0:
                unit.stunned -= 1
                
            if unit.health <= 0:
                if unit.is_controlled:
                    ui.controlled_unit = None
                player_units.remove(unit)
        player_units.extend(new_units)
        
        # ========== ОБНОВЛЕНИЕ ВРАГОВ (ИСПРАВЛЕНО) ==========
        for enemy in enemy_units[:]:
            # Если у врага нет цели, находим её
            if not enemy.target or enemy.target.health <= 0:
                # Сначала атакуем юнитов игрока
                if player_units:
                    # Находим ближайшего юнита
                    nearest = min(player_units, key=lambda u: math.hypot(enemy.x - u.x, enemy.y - u.y))
                    if math.hypot(enemy.x - nearest.x, enemy.y - nearest.y) < 400:
                        enemy.target = nearest
                    else:
                        enemy.target = player_castle
                else:
                    enemy.target = player_castle
            
            # Движение к цели
            if enemy.target:
                dx = enemy.target.x - enemy.x
                dy = enemy.target.y - enemy.y
                dist = math.hypot(dx, dy)
                
                if dist > 5:
                    move_speed = min(enemy.data["speed"], dist)
                    enemy.x += move_speed * dx / dist
                    enemy.y += move_speed * dy / dist
                
                # Атака
                if dist < enemy.data["range"] and enemy.cooldown <= 0:
                    if isinstance(enemy.target, Unit):  # Атака юнита
                        enemy.target.health -= enemy.data["damage"]
                        effects.append(Effect(enemy.target.x, enemy.target.y, "damage"))
                        enemy.cooldown = enemy.data["cooldown"]
                        
                        if enemy.target.health <= 0:
                            if enemy.target in player_units:
                                if enemy.target.is_controlled:
                                    ui.controlled_unit = None
                                player_units.remove(enemy.target)
                                ui.gold += 50
                                ui.score += 50
                                ui.show_message(f"+50 золота", GREEN)
                    else:  # Атака замка
                        enemy.target.health -= enemy.data["damage"]
                        effects.append(Effect(enemy.target.x, enemy.target.y, "damage"))
                        enemy.cooldown = enemy.data["cooldown"]
            
            # Обновление статусов врага
            if enemy.stunned > 0:
                enemy.stunned -= 1
            if enemy.cooldown > 0:
                enemy.cooldown -= 1
            if enemy.skill_cooldown > 0:
                enemy.skill_cooldown -= 1
                
            # Смерть врага
            if enemy.health <= 0:
                enemy_units.remove(enemy)
                ui.gold += 30
                ui.score += 30
                ui.show_message(f"+30 золота", YELLOW)
        
        # Проверка победы/поражения
        if player_castle.health <= 0:
            game_over = True
            winner = "Враги победили!"
        elif enemy_castle.health <= 0:
            game_over = True
            winner = "Вы победили!"
            
        # Камера (следует за управляемым юнитом или центром)
        if ui.controlled_unit:
            camera_x = ui.controlled_unit.x - WIDTH//2
            camera_y = ui.controlled_unit.y - HEIGHT//2
        else:
            camera_x = player_castle.x - WIDTH//2
            camera_y = player_castle.y - HEIGHT//2
            
        camera_x = max(0, min(camera_x, 1000))
        camera_y = max(-200, min(camera_y, 200))
        
        # Обновление эффектов
        for effect in effects[:]:
            if not effect.update():
                effects.remove(effect)
                
        # Отрисовка
        player_castle.draw(camera_x, camera_y)
        enemy_castle.draw(camera_x, camera_y)
        
        for unit in player_units:
            unit.draw(camera_x, camera_y)
        for unit in enemy_units:
            unit.draw(camera_x, camera_y)
        for effect in effects:
            effect.draw(camera_x, camera_y)
            
        ui.draw()
        
        # Предпросмотр юнита при найме
        if ui.selected_unit_type and not game_over:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_y < HEIGHT - 200:
                world_x = mouse_x + camera_x
                world_y = mouse_y + camera_y
                temp_unit = Unit(world_x, world_y, ui.selected_unit_type, "player")
                temp_unit.draw(camera_x, camera_y)
                pygame.draw.circle(screen, (255, 255, 255, 100), (mouse_x, mouse_y), 30, 2)
                
        # Статистика
        units_text = small_font.render(f"Ваши юниты: {len(player_units)} | Враги: {len(enemy_units)}", True, WHITE)
        screen.blit(units_text, (WIDTH//2 - units_text.get_width()//2, 10))
        
        if ui.controlled_unit:
            ctrl_text = small_font.render(f"Управление: {UNITS[ui.controlled_unit.type]['name']} Lv.{ui.controlled_unit.level} | Стрелки - движение | ПРОБЕЛ - атака | Q - способность", True, GOLD)
            screen.blit(ctrl_text, (WIDTH//2 - ctrl_text.get_width()//2, 35))
        
        # Экран Game Over
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = title_font.render("GAME OVER!", True, RED)
            winner_text = big_font.render(winner, True, GOLD)
            score_text = font.render(f"Счёт: {ui.score} | Волна: {wave}", True, WHITE)
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(winner_text, (WIDTH//2 - winner_text.get_width()//2, HEIGHT//2 - 40))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 + 20))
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