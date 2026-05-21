import pygame
import random
import sys
import math
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
FOV = 90
HALF_WIDTH = WIDTH // 2
HALF_HEIGHT = HEIGHT // 2

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
DARK_GREEN = (0, 100, 0)
BLUE = (50, 100, 255)
DARK_BLUE = (0, 0, 100)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
DARK_RED = (150, 0, 0)
GOLD = (255, 215, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ТЁМНЫЙ ЛЕС - Игра от первого лица")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ОРУЖИЕ ===
class Weapon:
    def __init__(self, name, damage, fire_rate, ammo, color, icon):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate
        self.max_ammo = ammo
        self.ammo = ammo
        self.color = color
        self.icon = icon
        self.cooldown = 0
        self.reload_time = 0
        
    def shoot(self):
        if self.ammo > 0 and self.cooldown <= 0 and self.reload_time <= 0:
            self.ammo -= 1
            self.cooldown = self.fire_rate
            return self.damage
        return 0
        
    def reload(self):
        if self.ammo < self.max_ammo and self.reload_time <= 0:
            self.reload_time = 60
            return True
        return False
        
    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.reload_time > 0:
            self.reload_time -= 1
            if self.reload_time == 0:
                self.ammo = self.max_ammo

# === ВРАГ ===
class Enemy:
    def __init__(self, x, z, enemy_type="zombie"):
        self.x = x
        self.z = z
        self.type = enemy_type
        self.health = 50
        self.max_health = 50
        self.speed = 1.5
        self.size = 30
        self.damage = 10
        self.color = DARK_GREEN
        
        if enemy_type == "zombie":
            self.health = 50
            self.speed = 1.5
            self.color = DARK_GREEN
            self.reward = 25
        elif enemy_type == "skeleton":
            self.health = 40
            self.speed = 2
            self.color = GRAY
            self.reward = 20
        elif enemy_type == "wolf":
            self.health = 35
            self.speed = 2.5
            self.color = BROWN
            self.reward = 30
        elif enemy_type == "boss":
            self.health = 200
            self.speed = 1
            self.color = DARK_RED
            self.reward = 200
            self.size = 50
            
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
        
    def draw(self, screen, angle_to_player, distance):
        if distance < 0.1:
            return
            
        # Размер врага зависит от расстояния
        scale = min(1.0, 500 / distance) / 2
        size = int(self.size * scale)
        
        if size < 5:
            return
            
        # Позиция на экране
        screen_x = HALF_WIDTH + math.tan(math.radians(angle_to_player)) * 200
        screen_y = HALF_HEIGHT - size // 2
        
        if 0 < screen_x < WIDTH:
            # Тело врага
            pygame.draw.rect(screen, self.color, (screen_x - size//2, screen_y - size//2, size, size))
            
            # Глаза
            eye_size = size // 5
            pygame.draw.circle(screen, RED, (screen_x - size//4, screen_y - size//6), eye_size)
            pygame.draw.circle(screen, RED, (screen_x + size//4, screen_y - size//6), eye_size)
            
            # Полоска здоровья
            bar_width = size
            bar_height = 5
            hp_ratio = self.health / self.max_health
            pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - size//2 - 10, bar_width, bar_height))
            pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - size//2 - 10, bar_width * hp_ratio, bar_height))

# === ДЕРЕВО ===
class Tree:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.size = 40
        
    def draw(self, screen, angle_to_player, distance):
        if distance < 0.1:
            return
            
        scale = min(1.0, 400 / distance) / 1.5
        size = int(self.size * scale)
        
        if size < 5:
            return
            
        screen_x = HALF_WIDTH + math.tan(math.radians(angle_to_player)) * 200
        
        if 0 < screen_x < WIDTH:
            # Ствол
            pygame.draw.rect(screen, BROWN, (screen_x - size//4, HALF_HEIGHT - size, size//2, size))
            # Крона
            pygame.draw.circle(screen, DARK_GREEN, (screen_x, HALF_HEIGHT - size - size//4), size//2)
            pygame.draw.circle(screen, GREEN, (screen_x - size//6, HALF_HEIGHT - size - size//3), size//3)
            pygame.draw.circle(screen, GREEN, (screen_x + size//6, HALF_HEIGHT - size - size//3), size//3)

# === ПРЕДМЕТ ===
class Item:
    def __init__(self, x, z, item_type):
        self.x = x
        self.z = z
        self.type = item_type
        self.size = 15
        
        if item_type == "health":
            self.color = RED
            self.value = 20
            self.icon = "❤️"
        elif item_type == "ammo":
            self.color = YELLOW
            self.value = 30
            self.icon = "🔫"
        elif item_type == "soul":
            self.color = PURPLE
            self.value = 10
            self.icon = "💀"
            
    def draw(self, screen, angle_to_player, distance):
        if distance < 0.1:
            return
            
        scale = min(1.0, 400 / distance) / 2
        size = int(self.size * scale)
        
        if size < 5:
            return
            
        screen_x = HALF_WIDTH + math.tan(math.radians(angle_to_player)) * 200
        screen_y = HALF_HEIGHT - size//2
        
        if 0 < screen_x < WIDTH:
            pygame.draw.rect(screen, self.color, (screen_x - size//2, screen_y - size//2, size, size))
            if small_font:
                icon_text = small_font.render(self.icon, True, WHITE)
                screen.blit(icon_text, (screen_x - size//3, screen_y - size//3))

# === ИГРОК ===
class Player:
    def __init__(self):
        self.x = 0
        self.z = 0
        self.angle = 0
        self.health = 100
        self.max_health = 100
        self.mana = 100
        self.max_mana = 100
        self.score = 0
        self.kills = 0
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        
        # Оружие
        self.weapons = [
            Weapon("Пистолет", 25, 20, 12, GRAY, "🔫"),
            Weapon("Дробовик", 50, 40, 6, RED, "🔫🔫"),
            Weapon("Винтовка", 35, 15, 30, BLUE, "🎯"),
            Weapon("Магический посох", 45, 25, 20, PURPLE, "🔮"),
        ]
        self.current_weapon = 0
        self.weapon = self.weapons[self.current_weapon]
        
        self.invincible_timer = 0
        self.move_speed = 5
        
    def move_forward(self):
        self.x += math.cos(math.radians(self.angle)) * self.move_speed
        self.z += math.sin(math.radians(self.angle)) * self.move_speed
        
    def move_backward(self):
        self.x -= math.cos(math.radians(self.angle)) * self.move_speed
        self.z -= math.sin(math.radians(self.angle)) * self.move_speed
        
    def strafe_left(self):
        self.x += math.cos(math.radians(self.angle + 90)) * self.move_speed
        self.z += math.sin(math.radians(self.angle + 90)) * self.move_speed
        
    def strafe_right(self):
        self.x += math.cos(math.radians(self.angle - 90)) * self.move_speed
        self.z += math.sin(math.radians(self.angle - 90)) * self.move_speed
        
    def rotate(self, delta):
        self.angle += delta
        
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            self.health -= damage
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
        self.exp_to_next = int(self.exp_to_next * 1.2)
        self.max_health += 20
        self.health = self.max_health
        self.max_mana += 10
        self.mana = self.max_mana
        
    def update(self):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        self.weapon.update()
        if self.mana < self.max_mana:
            self.mana += 0.2
            
    def shoot(self):
        damage = self.weapon.shoot()
        if damage > 0:
            return damage
        return 0
        
    def reload(self):
        self.weapon.reload()
        
    def switch_weapon(self, index):
        if 0 <= index < len(self.weapons):
            self.current_weapon = index
            self.weapon = self.weapons[self.current_weapon]

# === КАРТА ===
class Map:
    def __init__(self, size=100):
        self.size = size
        self.trees = []
        self.enemies = []
        self.items = []
        self.wave = 1
        self.wave_in_progress = False
        self.enemies_to_spawn = 5
        self.enemies_spawned = 0
        self.spawn_timer = 0
        
        # Генерация деревьев
        for _ in range(50):
            x = random.randint(-size, size)
            z = random.randint(-size, size)
            if abs(x) > 20 or abs(z) > 20:  # Не рядом с игроком
                self.trees.append(Tree(x, z))
                
    def spawn_wave(self, wave):
        self.enemies_to_spawn = 3 + wave // 2
        self.enemies_spawned = 0
        self.wave_in_progress = True
        
    def update(self, player):
        if self.wave_in_progress:
            if self.spawn_timer <= 0 and self.enemies_spawned < self.enemies_to_spawn:
                # Спавн врагов на расстоянии
                angle = random.uniform(0, 360)
                distance = random.uniform(40, 60)
                x = player.x + math.cos(math.radians(angle)) * distance
                z = player.z + math.sin(math.radians(angle)) * distance
                
                # Выбор типа врага
                if self.wave >= 10 and random.random() < 0.15:
                    enemy_type = "boss"
                elif self.wave >= 5 and random.random() < 0.3:
                    enemy_type = "wolf"
                elif self.wave >= 3 and random.random() < 0.4:
                    enemy_type = "skeleton"
                else:
                    enemy_type = "zombie"
                    
                self.enemies.append(Enemy(x, z, enemy_type))
                self.enemies_spawned += 1
                self.spawn_timer = 60
            elif self.spawn_timer > 0:
                self.spawn_timer -= 1
                
        # Обновление врагов
        for enemy in self.enemies[:]:
            # Движение к игроку
            dx = player.x - enemy.x
            dz = player.z - enemy.z
            dist = math.hypot(dx, dz)
            if dist > 0.1:
                enemy.x += dx / dist * enemy.speed
                enemy.z += dz / dist * enemy.speed
                
            # Атака
            if dist < 2:
                player.take_damage(enemy.damage)
                
        # Проверка окончания волны
        if self.wave_in_progress and len(self.enemies) == 0 and self.enemies_spawned >= self.enemies_to_spawn:
            self.wave_in_progress = False
            self.wave += 1
            return True
        return False

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self, player):
        self.player = player
        self.message = ""
        self.message_timer = 0
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, screen, map_obj):
        # Крест прицела
        pygame.draw.line(screen, WHITE, (HALF_WIDTH - 15, HALF_HEIGHT), (HALF_WIDTH + 15, HALF_HEIGHT), 2)
        pygame.draw.line(screen, WHITE, (HALF_WIDTH, HALF_HEIGHT - 15), (HALF_WIDTH, HALF_HEIGHT + 15), 2)
        pygame.draw.circle(screen, RED, (HALF_WIDTH, HALF_HEIGHT), 5, 1)
        
        # Здоровье
        bar_width = 300
        bar_height = 25
        hp_ratio = self.player.health / self.player.max_health
        pygame.draw.rect(screen, DARK_RED, (20, 20, bar_width, bar_height))
        pygame.draw.rect(screen, RED, (20, 20, bar_width * hp_ratio, bar_height))
        health_text = font.render(f"❤️ {int(self.player.health)}/{int(self.player.max_health)}", True, WHITE)
        screen.blit(health_text, (25, 22))
        
        # Мана
        mp_ratio = self.player.mana / self.player.max_mana
        pygame.draw.rect(screen, DARK_BLUE, (20, 55, bar_width, bar_height))
        pygame.draw.rect(screen, BLUE, (20, 55, bar_width * mp_ratio, bar_height))
        mana_text = font.render(f"💙 {int(self.player.mana)}/{int(self.player.max_mana)}", True, WHITE)
        screen.blit(mana_text, (25, 57))
        
        # Оружие и боеприпасы
        weapon_text = font.render(f"{self.player.weapon.icon} {self.player.weapon.name}: {self.player.weapon.ammo}/{self.player.weapon.max_ammo}", True, WHITE)
        screen.blit(weapon_text, (20, 95))
        
        # Счёт и уровень
        score_text = font.render(f"🏆 Счёт: {self.player.score}", True, GOLD)
        screen.blit(score_text, (WIDTH - 200, 20))
        
        level_text = font.render(f"⭐ Уровень: {self.player.level}", True, CYAN)
        screen.blit(level_text, (WIDTH - 200, 55))
        
        kills_text = font.render(f"💀 Убито: {self.player.kills}", True, RED)
        screen.blit(kills_text, (WIDTH - 200, 90))
        
        # Полоса опыта
        exp_ratio = self.player.exp / self.player.exp_to_next
        pygame.draw.rect(screen, DARK_GRAY, (20, HEIGHT - 30, bar_width, 15))
        pygame.draw.rect(screen, GOLD, (20, HEIGHT - 30, bar_width * exp_ratio, 15))
        exp_text = small_font.render(f"EXP: {self.player.exp}/{self.player.exp_to_next}", True, WHITE)
        screen.blit(exp_text, (25, HEIGHT - 28))
        
        # Волна
        wave_text = big_font.render(f"ВОЛНА {map_obj.wave}", True, YELLOW)
        screen.blit(wave_text, (WIDTH//2 - wave_text.get_width()//2, 20))
        
        # Враги в волне
        if map_obj.wave_in_progress:
            enemies_left = len(map_obj.enemies)
            enemies_text = small_font.render(f"Врагов осталось: {enemies_left}", True, RED)
            screen.blit(enemies_text, (WIDTH//2 - enemies_text.get_width()//2, 70))
        
        # Мини-карта
        minimap_size = 150
        minimap_x = WIDTH - minimap_size - 20
        minimap_y = HEIGHT - minimap_size - 20
        pygame.draw.rect(screen, BLACK, (minimap_x, minimap_y, minimap_size, minimap_size))
        pygame.draw.rect(screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
        
        # Деревья на мини-карте
        scale = minimap_size / (map_obj.size * 2)
        for tree in map_obj.trees:
            map_x = minimap_x + (tree.x + map_obj.size) * scale
            map_y = minimap_y + (tree.z + map_obj.size) * scale
            pygame.draw.circle(screen, GREEN, (int(map_x), int(map_y)), 2)
            
        # Враги на мини-карте
        for enemy in map_obj.enemies:
            map_x = minimap_x + (enemy.x + map_obj.size) * scale
            map_y = minimap_y + (enemy.z + map_obj.size) * scale
            pygame.draw.circle(screen, RED, (int(map_x), int(map_y)), 3)
            
        # Игрок на мини-карте
        map_x = minimap_x + (self.player.x + map_obj.size) * scale
        map_y = minimap_y + (self.player.z + map_obj.size) * scale
        pygame.draw.circle(screen, BLUE, (int(map_x), int(map_y)), 4)
        pygame.draw.line(screen, BLUE, (int(map_x), int(map_y)), 
                        (int(map_x + math.cos(math.radians(self.player.angle)) * 8),
                         int(map_y + math.sin(math.radians(self.player.angle)) * 8)), 2)
        
        # Сообщение
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 80))
            self.message_timer -= 1
            
        # Управление
        controls = small_font.render("WASD - движение | МЫШЬ - поворот | ЛКМ - стрельба | R - перезарядка | 1-4 - смена оружия | ESC - выход", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 40))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    
    player = Player()
    game_map = Map()
    ui = UI(player)
    
    # Центрируем мышь
    pygame.mouse.set_pos(WIDTH//2, HEIGHT//2)
    
    running = True
    game_over = False
    
    # Начало первой волны
    game_map.spawn_wave(1)
    ui.show_message("ВОЛНА 1 НАЧАЛАСЬ! УНИЧТОЖЬТЕ ВСЕХ ВРАГОВ!", RED)
    
    while running:
        dt = clock_tick.tick(FPS)
        
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    player.reload()
                    ui.show_message("Перезарядка...", CYAN)
                elif event.key == pygame.K_1:
                    player.switch_weapon(0)
                    ui.show_message(f"Выбрано: {player.weapon.name}", GREEN)
                elif event.key == pygame.K_2:
                    player.switch_weapon(1)
                    ui.show_message(f"Выбрано: {player.weapon.name}", GREEN)
                elif event.key == pygame.K_3:
                    player.switch_weapon(2)
                    ui.show_message(f"Выбрано: {player.weapon.name}", GREEN)
                elif event.key == pygame.K_4:
                    player.switch_weapon(3)
                    ui.show_message(f"Выбрано: {player.weapon.name}", GREEN)
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    damage = player.shoot()
                    if damage > 0:
                        # Проверка попадания во врагов
                        for enemy in game_map.enemies:
                            dx = enemy.x - player.x
                            dz = enemy.z - player.z
                            dist = math.hypot(dx, dz)
                            angle_to_enemy = math.degrees(math.atan2(dz, dx)) - player.angle
                            
                            # Нормализация угла
                            while angle_to_enemy > 180:
                                angle_to_enemy -= 360
                            while angle_to_enemy < -180:
                                angle_to_enemy += 360
                                
                            if abs(angle_to_enemy) < 30 and dist < 30:
                                if enemy.take_damage(damage):
                                    player.score += enemy.reward
                                    player.kills += 1
                                    player.add_exp(enemy.reward)
                                    game_map.enemies.remove(enemy)
                                    ui.show_message(f"+{enemy.reward} XP! +{enemy.reward} очков", GOLD)
                                break
                        ui.show_message(f"Выстрел! Урон {damage}", WHITE)
                        
        # Управление мышью
        mouse_x, mouse_y = pygame.mouse.get_pos()
        pygame.mouse.set_pos(WIDTH//2, HEIGHT//2)
        mouse_delta = mouse_x - WIDTH//2
        player.rotate(mouse_delta * 0.3)
        
        # Управление клавишами
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            player.move_forward()
        if keys[pygame.K_s]:
            player.move_backward()
        if keys[pygame.K_a]:
            player.strafe_left()
        if keys[pygame.K_d]:
            player.strafe_right()
            
        # Обновление
        player.update()
        
        # Проверка окончания волны
        if game_map.update(player):
            game_map.spawn_wave(game_map.wave)
            bonus = 100 + game_map.wave * 20
            player.score += bonus
            ui.show_message(f"ВОЛНА {game_map.wave} ПРОЙДЕНА! +{bonus} ОЧКОВ!", GOLD)
            
        # Проверка смерти
        if player.health <= 0:
            game_over = True
            
        # Отрисовка 3D мира
        screen.fill(BLACK)
        
        # Небо и земля
        pygame.draw.rect(screen, DARK_BLUE, (0, 0, WIDTH, HALF_HEIGHT))
        pygame.draw.rect(screen, DARK_GREEN, (0, HALF_HEIGHT, WIDTH, HALF_HEIGHT))
        
        # Сортировка объектов по расстоянию
        all_objects = game_map.trees + game_map.enemies + game_map.items
        objects_with_distance = []
        
        for obj in all_objects:
            dx = obj.x - player.x
            dz = obj.z - player.z
            dist = math.hypot(dx, dz)
            angle_to_object = math.degrees(math.atan2(dz, dx)) - player.angle
            
            while angle_to_object > 180:
                angle_to_object -= 360
            while angle_to_object < -180:
                angle_to_object += 360
                
            if abs(angle_to_object) < FOV / 2 and dist < 100:
                objects_with_distance.append((obj, dist, angle_to_object))
                
        # Сортировка по расстоянию (дальние рисуем первыми)
        objects_with_distance.sort(key=lambda x: x[1], reverse=True)
        
        for obj, dist, angle in objects_with_distance:
            obj.draw(screen, angle, dist)
            
        # Интерфейс
        ui.draw(screen, game_map)
        
        # Экран Game Over
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = title_font.render("GAME OVER!", True, RED)
            score_text = big_font.render(f"Счёт: {player.score} | Уровень: {player.level} | Убито: {player.kills}", True, WHITE)
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 20))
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