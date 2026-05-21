# games/stick_war_legacy.py - УПРОЩЁННАЯ ВЕРСИЯ БЕЗ ОШИБОК
import pygame
import random
import sys
import math

pygame.init()

WIDTH, HEIGHT = 1400, 800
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
DARK_GRAY = (64, 64, 64)  # <--- ДОБАВЛЕНО

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("STICK WAR LEGACY")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ЮНИТЫ ===
class Stickman:
    def __init__(self, x, y, team, unit_type="swordsman"):
        self.x = x
        self.y = y
        self.team = team
        self.type = unit_type
        self.width = 20
        self.height = 40
        self.target = None
        self.attack_cooldown = 0
        self.kills = 0
        
        if unit_type == "swordsman":
            self.health = 100
            self.max_health = 100
            self.damage = 20
            self.speed = 2
            self.range = 30
            self.cooldown = 30
            self.price = 50
            self.color = BLUE if team == "player" else RED
        elif unit_type == "archer":
            self.health = 70
            self.max_health = 70
            self.damage = 15
            self.speed = 2.5
            self.range = 150
            self.cooldown = 40
            self.price = 70
            self.color = GREEN if team == "player" else ORANGE
        elif unit_type == "mage":
            self.health = 60
            self.max_health = 60
            self.damage = 30
            self.speed = 2
            self.range = 180
            self.cooldown = 50
            self.price = 100
            self.color = PURPLE if team == "player" else DARK_RED
        elif unit_type == "giant":
            self.health = 300
            self.max_health = 300
            self.damage = 40
            self.speed = 1.2
            self.range = 40
            self.cooldown = 60
            self.price = 200
            self.color = SILVER if team == "player" else DARK_RED
            
    def update(self, enemies):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
        if not self.target or self.target.health <= 0:
            self.find_target(enemies)
            
        if self.target:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            
            if dist > self.range:
                if dist > 0:
                    self.x += self.speed * dx / dist
                    self.y += self.speed * dy / dist
            elif self.attack_cooldown == 0:
                self.target.health -= self.damage
                self.attack_cooldown = self.cooldown
                if self.target.health <= 0:
                    self.kills += 1
                return True
        return False
        
    def find_target(self, enemies):
        nearest = None
        min_dist = self.range + 200
        for enemy in enemies:
            dist = math.hypot(self.x - enemy.x, self.y - enemy.y)
            if dist < min_dist:
                min_dist = dist
                nearest = enemy
        self.target = nearest
        
    def draw(self):
        screen_x = self.x
        screen_y = self.y
        
        pygame.draw.line(screen, self.color, (screen_x, screen_y - self.height), (screen_x, screen_y), 4)
        pygame.draw.line(screen, self.color, (screen_x, screen_y - self.height + 10), (screen_x + 10, screen_y - self.height + 20), 3)
        pygame.draw.line(screen, self.color, (screen_x, screen_y - self.height + 10), (screen_x - 10, screen_y - self.height + 20), 3)
        pygame.draw.line(screen, self.color, (screen_x, screen_y), (screen_x + 10, screen_y + 15), 3)
        pygame.draw.line(screen, self.color, (screen_x, screen_y), (screen_x - 10, screen_y + 15), 3)
        pygame.draw.circle(screen, self.color, (screen_x, screen_y - self.height - 5), 8)
        pygame.draw.circle(screen, WHITE, (screen_x - 3, screen_y - self.height - 7), 2)
        pygame.draw.circle(screen, WHITE, (screen_x + 3, screen_y - self.height - 7), 2)
        pygame.draw.circle(screen, BLACK, (screen_x - 3, screen_y - self.height - 7), 1)
        pygame.draw.circle(screen, BLACK, (screen_x + 3, screen_y - self.height - 7), 1)
        
        bar_width = 30
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width, 5))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - self.height - 15, bar_width * hp_ratio, 5))

# === ЗДАНИЯ ===
class Building:
    def __init__(self, x, y, building_type, team):
        self.x = x
        self.y = y
        self.type = building_type
        self.team = team
        self.width = 60
        self.height = 80
        self.health = 500
        self.max_health = 500
        self.production_timer = 0
        
        if building_type == "statue":
            self.color = GOLD if team == "player" else DARK_RED
            self.name = "Статуя"
        elif building_type == "barracks":
            self.color = BROWN if team == "player" else DARK_RED
            self.name = "Казарма"
        elif building_type == "mine":
            self.color = GRAY if team == "player" else GRAY  # <--- ИСПРАВЛЕНО
            self.name = "Шахта"
            
    def update(self):
        if self.production_timer > 0:
            self.production_timer -= 1
            
    def produce_unit(self, unit_type):
        if self.production_timer == 0:
            self.production_timer = 60
            return Stickman(self.x, self.y - 50, self.team, unit_type)
        return None
        
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x - self.width//2, self.y - self.height, self.width, self.height))
        pygame.draw.rect(screen, WHITE, (self.x - self.width//2, self.y - self.height, self.width, self.height), 2)
        
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (self.x - name_text.get_width()//2, self.y - self.height - 20))
        
        bar_width = self.width
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (self.x - bar_width//2, self.y - self.height - 10, bar_width, 5))
        pygame.draw.rect(screen, GREEN, (self.x - bar_width//2, self.y - self.height - 10, bar_width * hp_ratio, 5))

# === ИГРОК ===
class Player:
    def __init__(self):
        self.gold = 500
        self.income = 50
        self.income_timer = 0
        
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
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, player_units, enemy_units, player_statue, enemy_statue):
        pygame.draw.rect(screen, (30, 30, 30), (0, 0, WIDTH, 80))
        
        gold_text = big_font.render(f"💰 {player.gold}", True, GOLD)
        screen.blit(gold_text, (20, 20))
        
        units_text = font.render(f"⚔️ Юнитов: {len(player_units)}", True, WHITE)
        screen.blit(units_text, (WIDTH - 200, 20))
        
        if player_statue:
            hp_ratio = player_statue.health / player_statue.max_health
            pygame.draw.rect(screen, DARK_RED, (WIDTH//2 - 150, 10, 300, 20))
            pygame.draw.rect(screen, GREEN, (WIDTH//2 - 150, 10, 300 * hp_ratio, 20))
            
        if enemy_statue:
            hp_ratio = enemy_statue.health / enemy_statue.max_health
            pygame.draw.rect(screen, DARK_RED, (WIDTH//2 - 150, 60, 300, 20))
            pygame.draw.rect(screen, RED, (WIDTH//2 - 150, 60, 300 * hp_ratio, 20))
            
        y_offset = HEIGHT - 100
        pygame.draw.rect(screen, (30, 30, 30), (0, y_offset, WIDTH, 100))
        
        units = [
            ("1", "Мечник", 50, player.gold >= 50),
            ("2", "Лучник", 70, player.gold >= 70),
            ("3", "Маг", 100, player.gold >= 100),
            ("4", "Гигант", 200, player.gold >= 200),
        ]
        
        for i, (key, name, price, affordable) in enumerate(units):
            x = 100 + i * 200
            color = GREEN if affordable else GRAY
            pygame.draw.rect(screen, (50, 50, 50), (x, y_offset + 10, 150, 40))
            pygame.draw.rect(screen, color, (x, y_offset + 10, 150, 40), 2)
            
            key_text = big_font.render(key, True, YELLOW)
            screen.blit(key_text, (x + 10, y_offset + 18))
            name_text = small_font.render(name, True, WHITE)
            screen.blit(name_text, (x + 40, y_offset + 18))
            price_text = small_font.render(f"{price}💰", True, GOLD)
            screen.blit(price_text, (x + 100, y_offset + 28))
            
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 60))
            self.message_timer -= 1

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player_statue = Building(200, GROUND_Y - 50, "statue", "player")
    player_barracks = Building(350, GROUND_Y - 50, "barracks", "player")
    player_mine = Building(100, GROUND_Y - 50, "mine", "player")
    
    enemy_statue = Building(WIDTH - 200, GROUND_Y - 50, "statue", "enemy")
    enemy_barracks = Building(WIDTH - 350, GROUND_Y - 50, "barracks", "enemy")
    enemy_mine = Building(WIDTH - 100, GROUND_Y - 50, "mine", "enemy")
    
    player_units = []
    enemy_units = []
    
    for i in range(3):
        player_units.append(Stickman(300 + i * 40, GROUND_Y - 50, "player", "swordsman"))
    for i in range(3):
        enemy_units.append(Stickman(WIDTH - 300 + i * 40, GROUND_Y - 50, "enemy", "swordsman"))
    
    player = Player()
    ui = UI()
    selected_unit = "swordsman"
    
    running = True
    game_over = False
    winner = None
    enemy_production_timer = 0
    
    while running:
        clock_tick.tick(FPS)
        screen.fill(SKY_BLUE)
        pygame.draw.rect(screen, DARK_GREEN, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_1:
                    selected_unit = "swordsman"
                elif event.key == pygame.K_2:
                    selected_unit = "archer"
                elif event.key == pygame.K_3:
                    selected_unit = "mage"
                elif event.key == pygame.K_4:
                    selected_unit = "giant"
                    
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                if event.button == 1:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if (abs(mouse_x - player_barracks.x) < player_barracks.width//2 and
                        abs(mouse_y - (player_barracks.y - player_barracks.height//2)) < player_barracks.height//2):
                        prices = {"swordsman": 50, "archer": 70, "mage": 100, "giant": 200}
                        if player.gold >= prices[selected_unit]:
                            player.gold -= prices[selected_unit]
                            new_unit = player_barracks.produce_unit(selected_unit)
                            if new_unit:
                                player_units.append(new_unit)
                                ui.show_message(f"Создан {selected_unit}!", GREEN)
                        else:
                            ui.show_message(f"Недостаточно золота!", RED)
                            
        if player.update_income():
            ui.show_message(f"+{player.income} золота", YELLOW)
            
        enemy_production_timer += 1
        if enemy_production_timer >= 120:
            enemy_production_timer = 0
            if enemy_barracks.health > 0:
                unit_type = random.choice(["swordsman", "archer", "mage"])
                new_unit = enemy_barracks.produce_unit(unit_type)
                if new_unit:
                    enemy_units.append(new_unit)
                    
        for building in [player_statue, player_barracks, player_mine, enemy_statue, enemy_barracks, enemy_mine]:
            building.update()
            
        for unit in player_units[:]:
            unit.update(enemy_units)
            if unit.health <= 0:
                player_units.remove(unit)
                
        for unit in enemy_units[:]:
            unit.update(player_units)
            if unit.health <= 0:
                enemy_units.remove(unit)
                
        for unit in enemy_units:
            for building in [player_statue, player_barracks, player_mine]:
                if (abs(unit.x - building.x) < building.width//2 + 20 and
                    abs(unit.y - (building.y - building.height//2)) < building.height//2 + 20):
                    building.health -= unit.damage
                    break
                    
        for unit in player_units:
            for building in [enemy_statue, enemy_barracks, enemy_mine]:
                if (abs(unit.x - building.x) < building.width//2 + 20 and
                    abs(unit.y - (building.y - building.height//2)) < building.height//2 + 20):
                    building.health -= unit.damage
                    break
                    
        if player_statue.health <= 0:
            game_over = True
            winner = "enemy"
        elif enemy_statue.health <= 0:
            game_over = True
            winner = "player"
            
        for building in [player_statue, player_barracks, player_mine, enemy_statue, enemy_barracks, enemy_mine]:
            building.draw()
            
        for unit in player_units:
            unit.draw()
        for unit in enemy_units:
            unit.draw()
            
        ui.draw(player, player_units, enemy_units, player_statue, enemy_statue)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if winner == "player":
                end_text = title_font.render("ПОБЕДА!", True, GREEN)
            else:
                end_text = title_font.render("ПОРАЖЕНИЕ!", True, RED)
            screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 50))
            
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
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