# games/stick_war_legacy_deluxe.py
import pygame
import random
import sys
import math
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1600, 900
FPS = 60
GROUND_Y = HEIGHT - 100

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
SKY_BLUE = (135, 206, 235)
DARK_GRAY = (64, 64, 64)
LIGHT_BLUE = (173, 216, 230)
PINK = (255, 192, 203)
LIME = (50, 205, 50)
TEAL = (0, 128, 128)
CORAL = (255, 127, 80)
CRIMSON = (220, 20, 60)
DARK_BROWN = (101, 67, 33)
LIGHT_GREEN = (144, 238, 144)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("STICK WAR LEGACY DELUXE - Эпическая битва")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)
huge_font = pygame.font.SysFont("Arial", 72)

# === ЗВУКИ ===
try:
    pygame.mixer.init()
    attack_sound = pygame.mixer.Sound("assets/attack.wav")
    spawn_sound = pygame.mixer.Sound("assets/spawn.wav")
    levelup_sound = pygame.mixer.Sound("assets/levelup.wav")
    coin_sound = pygame.mixer.Sound("assets/coin.wav")
    building_sound = pygame.mixer.Sound("assets/building.wav")
except:
    class DummySound:
        def play(self): pass
    attack_sound = spawn_sound = levelup_sound = coin_sound = building_sound = DummySound()

# === ТИПЫ ЮНИТОВ ===
class UnitType(Enum):
    SWORDSMAN = "swordsman"
    ARCHER = "archer"
    MAGE = "mage"
    GIANT = "giant"
    PALADIN = "paladin"
    ASSASSIN = "assassin"
    DRUID = "druid"
    NECROMANCER = "necromancer"
    DRAGON = "dragon"
    ANGEL = "angel"

UNITS_DATA = {
    UnitType.SWORDSMAN: {
        "name": "Мечник", "health": 100, "damage": 25, "speed": 2.5, "range": 40,
        "cooldown": 30, "price": 50, "color": BLUE, "icon": "⚔️", "desc": "Сбалансированный воин"
    },
    UnitType.ARCHER: {
        "name": "Лучник", "health": 70, "damage": 20, "speed": 3, "range": 180,
        "cooldown": 40, "price": 70, "color": GREEN, "icon": "🏹", "desc": "Дальняя атака"
    },
    UnitType.MAGE: {
        "name": "Маг", "health": 60, "damage": 40, "speed": 2.2, "range": 200,
        "cooldown": 50, "price": 120, "color": PURPLE, "icon": "🔮", "desc": "Мощная магия"
    },
    UnitType.GIANT: {
        "name": "Гигант", "health": 400, "damage": 60, "speed": 1.2, "range": 50,
        "cooldown": 60, "price": 250, "color": SILVER, "icon": "💪", "desc": "Танк с огромным уроном"
    },
    UnitType.PALADIN: {
        "name": "Паладин", "health": 200, "damage": 35, "speed": 2, "range": 45,
        "cooldown": 35, "price": 180, "color": GOLD, "icon": "✨", "desc": "Лечит союзников"
    },
    UnitType.ASSASSIN: {
        "name": "Ассасин", "health": 80, "damage": 50, "speed": 4, "range": 35,
        "cooldown": 25, "price": 150, "color": BLACK, "icon": "🗡️", "desc": "Критический урон"
    },
    UnitType.DRUID: {
        "name": "Друид", "health": 90, "damage": 25, "speed": 2.3, "range": 160,
        "cooldown": 45, "price": 140, "color": DARK_GREEN, "icon": "🌿", "desc": "Призывает волков"
    },
    UnitType.NECROMANCER: {
        "name": "Некромант", "health": 80, "damage": 30, "speed": 2, "range": 170,
        "cooldown": 55, "price": 200, "color": DARK_RED, "icon": "💀", "desc": "Призывает скелетов"
    },
    UnitType.DRAGON: {
        "name": "Дракон", "health": 800, "damage": 100, "speed": 1, "range": 250,
        "cooldown": 80, "price": 1000, "color": RED, "icon": "🐉", "desc": "Легендарное создание"
    },
    UnitType.ANGEL: {
        "name": "Ангел", "health": 400, "damage": 50, "speed": 2.5, "range": 170,
        "cooldown": 50, "price": 800, "color": WHITE, "icon": "👼", "desc": "Воскрешает павших"
    },
}

# === ЮНИТ ===
class Unit:
    def __init__(self, x, y, team, unit_type, level=1):
        self.x = x
        self.y = y
        self.team = team
        self.type = unit_type
        self.data = UNITS_DATA[unit_type].copy()
        self.level = level
        self.health = self.data["health"] + (level - 1) * 20
        self.max_health = self.health
        self.damage = self.data["damage"] + (level - 1) * 5
        self.speed = self.data["speed"]
        self.range = self.data["range"]
        self.cooldown = self.data["cooldown"]
        self.attack_cooldown = 0
        self.target = None
        self.kills = 0
        self.experience = 0
        self.width = 25
        self.height = 45
        self.special_cooldown = 0
        self.show_critical = False
        
    def update(self, enemies, allies):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.special_cooldown > 0:
            self.special_cooldown -= 1
            
        if not self.target or (hasattr(self.target, 'health') and self.target.health <= 0):
            self.find_target(enemies)
            
        if self.target and hasattr(self.target, 'health') and self.target.health > 0:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            
            if dist > self.range and dist > 0:
                move = min(self.speed, dist)
                self.x += move * dx / dist
                self.y += move * dy / dist
                
            if dist <= self.range and self.attack_cooldown == 0:
                return self.attack(enemies, allies)
        return None
        
    def attack(self, enemies, allies):
        self.attack_cooldown = self.cooldown
        damage = self.damage
        
        if self.type == UnitType.ASSASSIN and random.random() < 0.3:
            damage *= 2
            self.show_critical = True
            
        if self.type == UnitType.PALADIN and random.random() < 0.2:
            for ally in allies:
                if ally.health < ally.max_health:
                    ally.health = min(ally.max_health, ally.health + 20)
                    
        if self.type == UnitType.DRUID and self.special_cooldown == 0 and random.random() < 0.1:
            self.special_cooldown = 300
            return {"type": "summon", "unit_type": UnitType.SWORDSMAN}
            
        if self.type == UnitType.NECROMANCER and self.special_cooldown == 0 and random.random() < 0.15:
            self.special_cooldown = 400
            return {"type": "summon", "unit_type": UnitType.SWORDSMAN}
            
        if self.type == UnitType.DRAGON and random.random() < 0.2:
            for enemy in enemies:
                if math.hypot(self.x - enemy.x, self.y - enemy.y) < 150:
                    enemy.health -= damage // 2
                    
        if self.type == UnitType.ANGEL and self.special_cooldown == 0 and random.random() < 0.05:
            self.special_cooldown = 600
            return {"type": "revive"}
            
        if self.target and self.target.health > 0:
            self.target.health -= damage
            return {"type": "damage", "target": self.target, "damage": damage, "attacker": self}
        return None
        
    def find_target(self, enemies):
        nearest = None
        min_dist = 800
        for enemy in enemies:
            if hasattr(enemy, 'health') and enemy.health > 0:
                dist = math.hypot(self.x - enemy.x, self.y - enemy.y)
                if dist < min_dist:
                    min_dist = dist
                    nearest = enemy
        self.target = nearest
        
    def add_experience(self, amount):
        self.experience += amount
        if self.experience >= self.level * 100:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.experience = 0
        self.max_health += 30
        self.health = self.max_health
        self.damage += 8
        levelup_sound.play()
        
    def draw(self):
        screen_x = self.x
        screen_y = self.y
        
        pygame.draw.ellipse(screen, BLACK, (screen_x - 15, screen_y + 5, 30, 10))
        
        pygame.draw.line(screen, self.data["color"], (screen_x, screen_y - self.height), (screen_x, screen_y), 5)
        
        if self.target and self.target.health > 0 and math.hypot(self.x - self.target.x, self.y - self.target.y) < self.range:
            pygame.draw.line(screen, self.data["color"], (screen_x, screen_y - self.height + 15), (screen_x + 20, screen_y - self.height + 5), 4)
            pygame.draw.line(screen, self.data["color"], (screen_x, screen_y - self.height + 15), (screen_x - 20, screen_y - self.height + 5), 4)
        else:
            pygame.draw.line(screen, self.data["color"], (screen_x, screen_y - self.height + 15), (screen_x + 15, screen_y - self.height + 25), 4)
            pygame.draw.line(screen, self.data["color"], (screen_x, screen_y - self.height + 15), (screen_x - 15, screen_y - self.height + 25), 4)
            
        pygame.draw.line(screen, self.data["color"], (screen_x, screen_y), (screen_x + 12, screen_y + 20), 4)
        pygame.draw.line(screen, self.data["color"], (screen_x, screen_y), (screen_x - 12, screen_y + 20), 4)
        
        pygame.draw.circle(screen, self.data["color"], (screen_x, screen_y - self.height - 8), 10)
        pygame.draw.circle(screen, WHITE, (screen_x - 4, screen_y - self.height - 10), 3)
        pygame.draw.circle(screen, WHITE, (screen_x + 4, screen_y - self.height - 10), 3)
        pygame.draw.circle(screen, BLACK, (screen_x - 4, screen_y - self.height - 10), 1.5)
        pygame.draw.circle(screen, BLACK, (screen_x + 4, screen_y - self.height - 10), 1.5)
        
        if self.level >= 3:
            pygame.draw.polygon(screen, GOLD, [
                (screen_x - 8, screen_y - self.height - 15),
                (screen_x, screen_y - self.height - 25),
                (screen_x + 8, screen_y - self.height - 15)
            ])
            
        weapon_x = screen_x + 15
        weapon_y = screen_y - self.height + 5
        if self.type == UnitType.SWORDSMAN:
            pygame.draw.line(screen, SILVER, (weapon_x, weapon_y), (weapon_x + 25, weapon_y - 10), 4)
        elif self.type == UnitType.ARCHER:
            pygame.draw.line(screen, BROWN, (weapon_x, weapon_y), (weapon_x + 25, weapon_y - 5), 4)
            pygame.draw.line(screen, BROWN, (weapon_x + 25, weapon_y - 5), (weapon_x + 30, weapon_y), 3)
        elif self.type == UnitType.MAGE:
            pygame.draw.circle(screen, PURPLE, (weapon_x + 15, weapon_y - 5), 10)
        elif self.type == UnitType.GIANT:
            pygame.draw.line(screen, DARK_RED, (weapon_x, weapon_y), (weapon_x + 35, weapon_y - 15), 8)
        elif self.type == UnitType.PALADIN:
            pygame.draw.circle(screen, GOLD, (weapon_x + 15, weapon_y - 5), 8)
        elif self.type == UnitType.ASSASSIN:
            pygame.draw.line(screen, DARK_RED, (weapon_x, weapon_y), (weapon_x + 20, weapon_y - 15), 3)
        elif self.type == UnitType.DRUID:
            pygame.draw.circle(screen, GREEN, (weapon_x + 15, weapon_y - 5), 8)
        elif self.type == UnitType.NECROMANCER:
            pygame.draw.circle(screen, DARK_RED, (weapon_x + 15, weapon_y - 5), 8)
        elif self.type == UnitType.DRAGON:
            pygame.draw.circle(screen, RED, (weapon_x + 20, weapon_y - 10), 12)
        elif self.type == UnitType.ANGEL:
            pygame.draw.circle(screen, WHITE, (weapon_x + 15, weapon_y - 5), 8)
            
        bar_width = 40
        hp_ratio = max(0, self.health / self.max_health)
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 20, bar_width, 6))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 20, bar_width * hp_ratio, 6))
        
        exp_ratio = min(1.0, self.experience / (self.level * 100))
        pygame.draw.rect(screen, BLUE, (screen_x - bar_width//2, screen_y - self.height - 28, bar_width * exp_ratio, 4))
        
        icon_text = small_font.render(self.data["icon"], True, WHITE)
        screen.blit(icon_text, (screen_x - 8, screen_y - self.height - 32))

# === ЗДАНИЯ ===
class Building:
    def __init__(self, x, y, building_type, team):
        self.x = x
        self.y = y
        self.type = building_type
        self.team = team
        self.width = 70
        self.height = 90
        self.health = 800
        self.max_health = 800
        self.production_timer = 0
        self.level = 1
        self.attack_cooldown = 0
        
        if building_type == "statue":
            self.color = GOLD if team == "player" else DARK_RED
            self.name = "Статуя"
            self.health = 1500
            self.max_health = 1500
        elif building_type == "barracks":
            self.color = BROWN if team == "player" else DARK_RED
            self.name = "Казарма"
        elif building_type == "mine":
            self.color = GRAY if team == "player" else DARK_GRAY
            self.name = "Шахта"
        elif building_type == "tower":
            self.color = BLUE if team == "player" else RED
            self.name = "Башня"
            
    def update(self, enemies):
        if self.production_timer > 0:
            self.production_timer -= 1
            
        if self.type == "tower" and self.attack_cooldown <= 0:
            for enemy in enemies:
                if hasattr(enemy, 'health') and enemy.health > 0:
                    if math.hypot(self.x - enemy.x, self.y - enemy.y) < 300:
                        enemy.health -= 20
                        self.attack_cooldown = 60
                        break
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
    def produce_unit(self, unit_type, level=1):
        if self.production_timer == 0 and self.type == "barracks":
            self.production_timer = 50
            return Unit(self.x, self.y - 50, self.team, unit_type, level)
        return None
        
    def upgrade(self):
        if self.level < 5:
            self.level += 1
            self.max_health += 200
            self.health = self.max_health
            return True
        return False
        
    def draw(self):
        screen_x = self.x
        screen_y = self.y
        
        pygame.draw.rect(screen, self.color, (screen_x - self.width//2, screen_y - self.height, self.width, self.height))
        pygame.draw.rect(screen, WHITE, (screen_x - self.width//2, screen_y - self.height, self.width, self.height), 3)
        
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x - name_text.get_width()//2, screen_y - self.height - 25))
        
        level_text = small_font.render(f"Lv.{self.level}", True, GOLD)
        screen.blit(level_text, (screen_x - 20, screen_y - self.height - 15))
        
        bar_width = self.width
        hp_ratio = max(0, self.health / self.max_health)
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 10, bar_width, 6))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 10, bar_width * hp_ratio, 6))
        
        if self.type == "statue":
            pygame.draw.circle(screen, self.color, (screen_x, screen_y - self.height + 25), 25)
            pygame.draw.line(screen, self.color, (screen_x, screen_y - self.height + 50), (screen_x, screen_y - 15), 6)
            flag_color = BLUE if self.team == "player" else RED
            pygame.draw.polygon(screen, flag_color, [(screen_x, screen_y - 55), (screen_x + 20, screen_y - 45), (screen_x, screen_y - 35)])
        elif self.type == "barracks":
            pygame.draw.rect(screen, (100, 50, 0), (screen_x - 25, screen_y - self.height + 25, 50, 35))
            pygame.draw.circle(screen, BLACK, (screen_x, screen_y - self.height + 42), 6)
        elif self.type == "mine":
            pygame.draw.rect(screen, GOLD, (screen_x - 20, screen_y - self.height + 35, 40, 25))
            pygame.draw.circle(screen, YELLOW, (screen_x, screen_y - self.height + 47), 6)
        elif self.type == "tower":
            pygame.draw.rect(screen, self.color, (screen_x - 20, screen_y - self.height + 20, 40, 50))
            pygame.draw.circle(screen, RED, (screen_x, screen_y - self.height + 25), 10)

# === ИГРОК ===
class Player:
    def __init__(self):
        self.gold = 800
        self.income = 60
        self.income_timer = 0
        self.score = 0
        self.wave = 1
        self.kills = 0
        self.upgrade_points = 0
        
    def update_income(self):
        self.income_timer += 1
        if self.income_timer >= 180:
            self.income_timer = 0
            self.gold += self.income
            return True
        return False

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.selected_unit_type = UnitType.SWORDSMAN
        self.show_upgrade_menu = False
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, player_units, enemy_units, player_buildings, enemy_buildings):
        pygame.draw.rect(screen, (20, 20, 40), (0, 0, WIDTH, 100))
        pygame.draw.rect(screen, GOLD, (0, 0, WIDTH, 3))
        
        gold_text = big_font.render(f"💰 {player.gold}", True, GOLD)
        screen.blit(gold_text, (20, 15))
        
        income_text = font.render(f"+{player.income}/3с", True, GREEN)
        screen.blit(income_text, (20, 55))
        
        wave_text = big_font.render(f"🌊 Волна {player.wave}", True, CYAN)
        screen.blit(wave_text, (WIDTH//2 - 100, 25))
        
        kills_text = font.render(f"💀 Убито: {player.kills}", True, RED)
        screen.blit(kills_text, (WIDTH//2 - 80, 65))
        
        score_text = font.render(f"🏆 Счёт: {player.score}", True, YELLOW)
        screen.blit(score_text, (WIDTH - 250, 25))
        
        points_text = font.render(f"⭐ Очки улучшений: {player.upgrade_points}", True, PURPLE)
        screen.blit(points_text, (WIDTH - 280, 65))
        
        player_statue = next((b for b in player_buildings if b.type == "statue"), None)
        enemy_statue = next((b for b in enemy_buildings if b.type == "statue"), None)
        
        if player_statue:
            hp_ratio = max(0, player_statue.health / player_statue.max_health)
            pygame.draw.rect(screen, DARK_RED, (WIDTH//2 - 100, 10, 200, 15))
            pygame.draw.rect(screen, GREEN, (WIDTH//2 - 100, 10, 200 * hp_ratio, 15))
            statue_text = small_font.render(f"Статуя: {int(player_statue.health)}/{int(player_statue.max_health)}", True, WHITE)
            screen.blit(statue_text, (WIDTH//2 - 60, 28))
            
        y_offset = HEIGHT - 130
        pygame.draw.rect(screen, (20, 20, 40), (0, y_offset, WIDTH, 130))
        pygame.draw.rect(screen, GOLD, (0, y_offset, WIDTH, 2))
        
        units = list(UNITS_DATA.items())
        for i, (unit_type, data) in enumerate(units[:8]):
            x = 50 + i * 140
            affordable = player.gold >= data["price"]
            color = GREEN if affordable else GRAY
            pygame.draw.rect(screen, (40, 40, 60), (x, y_offset + 10, 120, 50))
            pygame.draw.rect(screen, color, (x, y_offset + 10, 120, 50), 2)
            
            icon_text = big_font.render(data["icon"], True, color)
            screen.blit(icon_text, (x + 10, y_offset + 18))
            
            name_text = small_font.render(data["name"], True, WHITE)
            screen.blit(name_text, (x + 45, y_offset + 18))
            
            price_text = small_font.render(f"{data['price']}💰", True, GOLD)
            screen.blit(price_text, (x + 45, y_offset + 38))
            
            if self.selected_unit_type == unit_type:
                pygame.draw.rect(screen, GOLD, (x, y_offset + 10, 120, 50), 3)
                
        build_x = WIDTH - 300
        pygame.draw.rect(screen, (40, 40, 60), (build_x, y_offset + 10, 120, 50))
        pygame.draw.rect(screen, BLUE, (build_x, y_offset + 10, 120, 50), 2)
        build_text = small_font.render("Построить башню", True, WHITE)
        screen.blit(build_text, (build_x + 20, y_offset + 25))
        build_price = small_font.render("200💰", True, GOLD)
        screen.blit(build_price, (build_x + 30, y_offset + 45))
        
        pygame.draw.rect(screen, (40, 40, 60), (build_x + 140, y_offset + 10, 120, 50))
        pygame.draw.rect(screen, PURPLE, (build_x + 140, y_offset + 10, 120, 50), 2)
        upgrade_text = small_font.render("Улучшить U", True, WHITE)
        screen.blit(upgrade_text, (build_x + 165, y_offset + 25))
        
        if self.selected_unit_type:
            data = UNITS_DATA[self.selected_unit_type]
            desc_text = small_font.render(data["desc"], True, GRAY)
            screen.blit(desc_text, (WIDTH//2 - 150, HEIGHT - 40))
            
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 80))
            self.message_timer -= 1
            
        controls = small_font.render("1-8 - выбрать юнита | ЛКМ на казарму - создать юнита | U - улучшить здание | B - построить башню", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 22))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player_statue = Building(200, GROUND_Y - 50, "statue", "player")
    player_barracks = Building(350, GROUND_Y - 50, "barracks", "player")
    player_mine = Building(100, GROUND_Y - 50, "mine", "player")
    
    enemy_statue = Building(WIDTH - 200, GROUND_Y - 50, "statue", "enemy")
    enemy_barracks = Building(WIDTH - 350, GROUND_Y - 50, "barracks", "enemy")
    enemy_mine = Building(WIDTH - 100, GROUND_Y - 50, "mine", "enemy")
    enemy_tower = Building(WIDTH - 500, GROUND_Y - 50, "tower", "enemy")
    
    player_buildings = [player_statue, player_barracks, player_mine]
    enemy_buildings = [enemy_statue, enemy_barracks, enemy_mine, enemy_tower]
    
    player_units = []
    enemy_units = []
    
    for i in range(4):
        player_units.append(Unit(300 + i * 45, GROUND_Y - 50, "player", UnitType.SWORDSMAN))
    for i in range(5):
        enemy_units.append(Unit(WIDTH - 300 + i * 45, GROUND_Y - 50, "enemy", UnitType.SWORDSMAN))
        enemy_units.append(Unit(WIDTH - 400 + i * 45, GROUND_Y - 50, "enemy", UnitType.ARCHER))
    
    player = Player()
    ui = UI()
    
    running = True
    game_over = False
    winner = None
    
    enemy_production_timer = 0
    wave_timer = 0
    wave_in_progress = False
    
    while running:
        dt = clock_tick.tick(FPS)
        
        screen.fill(SKY_BLUE)
        pygame.draw.rect(screen, DARK_GREEN, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        
        cloud_x = (pygame.time.get_ticks() // 100) % (WIDTH + 200) - 100
        pygame.draw.ellipse(screen, WHITE, (cloud_x, 80, 120, 70))
        pygame.draw.ellipse(screen, WHITE, (cloud_x + 250, 60, 100, 60))
        pygame.draw.ellipse(screen, WHITE, (cloud_x + 500, 100, 130, 80))
        pygame.draw.circle(screen, YELLOW, (WIDTH - 80, 80), 40)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_1:
                    ui.selected_unit_type = UnitType.SWORDSMAN
                    ui.show_message(f"Выбран: Мечник (50💰)", GREEN)
                elif event.key == pygame.K_2:
                    ui.selected_unit_type = UnitType.ARCHER
                    ui.show_message(f"Выбран: Лучник (70💰)", GREEN)
                elif event.key == pygame.K_3:
                    ui.selected_unit_type = UnitType.MAGE
                    ui.show_message(f"Выбран: Маг (120💰)", GREEN)
                elif event.key == pygame.K_4:
                    ui.selected_unit_type = UnitType.GIANT
                    ui.show_message(f"Выбран: Гигант (250💰)", GREEN)
                elif event.key == pygame.K_5:
                    ui.selected_unit_type = UnitType.PALADIN
                    ui.show_message(f"Выбран: Паладин (180💰)", GREEN)
                elif event.key == pygame.K_6:
                    ui.selected_unit_type = UnitType.ASSASSIN
                    ui.show_message(f"Выбран: Ассасин (150💰)", GREEN)
                elif event.key == pygame.K_7:
                    ui.selected_unit_type = UnitType.DRUID
                    ui.show_message(f"Выбран: Друид (140💰)", GREEN)
                elif event.key == pygame.K_8:
                    ui.selected_unit_type = UnitType.NECROMANCER
                    ui.show_message(f"Выбран: Некромант (200💰)", GREEN)
                elif event.key == pygame.K_u:
                    if player.upgrade_points > 0:
                        if player_barracks.upgrade():
                            player.upgrade_points -= 1
                            ui.show_message("Казарма улучшена!", GOLD)
                        else:
                            ui.show_message("Максимальный уровень!", RED)
                elif event.key == pygame.K_b:
                    if player.gold >= 200:
                        player.gold -= 200
                        tower = Building(player_barracks.x + 100, GROUND_Y - 50, "tower", "player")
                        player_buildings.append(tower)
                        ui.show_message("Башня построена!", GREEN)
                    else:
                        ui.show_message("Недостаточно золота!", RED)
                        
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                if event.button == 1:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if (abs(mouse_x - player_barracks.x) < player_barracks.width//2 and
                        abs(mouse_y - (player_barracks.y - player_barracks.height//2)) < player_barracks.height//2):
                        price = UNITS_DATA[ui.selected_unit_type]["price"]
                        if player.gold >= price:
                            player.gold -= price
                            level = player_barracks.level
                            new_unit = player_barracks.produce_unit(ui.selected_unit_type, level)
                            if new_unit:
                                player_units.append(new_unit)
                                ui.show_message(f"Создан {UNITS_DATA[ui.selected_unit_type]['name']} ур.{level}!", GREEN)
                                spawn_sound.play()
                        else:
                            ui.show_message(f"Недостаточно золота! Нужно {price}", RED)
                            
        if player.update_income():
            coin_sound.play()
            ui.show_message(f"+{player.income} золота от шахты", YELLOW)
            
        if not wave_in_progress and not game_over:
            wave_in_progress = True
            wave_timer = 90
            enemies_to_spawn = 3 + player.wave // 2
            enemies_spawned = 0
            
        if wave_in_progress:
            if wave_timer > 0:
                wave_timer -= 1
            elif enemies_spawned < enemies_to_spawn:
                if random.randint(1, 30) == 1:
                    if player.wave >= 20 and random.random() < 0.1:
                        unit_type = UnitType.DRAGON
                    elif player.wave >= 15 and random.random() < 0.15:
                        unit_type = UnitType.ANGEL
                    elif player.wave >= 12 and random.random() < 0.2:
                        unit_type = UnitType.NECROMANCER
                    elif player.wave >= 8 and random.random() < 0.25:
                        unit_type = UnitType.PALADIN
                    elif player.wave >= 5 and random.random() < 0.3:
                        unit_type = UnitType.MAGE
                    else:
                        unit_type = random.choice([UnitType.SWORDSMAN, UnitType.ARCHER])
                        
                    level = min(5, 1 + player.wave // 5)
                    new_unit = enemy_barracks.produce_unit(unit_type, level)
                    if new_unit:
                        enemy_units.append(new_unit)
                        enemies_spawned += 1
            elif len(enemy_units) == 0:
                wave_in_progress = False
                player.wave += 1
                bonus = 200 + player.wave * 15
                player.gold += bonus
                player.score += bonus
                player.upgrade_points += 1
                ui.show_message(f"Волна {player.wave} пройдена! +{bonus} золота, +1 очко улучшения", GOLD)
                
        for building in player_buildings:
            building.update(enemy_units)
        for building in enemy_buildings:
            building.update(player_units)
            
        new_units = []
        for unit in player_units[:]:
            action = unit.update(enemy_units, player_units)
            if action:
                if action.get("type") == "damage" and action["target"].health <= 0:
                    if action["target"] in enemy_units:
                        enemy_units.remove(action["target"])
                        unit.add_experience(30)
                        player.kills += 1
                        player.score += 10
                elif action.get("type") == "summon":
                    new_unit = Unit(unit.x + random.randint(-30, 30), unit.y - 30, "player", action["unit_type"], 1)
                    new_units.append(new_unit)
            if unit.health <= 0:
                player_units.remove(unit)
        player_units.extend(new_units)
        
        for unit in enemy_units[:]:
            action = unit.update(player_units, enemy_units)
            if action and action.get("type") == "damage" and action["target"].health <= 0:
                if action["target"] in player_units:
                    player_units.remove(action["target"])
            if unit.health <= 0:
                enemy_units.remove(unit)
                
        for unit in enemy_units:
            for building in player_buildings:
                if (abs(unit.x - building.x) < building.width//2 + 30 and
                    abs(unit.y - (building.y - building.height//2)) < building.height//2 + 30):
                    building.health -= unit.damage // 2
                    break
                    
        for unit in player_units:
            for building in enemy_buildings:
                if (abs(unit.x - building.x) < building.width//2 + 30 and
                    abs(unit.y - (building.y - building.height//2)) < building.height//2 + 30):
                    building.health -= unit.damage // 2
                    break
                    
        if player_statue.health <= 0:
            game_over = True
            winner = "enemy"
        elif enemy_statue.health <= 0:
            game_over = True
            winner = "player"
            
        for x in range(0, WIDTH, 50):
            pygame.draw.line(screen, (0, 120, 0), (x, GROUND_Y), (x, HEIGHT), 2)
            
        for building in player_buildings:
            building.draw()
        for building in enemy_buildings:
            building.draw()
            
        for unit in player_units:
            unit.draw()
        for unit in enemy_units:
            unit.draw()
            
        ui.draw(player, player_units, enemy_units, player_buildings, enemy_buildings)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if winner == "player":
                end_text = huge_font.render("ПОБЕДА!", True, GOLD)
                end_text2 = title_font.render("Вы уничтожили вражескую статую!", True, WHITE)
            else:
                end_text = huge_font.render("ПОРАЖЕНИЕ...", True, RED)
                end_text2 = title_font.render("Ваша статуя разрушена!", True, WHITE)
                
            screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(end_text2, (WIDTH//2 - end_text2.get_width()//2, HEIGHT//2 - 30))
            
            score_text = big_font.render(f"Счёт: {player.score} | Волна: {player.wave} | Убито: {player.kills}", True, CYAN)
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 + 40))
            
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 110))
            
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