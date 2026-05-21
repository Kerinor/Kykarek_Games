# games/tanks_2d.py
import pygame
import random
import sys
import math
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
TANK_SIZE = 45
BULLET_SIZE = 6
ENEMY_SIZE = 40
POWERUP_SIZE = 30

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
GOLD = (255, 215, 0)
DARK_GREEN = (0, 100, 0)
DARK_RED = (150, 0, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ТАНКИ 2D — МЕГА БИТВА")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ЗВУКИ ===
try:
    shoot_sound = pygame.mixer.Sound("assets/shoot.wav")
    explosion_sound = pygame.mixer.Sound("assets/explosion.wav")
    powerup_sound = pygame.mixer.Sound("assets/powerup.wav")
except:
    class DummySound:
        def play(self): pass
    shoot_sound = explosion_sound = powerup_sound = DummySound()

# === ТИПЫ УЛУЧШЕНИЙ ===
class PowerUpType(Enum):
    HEALTH = "health"
    DOUBLE_DAMAGE = "double_damage"
    FAST_SHOOT = "fast_shoot"
    SPEED = "speed"
    SHIELD = "shield"
    MULTI_SHOT = "multi_shot"

POWERUPS = {
    PowerUpType.HEALTH: {"name": "Аптечка", "color": GREEN, "icon": "❤️", "duration": 0},
    PowerUpType.DOUBLE_DAMAGE: {"name": "Двойной урон", "color": RED, "icon": "💪", "duration": 600},
    PowerUpType.FAST_SHOOT: {"name": "Быстрая стрельба", "color": CYAN, "icon": "⚡", "duration": 600},
    PowerUpType.SPEED: {"name": "Ускорение", "color": YELLOW, "icon": "🏃", "duration": 600},
    PowerUpType.SHIELD: {"name": "Щит", "color": BLUE, "icon": "🛡️", "duration": 600},
    PowerUpType.MULTI_SHOT: {"name": "Тройной выстрел", "color": PURPLE, "icon": "🔫", "duration": 600},
}

# === ЧАСТИЦЫ ===
class Particle:
    def __init__(self, x, y, color, velocity=None, lifetime=30):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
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
        
    def draw(self):
        alpha = self.lifetime / self.max_lifetime
        size = max(1, int(4 * alpha))
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), size)

# === УЛУЧШЕНИЕ ===
class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type
        self.data = POWERUPS[power_type]
        self.size = POWERUP_SIZE
        self.lifetime = 300
        
    def update(self):
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self):
        pygame.draw.circle(screen, self.data["color"], (int(self.x), int(self.y)), self.size//2)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size//2, 2)
        icon_text = big_font.render(self.data["icon"], True, WHITE)
        screen.blit(icon_text, (self.x - 12, self.y - 15))

# === ТАНК ИГРОКА ===
class Tank:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0
        self.speed = 4
        self.base_speed = 4
        self.bullets = []
        self.health = 100
        self.max_health = 100
        self.score = 0
        self.kills = 0
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        
        # Бонусы
        self.damage_mult = 1
        self.shoot_delay = 20
        self.base_shoot_delay = 20
        self.shoot_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        self.active_powerups = {}
        
        # Визуальные эффекты
        self.invincible_timer = 0
        self.particles = []
        
    def update(self, keys):
        # Движение
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.x += self.speed * math.cos(math.radians(-self.angle))
            self.y += self.speed * math.sin(math.radians(-self.angle))
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.x -= self.speed * math.cos(math.radians(-self.angle))
            self.y -= self.speed * math.sin(math.radians(-self.angle))
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.angle += 5
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.angle -= 5
            
        # Стрельба
        if self.shoot_timer > 0:
            self.shoot_timer -= 1
            
        if (keys[pygame.K_SPACE] or keys[pygame.K_LCTRL]) and self.shoot_timer == 0:
            self.shoot()
            self.shoot_timer = self.shoot_delay
            shoot_sound.play()
            
        # Обновление щита
        if self.shield_timer > 0:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_active = False
                
        # Обновление бонусов
        for power_type in list(self.active_powerups.keys()):
            self.active_powerups[power_type] -= 1
            if self.active_powerups[power_type] <= 0:
                del self.active_powerups[power_type]
                self.remove_powerup(power_type)
                
        # Обновление пуль
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_out():
                self.bullets.remove(bullet)
                
        # Обновление частиц
        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)
                
        # Неуязвимость
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
        # Границы
        self.x = max(TANK_SIZE//2, min(WIDTH - TANK_SIZE//2, self.x))
        self.y = max(TANK_SIZE//2, min(HEIGHT - TANK_SIZE//2, self.y))
        
    def shoot(self):
        bullet_count = 3 if PowerUpType.MULTI_SHOT in self.active_powerups else 1
        angles = [-15, 0, 15] if bullet_count == 3 else [0]
        
        for offset in angles:
            angle = self.angle + offset
            bullet = Bullet(self.x, self.y, angle, self.damage_mult)
            self.bullets.append(bullet)
            
    def add_powerup(self, power_type):
        duration = POWERUPS[power_type]["duration"]
        self.active_powerups[power_type] = duration
        self.apply_powerup(power_type)
        powerup_sound.play()
        
    def apply_powerup(self, power_type):
        if power_type == PowerUpType.SPEED:
            self.speed = self.base_speed + 2
        elif power_type == PowerUpType.DOUBLE_DAMAGE:
            self.damage_mult = 2
        elif power_type == PowerUpType.FAST_SHOOT:
            self.shoot_delay = self.base_shoot_delay // 2
        elif power_type == PowerUpType.SHIELD:
            self.shield_active = True
            self.shield_timer = POWERUPS[power_type]["duration"]
        elif power_type == PowerUpType.HEALTH:
            self.health = min(self.max_health, self.health + 30)
            
    def remove_powerup(self, power_type):
        if power_type == PowerUpType.SPEED:
            self.speed = self.base_speed
        elif power_type == PowerUpType.DOUBLE_DAMAGE:
            self.damage_mult = 1
        elif power_type == PowerUpType.FAST_SHOOT:
            self.shoot_delay = self.base_shoot_delay
            
    def take_damage(self, damage):
        if self.invincible_timer <= 0 and not self.shield_active:
            self.health -= damage
            self.invincible_timer = 60
            for _ in range(10):
                self.particles.append(Particle(self.x, self.y, RED))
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
        self.base_speed += 0.3
        self.speed = self.base_speed
        
    def draw(self):
        screen_x = self.x
        screen_y = self.y
        
        # Щит
        if self.shield_active:
            pygame.draw.circle(screen, BLUE, (int(screen_x), int(screen_y)), TANK_SIZE//2 + 5, 3)
            
        # Эффект неуязвимости
        if self.invincible_timer > 0 and self.invincible_timer % 10 < 5:
            return
            
        # Корпус танка
        points = [
            (screen_x + TANK_SIZE//2 * math.cos(math.radians(-self.angle)),
             screen_y + TANK_SIZE//2 * math.sin(math.radians(-self.angle))),
            (screen_x + TANK_SIZE//2 * math.cos(math.radians(-self.angle + 135)),
             screen_y + TANK_SIZE//2 * math.sin(math.radians(-self.angle + 135))),
            (screen_x + TANK_SIZE//2 * math.cos(math.radians(-self.angle - 135)),
             screen_y + TANK_SIZE//2 * math.sin(math.radians(-self.angle - 135)))
        ]
        pygame.draw.polygon(screen, GREEN, points)
        
        # Башня
        pygame.draw.circle(screen, DARK_GREEN, (int(screen_x), int(screen_y)), TANK_SIZE//3)
        pygame.draw.circle(screen, GREEN, (int(screen_x), int(screen_y)), TANK_SIZE//4)
        
        # Дуло
        barrel_x = screen_x + 20 * math.cos(math.radians(-self.angle))
        barrel_y = screen_y + 20 * math.sin(math.radians(-self.angle))
        pygame.draw.line(screen, DARK_GRAY, (screen_x, screen_y), (barrel_x, barrel_y), 5)
        
        # Звезда (уровень)
        for i in range(min(3, self.level // 5)):
            star_x = screen_x - 15 + i * 10
            star_y = screen_y - 25
            pygame.draw.polygon(screen, GOLD, [
                (star_x, star_y - 5), (star_x + 3, star_y - 2),
                (star_x + 5, star_y), (star_x + 3, star_y + 2),
                (star_x, star_y + 5), (star_x - 3, star_y + 2),
                (star_x - 5, star_y), (star_x - 3, star_y - 2)
            ])
            
        # Полоски
        bar_width = 60
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (screen_x - bar_width//2, screen_y - 35, bar_width, 6))
        pygame.draw.rect(screen, GREEN, (screen_x - bar_width//2, screen_y - 35, bar_width * hp_ratio, 6))
        
        # Полоска опыта
        exp_ratio = self.exp / self.exp_to_next
        pygame.draw.rect(screen, BLUE, (screen_x - bar_width//2, screen_y - 28, bar_width * exp_ratio, 3))
        
        # Частицы
        for p in self.particles:
            p.draw()
            
        for bullet in self.bullets:
            bullet.draw()

# === ПУЛЯ ===
class Bullet:
    def __init__(self, x, y, angle, damage_mult=1):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 12
        self.damage = 20 * damage_mult
        self.radius = BULLET_SIZE
        
    def update(self):
        self.x += self.speed * math.cos(math.radians(-self.angle))
        self.y += self.speed * math.sin(math.radians(-self.angle))
        
    def is_out(self):
        return not (0 <= self.x <= WIDTH and 0 <= self.y <= HEIGHT)
        
    def draw(self):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, ORANGE, (int(self.x), int(self.y)), self.radius - 2)

# === ВРАГ ===
class Enemy:
    def __init__(self, level=1):
        self.x = random.randint(ENEMY_SIZE, WIDTH - ENEMY_SIZE)
        self.y = random.randint(ENEMY_SIZE, HEIGHT - ENEMY_SIZE)
        self.angle = random.randint(0, 360)
        self.level = level
        self.speed = 1.5 + level * 0.2
        self.health = 40 + level * 10
        self.max_health = self.health
        self.damage = 15 + level * 2
        self.shoot_delay = random.randint(40, 80)
        self.shoot_timer = random.randint(0, 40)
        self.type = random.choice(["normal", "fast", "heavy", "sniper"])
        
        if self.type == "fast":
            self.speed *= 1.5
            self.health = int(self.health * 0.7)
            self.color = CYAN
            self.icon = "⚡"
        elif self.type == "heavy":
            self.speed *= 0.6
            self.health = int(self.health * 1.5)
            self.damage *= 1.3
            self.color = DARK_GRAY
            self.icon = "🛡️"
        elif self.type == "sniper":
            self.speed *= 0.8
            self.damage *= 1.5
            self.shoot_delay = int(self.shoot_delay * 1.5)
            self.color = PURPLE
            self.icon = "🎯"
        else:
            self.color = RED
            self.icon = "🔥"
            
    def update(self, player_x, player_y):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = max(1, math.hypot(dx, dy))
        self.angle = math.degrees(math.atan2(dy, dx))
        
        move = min(self.speed, dist - 50)
        if dist > 80:
            self.x += move * dx / dist
            self.y += move * dy / dist
            
        # Стрельба
        self.shoot_timer -= 1
        if self.shoot_timer <= 0:
            self.shoot_timer = self.shoot_delay
            return Bullet(self.x, self.y, self.angle, 1)
        return None
        
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
        
    def draw(self):
        # Эффект мигания при получении урона
        if hasattr(self, 'hit_timer') and self.hit_timer > 0:
            color = WHITE
            self.hit_timer -= 1
        else:
            color = self.color
            
        points = [
            (self.x + ENEMY_SIZE//2 * math.cos(math.radians(-self.angle)),
             self.y + ENEMY_SIZE//2 * math.sin(math.radians(-self.angle))),
            (self.x + ENEMY_SIZE//2 * math.cos(math.radians(-self.angle + 135)),
             self.y + ENEMY_SIZE//2 * math.sin(math.radians(-self.angle + 135))),
            (self.x + ENEMY_SIZE//2 * math.cos(math.radians(-self.angle - 135)),
             self.y + ENEMY_SIZE//2 * math.sin(math.radians(-self.angle - 135)))
        ]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.circle(screen, DARK_RED, (int(self.x), int(self.y)), ENEMY_SIZE//3)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), ENEMY_SIZE//4)
        
        # Иконка типа
        icon_text = font.render(self.icon, True, WHITE)
        screen.blit(icon_text, (self.x - 12, self.y - 25))
        
        # Полоска здоровья
        bar_width = 40
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (self.x - bar_width//2, self.y - 35, bar_width, 4))
        pygame.draw.rect(screen, GREEN, (self.x - bar_width//2, self.y - 35, bar_width * hp_ratio, 4))

# === СТЕНЫ ===
class Wall:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.health = 100
        
    def draw(self):
        pygame.draw.rect(screen, GRAY, self.rect)
        pygame.draw.rect(screen, DARK_GRAY, self.rect, 2)
        
    def collide(self, bullet):
        if self.rect.collidepoint(bullet.x, bullet.y):
            self.health -= bullet.damage
            return self.health <= 0
        return False

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.show_pause = False
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, tank, active_powerups):
        # Информация
        score_text = big_font.render(f"Счёт: {tank.score}", True, WHITE)
        screen.blit(score_text, (20, 20))
        
        kills_text = font.render(f"Убито: {tank.kills}", True, RED)
        screen.blit(kills_text, (20, 60))
        
        level_text = font.render(f"Уровень: {tank.level}", True, GOLD)
        screen.blit(level_text, (20, 90))
        
        # Активные улучшения
        y_offset = 120
        for power_type in active_powerups:
            power_data = POWERUPS[power_type]
            time_left = active_powerups[power_type] // 60
            power_text = small_font.render(f"{power_data['icon']} {power_data['name']}: {time_left}c", True, power_data["color"])
            screen.blit(power_text, (20, y_offset))
            y_offset += 25
            
        # Сообщение
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 100))
            self.message_timer -= 1
            
        # Управление
        controls = small_font.render("WASD/Стрелки - движение | ПРОБЕЛ/CTRL - стрельба | P - пауза | R - рестарт", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 30))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player = Tank(WIDTH//2, HEIGHT//2)
    enemies = [Enemy() for _ in range(4)]
    powerups = []
    walls = []
    particles = []
    ui = UI()
    
    # Создание стен
    for _ in range(15):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(100, HEIGHT - 100)
        walls.append(Wall(x, y, 40, 40))
        
    wave = 1
    wave_timer = 0
    wave_in_progress = True
    
    running = True
    game_over = False
    paused = False
    
    while running:
        dt = clock_tick.tick(FPS)
        
        # Фон
        screen.fill(DARK_GREEN)
        
        # Трава
        for x in range(0, WIDTH, 50):
            for y in range(0, HEIGHT, 50):
                pygame.draw.rect(screen, (0, random.randint(80, 120), 0), (x, y, 50, 50), 1)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    main()
                    return
                    
        if paused:
            pause_text = title_font.render("ПАУЗА", True, WHITE)
            screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2 - 50))
            resume_text = font.render("Нажмите P для продолжения", True, GRAY)
            screen.blit(resume_text, (WIDTH//2 - resume_text.get_width()//2, HEIGHT//2 + 20))
            pygame.display.flip()
            continue
            
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = title_font.render("GAME OVER!", True, RED)
            score_text = big_font.render(f"Счёт: {player.score}", True, WHITE)
            kills_text = font.render(f"Убито: {player.kills} | Волна: {wave}", True, YELLOW)
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, GRAY)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 30))
            screen.blit(kills_text, (WIDTH//2 - kills_text.get_width()//2, HEIGHT//2 + 10))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 70))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_ESCAPE:
                        return
            continue
            
        # Управление
        keys = pygame.key.get_pressed()
        player.update(keys)
        
        # Обновление врагов
        for enemy in enemies[:]:
            bullet = enemy.update(player.x, player.y)
            if bullet:
                player.bullets.append(bullet)
                
            # Столкновение с игроком
            if math.hypot(player.x - enemy.x, player.y - enemy.y) < TANK_SIZE//2 + ENEMY_SIZE//2:
                if player.take_damage(enemy.damage):
                    game_over = True
                    
            # Попадания по врагам
            for bullet in player.bullets[:]:
                if math.hypot(bullet.x - enemy.x, bullet.y - enemy.y) < ENEMY_SIZE//2:
                    if enemy.take_damage(bullet.damage):
                        enemies.remove(enemy)
                        player.kills += 1
                        player.score += 10 * wave
                        player.add_exp(20)
                        explosion_sound.play()
                        for _ in range(20):
                            particles.append(Particle(enemy.x, enemy.y, ORANGE))
                            
                        # Шанс выпадения улучшения
                        if random.random() < 0.2:
                            power_type = random.choice(list(PowerUpType))
                            powerups.append(PowerUp(enemy.x, enemy.y, power_type))
                    else:
                        enemy.hit_timer = 10
                    player.bullets.remove(bullet)
                    break
                    
        # Обновление улучшений
        for powerup in powerups[:]:
            if not powerup.update():
                powerups.remove(powerup)
            elif math.hypot(player.x - powerup.x, player.y - powerup.y) < TANK_SIZE//2 + POWERUP_SIZE//2:
                player.add_powerup(powerup.type)
                powerups.remove(powerup)
                ui.show_message(f"{POWERUPS[powerup.type]['name']} получен!", GREEN)
                
        # Обновление частиц
        for p in particles[:]:
            if not p.update():
                particles.remove(p)
                
        # Волны врагов
        if len(enemies) == 0 and wave_in_progress:
            wave += 1
            wave_timer = 180
            wave_in_progress = False
            ui.show_message(f"ВОЛНА {wave}!", GOLD)
            
        if not wave_in_progress:
            wave_timer -= 1
            if wave_timer <= 0:
                wave_in_progress = True
                enemy_count = min(8, 3 + wave // 2)
                for _ in range(enemy_count):
                    enemies.append(Enemy(wave))
                    
        # Отрисовка стен
        for wall in walls[:]:
            wall.draw()
            for bullet in player.bullets[:]:
                if wall.collide(bullet):
                    if bullet in player.bullets:
                        player.bullets.remove(bullet)
                    if wall.health <= 0:
                        walls.remove(wall)
                        
        # Отрисовка
        for enemy in enemies:
            enemy.draw()
            
        for powerup in powerups:
            powerup.draw()
            
        player.draw()
        
        for p in particles:
            p.draw()
            
        ui.draw(player, player.active_powerups)
        
        # Информация о волне
        wave_text = big_font.render(f"ВОЛНА {wave}", True, YELLOW)
        screen.blit(wave_text, (WIDTH//2 - wave_text.get_width()//2, 20))
        
        enemies_left = font.render(f"Врагов: {len(enemies)}", True, RED)
        screen.blit(enemies_left, (WIDTH//2 - 50, 60))
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()