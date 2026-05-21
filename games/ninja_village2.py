# games/ninja_village2.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1400, 800
FPS = 60
GRAVITY = 0.8
JUMP_POWER = -12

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
DARK_GRAY = (64, 64, 64)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 100)
PINK = (255, 192, 203)
LIME = (50, 205, 50)
TEAL = (0, 128, 128)
DARK_ORANGE = (255, 140, 0)
LIGHT_GREEN = (144, 238, 144)
DARK_PURPLE = (48, 25, 52)
SKY_BLUE = (135, 206, 235)
SAND = (238, 214, 175)
DARK_BROWN = (101, 67, 33)
NIGHT_BLUE = (25, 25, 50)
CRIMSON = (220, 20, 60)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NINJA VILLAGE 2 - Месть ниндзя")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)
huge_font = pygame.font.SysFont("Arial", 60)

# === ИГРОК (НИНДЗЯ) ===
class Ninja:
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
        self.mana = 150
        self.max_mana = 150
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        self.gold = 500
        self.kills = 0
        self.damage_bonus = 0
        self.speed_bonus = 0
        self.defense_bonus = 0
        
        self.skills = {
            "fireball": {"level": 1, "damage": 30, "cost": 15, "cooldown": 40, "current_cooldown": 0, "name": "Огненный шар", "icon": "🔥"},
            "ice_arrow": {"level": 1, "damage": 25, "cost": 12, "cooldown": 35, "current_cooldown": 0, "name": "Ледяная стрела", "icon": "❄️"},
            "wind_slash": {"level": 1, "damage": 35, "cost": 20, "cooldown": 50, "current_cooldown": 0, "name": "Ветряной клинок", "icon": "🌪️"},
            "healing": {"level": 1, "heal": 30, "cost": 25, "cooldown": 120, "current_cooldown": 0, "name": "Исцеление", "icon": "💚"},
            "teleport": {"level": 1, "cost": 30, "cooldown": 180, "current_cooldown": 0, "name": "Телепортация", "icon": "🌀"},
        }
        
        self.inventory = {
            "health_potion": 5, "mana_potion": 5, "power_potion": 2,
            "speed_potion": 2, "defense_potion": 2
        }
        
        self.weapon = {"name": "Катана", "damage": 25, "level": 1}
        self.armor = {"name": "Кожанная броня", "defense": 10, "level": 1}
        
        self.attack_cooldown = 0
        self.invincible_timer = 0
        self.power_timer = 0
        self.speed_timer = 0
        self.defense_timer = 0
        
    def move(self, dx):
        speed = 5 + self.speed_bonus
        self.vel_x = dx * speed
        self.facing_right = dx > 0 if dx != 0 else self.facing_right
        
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            
    def update(self, platforms):
        self.vel_y += GRAVITY
        self.x += self.vel_x
        self.y += self.vel_y
        
        self.on_ground = False
        player_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        for platform in platforms:
            plat_rect = pygame.Rect(platform.x, platform.y, platform.width, platform.height)
            if player_rect.colliderect(plat_rect):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = platform.y + platform.height
                    self.vel_y = 0
                    
        self.x = max(20, min(self.x, 4000 - self.width))
        self.y = max(0, min(self.y, 800 - self.height))
        
        # Таймеры
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.damage_bonus = 0
        if self.speed_timer > 0:
            self.speed_timer -= 1
            if self.speed_timer <= 0:
                self.speed_bonus = 0
        if self.defense_timer > 0:
            self.defense_timer -= 1
            if self.defense_timer <= 0:
                self.defense_bonus = 0
                
        # Кулдауны скиллов
        for skill in self.skills.values():
            if skill["current_cooldown"] > 0:
                skill["current_cooldown"] -= 1
            
        # Восстановление маны
        if self.mana < self.max_mana:
            self.mana += 0.3
            
    def attack(self, target):
        if self.attack_cooldown <= 0 and target:
            damage = self.weapon["damage"] + self.damage_bonus + self.level * 2
            target.health -= damage
            self.attack_cooldown = 20
            return damage
        return 0
        
    def use_skill(self, skill_name, targets):
        skill = self.skills.get(skill_name)
        if not skill:
            return 0, None
            
        if self.mana < skill["cost"]:
            return 0, "no_mana"
            
        if skill["current_cooldown"] > 0:
            return 0, "cooldown"
            
        self.mana -= skill["cost"]
        skill["current_cooldown"] = skill["cooldown"]
        
        if skill_name == "fireball":
            damage = skill["damage"] * skill["level"]
            # Атака ближайшего врага
            for target in targets:
                dist = math.hypot(target.x - self.x, target.y - self.y)
                if dist < 200:
                    target.health -= damage
                    return damage, "fireball"
            return 0, "no_target"
            
        elif skill_name == "ice_arrow":
            damage = skill["damage"] * skill["level"]
            for target in targets:
                dist = math.hypot(target.x - self.x, target.y - self.y)
                if dist < 180:
                    target.health -= damage
                    target.speed = max(0.5, target.speed - 0.5)
                    return damage, "ice"
            return 0, "no_target"
            
        elif skill_name == "wind_slash":
            damage = skill["damage"] * skill["level"]
            for target in targets:
                if abs(target.x - self.x) < 150:
                    target.health -= damage
            return damage, "wind"
            
        elif skill_name == "healing":
            heal = skill["heal"] * skill["level"]
            self.health = min(self.max_health, self.health + heal)
            return heal, "heal"
            
        elif skill_name == "teleport":
            # Телепорт вправо
            self.x = min(self.x + 200, 3950)
            self.y = max(50, self.y - 100)
            return 0, "teleport"
            
        return 0, None
        
    def use_potion(self, potion_type):
        if self.inventory.get(potion_type, 0) > 0:
            self.inventory[potion_type] -= 1
            if potion_type == "health_potion":
                self.health = min(self.max_health, self.health + 60)
                return "health"
            elif potion_type == "mana_potion":
                self.mana = min(self.max_mana, self.mana + 60)
                return "mana"
            elif potion_type == "power_potion":
                self.damage_bonus = 20
                self.power_timer = 300
                return "power"
            elif potion_type == "speed_potion":
                self.speed_bonus = 3
                self.speed_timer = 300
                return "speed"
            elif potion_type == "defense_potion":
                self.defense_bonus = 15
                self.defense_timer = 300
                return "defense"
        return None
        
    def upgrade_weapon(self):
        if self.weapon["level"] < 5 and self.gold >= 200:
            self.gold -= 200
            self.weapon["level"] += 1
            self.weapon["damage"] += 10
            return True
        return False
        
    def upgrade_armor(self):
        if self.armor["level"] < 5 and self.gold >= 200:
            self.gold -= 200
            self.armor["level"] += 1
            self.armor["defense"] += 8
            return True
        return False
        
    def upgrade_skill(self, skill_name):
        if skill_name in self.skills and self.skills[skill_name]["level"] < 5 and self.gold >= 150:
            self.gold -= 150
            self.skills[skill_name]["level"] += 1
            return True
        return False
        
    def add_exp(self, amount):
        self.exp += amount
        while self.exp >= self.exp_to_next:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.2)
        self.max_health += 15
        self.health = self.max_health
        self.max_mana += 10
        self.mana = self.max_mana
        
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            defense = self.armor["defense"] + self.defense_bonus
            actual_damage = max(1, damage - defense)
            self.health -= actual_damage
            self.invincible_timer = 60
            return True
        return False
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Тело
        pygame.draw.rect(screen, DARK_BLUE, (screen_x - 15, screen_y - 30, 30, 40))
        # Голова
        pygame.draw.circle(screen, (255, 200, 150), (screen_x, screen_y - 35), 12)
        # Повязка
        pygame.draw.rect(screen, DARK_RED, (screen_x - 12, screen_y - 40, 24, 8))
        
        # Глаза
        eye_color = RED if self.invincible_timer > 0 else WHITE
        pygame.draw.circle(screen, eye_color, (screen_x - 5, screen_y - 38), 3)
        pygame.draw.circle(screen, eye_color, (screen_x + 5, screen_y - 38), 3)
        pygame.draw.circle(screen, BLACK, (screen_x - 5, screen_y - 38), 2)
        pygame.draw.circle(screen, BLACK, (screen_x + 5, screen_y - 38), 2)
        
        # Оружие
        if self.facing_right:
            pygame.draw.line(screen, SILVER, (screen_x + 12, screen_y - 25), (screen_x + 40, screen_y - 35), 5)
        else:
            pygame.draw.line(screen, SILVER, (screen_x - 12, screen_y - 25), (screen_x - 40, screen_y - 35), 5)
            
        # Эффекты
        if self.power_timer > 0:
            pygame.draw.circle(screen, RED, (screen_x, screen_y - 20), 20, 2)
        if self.speed_timer > 0:
            pygame.draw.circle(screen, CYAN, (screen_x, screen_y - 20), 24, 2)
        if self.defense_timer > 0:
            pygame.draw.circle(screen, GOLD, (screen_x, screen_y - 20), 28, 2)
            
        # Полоски статуса
        bar_width = 70
        hp_ratio = max(0, self.health / self.max_health)
        mp_ratio = max(0, self.mana / self.max_mana)
        exp_ratio = max(0, self.exp / self.exp_to_next)
        
        pygame.draw.rect(screen, RED, (screen_x - 35, screen_y - 58, bar_width, 7))
        pygame.draw.rect(screen, GREEN, (screen_x - 35, screen_y - 58, bar_width * hp_ratio, 7))
        pygame.draw.rect(screen, BLUE, (screen_x - 35, screen_y - 49, bar_width, 5))
        pygame.draw.rect(screen, CYAN, (screen_x - 35, screen_y - 49, bar_width * mp_ratio, 5))
        pygame.draw.rect(screen, GOLD, (screen_x - 35, screen_y - 42, bar_width * exp_ratio, 3))

# === ВРАГ ===
class Enemy:
    def __init__(self, x, y, enemy_type, level=1):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.level = level
        
        if enemy_type == "shadow_ninja":
            self.health = 100 + level * 15
            self.max_health = self.health
            self.damage = 18
            self.speed = 2
            self.color = BLACK
            self.icon = "🥷"
            self.exp = 60
            self.gold = 40
        elif enemy_type == "fire_mage":
            self.health = 80 + level * 12
            self.max_health = self.health
            self.damage = 22
            self.speed = 1.5
            self.color = RED
            self.icon = "🔥"
            self.exp = 70
            self.gold = 50
        elif enemy_type == "ice_mage":
            self.health = 80 + level * 12
            self.max_health = self.health
            self.damage = 20
            self.speed = 1.5
            self.color = CYAN
            self.icon = "❄️"
            self.exp = 70
            self.gold = 50
        elif enemy_type == "oni":
            self.health = 200 + level * 20
            self.max_health = self.health
            self.damage = 30
            self.speed = 1
            self.color = DARK_RED
            self.icon = "👹"
            self.exp = 150
            self.gold = 100
        elif enemy_type == "dragon":
            self.health = 800 + level * 50
            self.max_health = self.health
            self.damage = 40
            self.speed = 0.8
            self.color = DARK_ORANGE
            self.icon = "🐉"
            self.exp = 500
            self.gold = 300
            
        self.width = 35
        self.height = 45
        self.attack_cooldown = 0
        self.vel_y = 0
        self.on_ground = False
        
    def update(self, player, platforms):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        # ИИ: движение к игроку
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        
        if dist > 30:
            if dist > 0:
                self.x += self.speed * dx / dist
                self.y += self.speed * dy / dist
        elif self.attack_cooldown == 0:
            player.take_damage(self.damage)
            self.attack_cooldown = 60
                
        # Гравитация
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        # Коллизии с платформами
        self.on_ground = False
        enemy_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        for platform in platforms:
            plat_rect = pygame.Rect(platform.x, platform.y, platform.width, platform.height)
            if enemy_rect.colliderect(plat_rect):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = platform.y + platform.height
                    self.vel_y = 0
                    
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        if screen_x < -50 or screen_x > WIDTH + 50:
            return
            
        pygame.draw.rect(screen, self.color, (screen_x - 17, screen_y - 35, 34, 45))
        pygame.draw.circle(screen, (255, 200, 150), (screen_x, screen_y - 40), 12)
        
        # Глаза
        eye_color = YELLOW
        pygame.draw.circle(screen, eye_color, (screen_x - 5, screen_y - 42), 4)
        pygame.draw.circle(screen, eye_color, (screen_x + 5, screen_y - 42), 4)
        
        # Иконка
        icon_text = small_font.render(self.icon, True, WHITE)
        screen.blit(icon_text, (screen_x - 12, screen_y - 60))
        
        # HP бар
        bar_width = 45
        hp_ratio = max(0, self.health / self.max_health)
        pygame.draw.rect(screen, RED, (screen_x - 22, screen_y - 52, bar_width, 5))
        pygame.draw.rect(screen, GREEN, (screen_x - 22, screen_y - 52, bar_width * hp_ratio, 5))

# === ПЛАТФОРМА ===
class Platform:
    def __init__(self, x, y, width, height, color=GRAY):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        
    def draw(self, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        if -100 <= screen_x <= WIDTH + 100:
            pygame.draw.rect(screen, self.color, (screen_x, screen_y, self.width, self.height))
            pygame.draw.rect(screen, DARK_GRAY, (screen_x, screen_y, self.width, self.height), 2)

# === МИР ===
class World:
    def __init__(self):
        self.platforms = []
        self.enemies = []
        self.create_world()
        
    def create_world(self):
        # Земля
        self.platforms.append(Platform(0, 750, 4000, 50, DARK_GREEN))
        
        # Платформы
        platform_positions = [
            (200, 700, 150, 20), (400, 650, 150, 20), (600, 600, 150, 20),
            (800, 650, 150, 20), (1000, 700, 150, 20), (1200, 650, 150, 20),
            (1400, 600, 150, 20), (1600, 650, 150, 20), (1800, 700, 150, 20),
            (2000, 650, 150, 20), (2200, 600, 150, 20), (2400, 650, 150, 20),
            (2600, 700, 150, 20), (2800, 650, 150, 20), (3000, 600, 150, 20),
            (3200, 650, 150, 20), (3400, 700, 150, 20), (3600, 650, 150, 20),
            (3800, 600, 150, 20)
        ]
        for x, y, w, h in platform_positions:
            self.platforms.append(Platform(x, y, w, h, BROWN))
            
        # Враги
        enemy_positions = [
            (300, 650, "shadow_ninja"), (500, 600, "fire_mage"), (700, 550, "ice_mage"),
            (900, 600, "shadow_ninja"), (1100, 650, "oni"), (1300, 600, "fire_mage"),
            (1500, 600, "shadow_ninja"), (1700, 650, "ice_mage"), (1900, 600, "oni"),
            (2100, 550, "shadow_ninja"), (2300, 600, "fire_mage"), (2500, 650, "ice_mage"),
            (2700, 600, "shadow_ninja"), (2900, 550, "oni"), (3100, 600, "fire_mage"),
            (3300, 650, "shadow_ninja"), (3500, 600, "ice_mage"), (3700, 550, "oni"),
            (3900, 600, "dragon")
        ]
        for x, y, e_type in enemy_positions:
            self.enemies.append(Enemy(x, y, e_type, random.randint(1, 8)))
            
    def draw(self, camera_x, camera_y):
        for platform in self.platforms:
            platform.draw(camera_x, camera_y)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.message_color = YELLOW
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, ninja):
        # Верхняя панель
        pygame.draw.rect(screen, (30, 30, 50), (0, 0, WIDTH, 80))
        
        level_text = big_font.render(f"Уровень {ninja.level}", True, GOLD)
        screen.blit(level_text, (20, 10))
        gold_text = big_font.render(f"💰 {ninja.gold}", True, YELLOW)
        screen.blit(gold_text, (WIDTH - 150, 10))
        kills_text = font.render(f"💀 Убито: {ninja.kills}", True, RED)
        screen.blit(kills_text, (WIDTH - 150, 45))
        
        weapon_text = small_font.render(f"⚔️ {ninja.weapon['name']} Lv.{ninja.weapon['level']}", True, SILVER)
        screen.blit(weapon_text, (20, 45))
        armor_text = small_font.render(f"🛡️ {ninja.armor['name']} Lv.{ninja.armor['level']}", True, GRAY)
        screen.blit(armor_text, (20, 65))
        
        # Нижняя панель скиллов
        skill_y = HEIGHT - 100
        pygame.draw.rect(screen, (30, 30, 50), (0, skill_y, WIDTH, 100))
        
        skills = [
            ("1", "Огненный шар", "fireball"), ("2", "Лед. стрела", "ice_arrow"),
            ("3", "Ветр. клинок", "wind_slash"), ("4", "Исцеление", "healing"),
            ("5", "Телепорт", "teleport"), ("Q", "Зелье HP", "health_potion"),
            ("W", "Зелье MP", "mana_potion"), ("E", "Зелье силы", "power_potion"),
            ("R", "Зелье скор.", "speed_potion"), ("T", "Зелье защиты", "defense_potion"),
            ("U", "Улучшить", "upgrade"), ("K", "Навыки", "skills"),
        ]
        
        for i, (key, name, skill_id) in enumerate(skills):
            x = 20 + i * 105
            color = WHITE
            
            # Определяем цвет кнопки
            if skill_id in ninja.skills:
                skill = ninja.skills[skill_id]
                if ninja.mana >= skill["cost"] and skill["current_cooldown"] <= 0:
                    color = GREEN
                elif skill["current_cooldown"] > 0:
                    color = RED
                else:
                    color = GRAY
            
            key_text = small_font.render(key, True, YELLOW)
            screen.blit(key_text, (x + 12, skill_y + 10))
            name_text = small_font.render(name[:8], True, color)
            screen.blit(name_text, (x + 5, skill_y + 35))
            
            if skill_id in ninja.skills:
                cost = ninja.skills[skill_id]["cost"]
                cd = ninja.skills[skill_id]["current_cooldown"]
                if cd > 0:
                    cost_text = small_font.render(f"CD:{cd}", True, ORANGE)
                else:
                    cost_text = small_font.render(f"MP:{cost}", True, CYAN)
                screen.blit(cost_text, (x + 8, skill_y + 55))
            elif "potion" in skill_id:
                count = ninja.inventory.get(skill_id, 0)
                count_text = small_font.render(f"x{count}", True, WHITE)
                screen.blit(count_text, (x + 12, skill_y + 55))
                
        # Сообщения
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 130))
            self.message_timer -= 1

# === ОСНОВНАЯ ИГРА ===
class Game:
    def __init__(self):
        self.ninja = Ninja(200, 600)
        self.world = World()
        self.ui = UI()
        self.camera_x = 0
        self.running = True
        self.game_over = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN and not self.game_over:
                if event.key == pygame.K_SPACE:
                    self.ninja.jump()
                    
                # Скиллы (цифры 1-5)
                elif event.key == pygame.K_1:
                    self.use_skill("fireball")
                elif event.key == pygame.K_2:
                    self.use_skill("ice_arrow")
                elif event.key == pygame.K_3:
                    self.use_skill("wind_slash")
                elif event.key == pygame.K_4:
                    self.use_skill("healing")
                elif event.key == pygame.K_5:
                    self.use_skill("teleport")
                    
                # Зелья (буквы Q-T)
                elif event.key == pygame.K_q:
                    self.use_potion("health_potion")
                elif event.key == pygame.K_w:
                    self.use_potion("mana_potion")
                elif event.key == pygame.K_e:
                    self.use_potion("power_potion")
                elif event.key == pygame.K_r:
                    self.use_potion("speed_potion")
                elif event.key == pygame.K_t:
                    self.use_potion("defense_potion")
                    
                # Улучшения
                elif event.key == pygame.K_u:
                    if self.ninja.upgrade_weapon():
                        self.ui.show_message("Оружие улучшено!", GOLD)
                    elif self.ninja.upgrade_armor():
                        self.ui.show_message("Броня улучшена!", GOLD)
                    else:
                        self.ui.show_message("Недостаточно золота!", RED)
                        
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
                    
            # Атака мышью
            if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                if event.button == 1:  # Левая кнопка
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    world_x = mouse_x + self.camera_x
                    world_y = mouse_y
                    
                    for enemy in self.world.enemies[:]:
                        if abs(world_x - enemy.x) < 50 and abs(world_y - enemy.y) < 50:
                            damage = self.ninja.attack(enemy)
                            if damage > 0 and enemy.health <= 0:
                                self.ninja.add_exp(enemy.exp)
                                self.ninja.gold += enemy.gold
                                self.ninja.kills += 1
                                self.world.enemies.remove(enemy)
                                self.ui.show_message(f"+{enemy.exp} XP, +{enemy.gold}💰", GOLD)
                            break
                            
    def use_skill(self, skill_name):
        if not self.game_over:
            result, effect_type = self.ninja.use_skill(skill_name, self.world.enemies)
            if effect_type == "no_mana":
                self.ui.show_message("Недостаточно маны!", RED)
            elif effect_type == "cooldown":
                self.ui.show_message("Перезарядка!", ORANGE)
            elif effect_type == "no_target":
                self.ui.show_message("Нет целей!", GRAY)
            elif effect_type == "fireball":
                self.ui.show_message(f"Огненный шар! Урон: {result}", ORANGE)
                self.check_enemy_deaths()
            elif effect_type == "ice":
                self.ui.show_message(f"Ледяная стрела! Урон: {result}", CYAN)
                self.check_enemy_deaths()
            elif effect_type == "wind":
                self.ui.show_message(f"Ветряной клинок! Урон: {result}", LIGHT_GREEN)
                self.check_enemy_deaths()
            elif effect_type == "heal":
                self.ui.show_message(f"Исцеление! +{result} HP", GREEN)
            elif effect_type == "teleport":
                self.ui.show_message("Телепортация!", PURPLE)
                
    def use_potion(self, potion_type):
        if not self.game_over:
            result = self.ninja.use_potion(potion_type)
            if result == "health":
                self.ui.show_message("+60 HP!", GREEN)
            elif result == "mana":
                self.ui.show_message("+60 MP!", BLUE)
            elif result == "power":
                self.ui.show_message("Сила x2 на 5 сек!", RED)
            elif result == "speed":
                self.ui.show_message("Скорость +3 на 5 сек!", CYAN)
            elif result == "defense":
                self.ui.show_message("Защита +15 на 5 сек!", GOLD)
            else:
                self.ui.show_message("Нет зелий!", RED)
                
    def check_enemy_deaths(self):
        for enemy in self.world.enemies[:]:
            if enemy.health <= 0:
                self.ninja.add_exp(enemy.exp)
                self.ninja.gold += enemy.gold
                self.ninja.kills += 1
                self.world.enemies.remove(enemy)
                
    def update(self):
        if self.game_over:
            return
            
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        self.ninja.move(dx)
        
        self.ninja.update(self.world.platforms)
        
        for enemy in self.world.enemies:
            enemy.update(self.ninja, self.world.platforms)
            
        self.camera_x = self.ninja.x - WIDTH // 2
        self.camera_x = max(0, min(self.camera_x, 4000 - WIDTH))
        
        if self.ninja.health <= 0:
            self.game_over = True
            
    def draw(self):
        screen.fill(SKY_BLUE)
        pygame.draw.rect(screen, DARK_GREEN, (0, 750 - self.camera_x * 0, WIDTH, 50))
        
        self.world.draw(self.camera_x, 0)
        
        for enemy in self.world.enemies:
            enemy.draw(self.camera_x, 0)
            
        self.ninja.draw(self.camera_x, 0)
        self.ui.draw(self.ninja)
        
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = huge_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 80))
            
            stats = [
                f"Уровень: {self.ninja.level}",
                f"Убито врагов: {self.ninja.kills}",
                f"Золото: {self.ninja.gold}",
            ]
            for i, text in enumerate(stats):
                t = big_font.render(text, True, WHITE)
                screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 + i * 40))
                
            restart_text = font.render("R - Рестарт | ESC - Выход", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 140))
            
    def run(self):
        while self.running:
            self.handle_events()
            
            if self.game_over:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_r]:
                    self.__init__()
                    continue
                elif keys[pygame.K_ESCAPE]:
                    break
            else:
                self.update()
                
            self.draw()
            pygame.display.flip()
            clock.tick(FPS)
            
        pygame.quit()

def main():
    """Точка входа для лаунчера"""
    game = Game()
    game.run()

if __name__ == "__main__":
    main()