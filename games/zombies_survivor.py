import pygame
import random
import sys
import math
from enum import Enum

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 700
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_RED = (150, 0, 0)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

# Настройки игры
GRAVITY = 0.8
GROUND_Y = HEIGHT - 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ZOMBIE SURVIVOR - Выживание с зомби")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 48)

# === КЛАССЫ ===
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
        size = max(1, int(3 * alpha))
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), size)

class Weapon:
    def __init__(self, name, damage, fire_rate, bullet_speed, ammo, color, bullet_count=1, spread=0, pierce=1):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate
        self.bullet_speed = bullet_speed
        self.ammo = ammo
        self.max_ammo = ammo
        self.color = color
        self.bullet_count = bullet_count
        self.spread = spread
        self.pierce = pierce
        self.reload_time = 0
        self.last_shot = 0
        
    def shoot(self, x, y, angle):
        if self.ammo <= 0:
            return []
        if pygame.time.get_ticks() - self.last_shot < self.fire_rate:
            return []
            
        self.last_shot = pygame.time.get_ticks()
        self.ammo -= 1
        bullets = []
        
        for i in range(self.bullet_count):
            spread_angle = angle + random.uniform(-self.spread, self.spread)
            bullets.append(Bullet(x, y, spread_angle, self.bullet_speed, self.damage, self.color, self.pierce))
            
        return bullets
        
    def reload(self):
        if self.reload_time <= 0:
            self.reload_time = 100
            self.ammo = self.max_ammo
            
    def update(self):
        if self.reload_time > 0:
            self.reload_time -= 1

class Bullet:
    def __init__(self, x, y, angle, speed, damage, color, pierce=1):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = speed
        self.damage = damage
        self.color = color
        self.pierce = pierce
        self.hit_count = 0
        self.radius = 4
        
    def update(self):
        self.x += self.speed * math.cos(math.radians(self.angle))
        self.y += self.speed * math.sin(math.radians(self.angle))
        
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)

class Zombie:
    def __init__(self, x, y, wave, zombie_type="normal"):
        self.x = x
        self.y = y
        self.wave = wave
        self.type = zombie_type
        self.width = 30
        self.height = 30
        
        # Характеристики в зависимости от типа
        if self.type == "normal":
            self.health = 30 + wave * 5
            self.speed = 1.5
            self.color = BROWN
            self.damage = 10
        elif self.type == "fast":
            self.health = 20 + wave * 3
            self.speed = 3
            self.color = ORANGE
            self.damage = 8
        elif self.type == "tank":
            self.health = 100 + wave * 15
            self.speed = 0.8
            self.color = DARK_RED
            self.damage = 20
        elif self.type == "boss":
            self.health = 300 + wave * 50
            self.speed = 1
            self.color = PURPLE
            self.damage = 30
            self.width = 50
            self.height = 50
            
        self.max_health = self.health
        self.vel_x = 0
        self.vel_y = 0
        self.last_attack = 0
        self.attack_cooldown = 1000
        self.particles = []
        
    def update(self, player_x, player_y, platforms):
        # Движение к игроку
        dx = player_x - self.x
        dy = player_y - self.y
        dist = max(1, math.hypot(dx, dy))
        self.vel_x = self.speed * dx / dist
        self.vel_y = self.speed * dy / dist
        
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Гравитация
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        # Проверка платформ
        for platform in platforms:
            if self.collide(platform):
                if self.vel_y > 0:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    
        # Обновление частиц
        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)
                
    def collide(self, platform):
        return (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y)
                
    def take_damage(self, damage):
        self.health -= damage
        for _ in range(5):
            self.particles.append(Particle(self.x + self.width//2, self.y + self.height//2, RED, lifetime=15))
        return self.health <= 0
        
    def attack(self, player):
        if pygame.time.get_ticks() - self.last_attack > self.attack_cooldown:
            self.last_attack = pygame.time.get_ticks()
            return self.damage
        return 0
        
    def draw(self):
        # Тело зомби
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
        # Глаза
        eye_y = self.y + self.height * 0.3
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.3), int(eye_y)), 5)
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.7), int(eye_y)), 5)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.3), int(eye_y)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.7), int(eye_y)), 3)
        
        # Полоска здоровья
        bar_width = self.width
        bar_height = 5
        hp_ratio = self.health / self.max_health
        pygame.draw.rect(screen, RED, (self.x, self.y - 10, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 10, bar_width * hp_ratio, bar_height))
        
        # Частицы
        for p in self.particles:
            p.draw()

class Character:
    def __init__(self, name, color, health, speed, ability, ability_cooldown, ability_duration):
        self.name = name
        self.color = color
        self.max_health = health
        self.health = health
        self.speed = speed
        self.ability = ability
        self.ability_cooldown = ability_cooldown
        self.ability_duration = ability_duration
        self.ability_timer = 0
        self.ability_active = False
        
    def use_ability(self):
        if self.ability_timer <= 0:
            self.ability_active = True
            self.ability_timer = self.ability_duration + self.ability_cooldown
            return True
        return False
        
    def update(self):
        if self.ability_timer > 0:
            self.ability_timer -= 1
            if self.ability_timer <= self.ability_cooldown:
                self.ability_active = False

class Player:
    def __init__(self, x, y, character):
        self.x = x
        self.y = y
        self.character = character
        self.width = 30
        self.height = 30
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.weapons = []
        self.current_weapon = 0
        self.invincible_timer = 0
        self.score = 0
        self.kills = 0
        self.particles = []
        
        # Инициализация оружия
        self.weapons = [
            Weapon("Пистолет", 25, 300, 15, 100, WHITE, 1, 2),
            Weapon("Дробовик", 40, 800, 12, 30, ORANGE, 5, 10, 1),
            Weapon("Автомат", 15, 100, 20, 200, YELLOW, 1, 5, 2),
            Weapon("Снайперка", 80, 1000, 30, 20, CYAN, 1, 0, 3),
            Weapon("Плазма", 50, 200, 18, 50, GREEN, 3, 15, 2),
            Weapon("Ракетница", 120, 1500, 10, 10, RED, 1, 5, 5),
            Weapon("Лазер", 35, 50, 25, 150, BLUE, 1, 0, 10),
        ]
        
    def jump(self):
        if self.on_ground:
            self.vel_y = -12
            
    def update(self, keys, platforms, zombies, bullets):
        # Движение
        self.vel_x = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel_x = -self.character.speed
            self.facing_right = False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel_x = self.character.speed
            self.facing_right = True
            
        self.x += self.vel_x
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        # Проверка платформ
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
                    
        # Использование способности
        if keys[pygame.K_e] and not self.character.ability_active:
            if self.character.use_ability():
                self.particles.append(Particle(self.x + self.width//2, self.y + self.height//2, 
                                               self.character.color, lifetime=30))
                
        # Обновление способности
        self.character.update()
        
        # Эффект способности
        if self.character.ability_active:
            if self.character.ability == "speed":
                self.character.speed = 8
            elif self.character.ability == "shield":
                self.invincible_timer = 10
            elif self.character.ability == "rage":
                for weapon in self.weapons:
                    weapon.fire_rate = weapon.fire_rate // 2
        else:
            if self.character.ability == "speed":
                self.character.speed = 5
            elif self.character.ability == "rage":
                for weapon in self.weapons:
                    weapon.fire_rate = weapon.fire_rate * 2
                    
        # Стрельба
        if keys[pygame.K_SPACE] or keys[pygame.K_LCTRL]:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            angle = math.degrees(math.atan2(mouse_y - (self.y + self.height//2), 
                                           mouse_x - (self.x + self.width//2)))
            new_bullets = self.weapons[self.current_weapon].shoot(
                self.x + self.width//2, self.y + self.height//2, angle)
            bullets.extend(new_bullets)
            
        # Смена оружия
        if keys[pygame.K_q]:
            self.current_weapon = (self.current_weapon - 1) % len(self.weapons)
            pygame.time.wait(150)
        if keys[pygame.K_r]:
            self.current_weapon = (self.current_weapon + 1) % len(self.weapons)
            pygame.time.wait(150)
            
        # Перезарядка
        if keys[pygame.K_f]:
            self.weapons[self.current_weapon].reload()
            
        # Обновление оружия
        self.weapons[self.current_weapon].update()
        
        # Неуязвимость
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
        # Обновление частиц
        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)
                
        # Границы
        self.x = max(0, min(WIDTH - self.width, self.x))
        if self.y > HEIGHT:
            return "dead"
            
        return "alive"
        
    def collide(self, platform):
        return (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y)
                
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            self.character.health -= damage
            self.invincible_timer = 30
            for _ in range(10):
                self.particles.append(Particle(self.x + self.width//2, self.y + self.height//2, RED))
            return self.character.health <= 0
        return False
        
    def draw(self):
        # Эффект способности
        if self.character.ability_active:
            pygame.draw.circle(screen, self.character.color, 
                             (self.x + self.width//2, self.y + self.height//2), 
                             self.width + 10, 3)
            
        # Тело игрока
        color = self.character.color if self.invincible_timer % 5 < 3 or self.invincible_timer == 0 else WHITE
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
        
        # Глаза
        if self.facing_right:
            pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.7), int(self.y + self.height * 0.3)), 5)
            pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.3), int(self.y + self.height * 0.3)), 5)
        else:
            pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.7), int(self.y + self.height * 0.3)), 5)
            pygame.draw.circle(screen, WHITE, (int(self.x + self.width * 0.3), int(self.y + self.height * 0.3)), 5)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.7), int(self.y + self.height * 0.3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.3), int(self.y + self.height * 0.3)), 3)
        
        # Оружие
        weapon_x = self.x + self.width if self.facing_right else self.x - 10
        pygame.draw.line(screen, GRAY, (weapon_x, self.y + self.height//2),
                        (weapon_x + 20 if self.facing_right else weapon_x - 20, 
                         self.y + self.height//2), 5)
        
        # Полоска здоровья
        bar_width = 60
        bar_height = 8
        hp_ratio = self.character.health / self.character.max_health
        pygame.draw.rect(screen, RED, (self.x + self.width//2 - bar_width//2, self.y - 15, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (self.x + self.width//2 - bar_width//2, self.y - 15, bar_width * hp_ratio, bar_height))
        
        # Полоска способности
        if self.character.ability_timer > 0:
            ability_ratio = self.character.ability_timer / (self.character.ability_duration + self.character.ability_cooldown)
            pygame.draw.rect(screen, BLUE, (self.x + self.width//2 - bar_width//2, self.y - 25, 
                                           bar_width * (1 - ability_ratio), 5))
            
        # Частицы
        for p in self.particles:
            p.draw()

class Platform:
    def __init__(self, x, y, width, height, color=GRAY):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

class Item:
    def __init__(self, x, y, item_type):
        self.x = x
        self.y = y
        self.type = item_type
        self.width = 20
        self.height = 20
        
    def draw(self):
        if self.type == "health":
            pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
            pygame.draw.line(screen, WHITE, (self.x + self.width//2, self.y + 5), 
                           (self.x + self.width//2, self.y + self.height - 5), 3)
            pygame.draw.line(screen, WHITE, (self.x + 5, self.y + self.height//2), 
                           (self.x + self.width - 5, self.y + self.height//2), 3)
        elif self.type == "ammo":
            pygame.draw.rect(screen, YELLOW, (self.x, self.y, self.width, self.height))
            pygame.draw.circle(screen, BLACK, (self.x + self.width//2, self.y + self.height//2), 5)

# === ПЕРСОНАЖИ ===
CHARACTERS = [
    Character("Солдат", GREEN, 100, 5, "rage", 3000, 5000),
    Character("Медик", WHITE, 80, 4, "heal", 2000, 3000),
    Character("Танк", BLUE, 200, 3, "shield", 4000, 4000),
    Character("Ниндзя", BLACK, 60, 7, "speed", 2500, 3000),
    Character("Маг", PURPLE, 70, 4, "teleport", 5000, 100),
]

# === СОЗДАНИЕ УРОВНЯ ===
def create_level():
    platforms = [
        Platform(0, GROUND_Y, WIDTH, 20, GREEN),
        Platform(100, 600, 150, 20, BROWN),
        Platform(300, 500, 150, 20, BROWN),
        Platform(550, 400, 150, 20, BROWN),
        Platform(800, 500, 150, 20, BROWN),
        Platform(1000, 400, 150, 20, BROWN),
        Platform(200, 300, 120, 20, GRAY),
        Platform(700, 250, 120, 20, GRAY),
        Platform(450, 200, 120, 20, GRAY),
    ]
    return platforms

# === ВЫБОР ПЕРСОНАЖА ===
def select_character():
    selected = 0
    while True:
        screen.fill(BLACK)
        title = big_font.render("ВЫБЕРИ ПЕРСОНАЖА", True, YELLOW)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        
        for i, char in enumerate(CHARACTERS):
            y_pos = 200 + i * 80
            color = YELLOW if i == selected else WHITE
            
            # Имя персонажа
            name_text = font.render(f"{char.name}", True, color)
            screen.blit(name_text, (200, y_pos))
            
            # Характеристики
            stats = f"HP: {char.max_health} | Скорость: {char.speed} | Способность: {char.ability}"
            stats_text = small_font.render(stats, True, GRAY)
            screen.blit(stats_text, (400, y_pos + 5))
            
            if i == selected:
                # Описание способности
                if char.ability == "rage":
                    desc = "Ярость: Удвоение скорости стрельбы на 5 секунд"
                elif char.ability == "heal":
                    desc = "Лечение: Восстановление 50 HP"
                elif char.ability == "shield":
                    desc = "Щит: Неуязвимость на 4 секунды"
                elif char.ability == "speed":
                    desc = "Скорость: Увеличение скорости передвижения"
                elif char.ability == "teleport":
                    desc = "Телепортация: Мгновенное перемещение"
                    
                desc_text = small_font.render(desc, True, CYAN)
                screen.blit(desc_text, (200, y_pos + 30))
                
        # Управление
        controls = small_font.render("W/S - выбор | SPACE - подтвердить", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 100))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    selected = (selected - 1) % len(CHARACTERS)
                if event.key == pygame.K_s:
                    selected = (selected + 1) % len(CHARACTERS)
                if event.key == pygame.K_SPACE:
                    return CHARACTERS[selected]

# === ОСНОВНАЯ ИГРА ===
def main():
    # Выбор персонажа
    character = select_character()
    
    # Инициализация игры
    platforms = create_level()
    player = Player(100, GROUND_Y - 50, character)
    zombies = []
    bullets = []
    items = []
    particles = []
    
    wave = 1
    zombies_to_spawn = 5
    score = 0
    kills = 0
    game_over = False
    wave_timer = 0
    spawn_timer = 0
    
    # Камера
    camera_x = 0
    
    running = True
    while running:
        dt = clock.tick(FPS)
        screen.fill(BLACK)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
                
        if game_over:
            game_over_text = big_font.render("GAME OVER!", True, RED)
            score_text = font.render(f"Счёт: {score} | Убито: {kills} | Волна: {wave}", True, WHITE)
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, GRAY)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 40))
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
            
        # Управление
        keys = pygame.key.get_pressed()
        status = player.update(keys, platforms, zombies, bullets)
        if status == "dead":
            game_over = True
            
        # Спавн зомби
        if len(zombies) < zombies_to_spawn and wave_timer <= 0:
            if spawn_timer <= 0:
                # Случайный тип зомби
                zombie_type = random.choices(["normal", "fast", "tank"], weights=[0.6, 0.3, 0.1])[0]
                if wave % 5 == 0 and len(zombies) == 0:
                    zombie_type = "boss"
                zombie_x = random.choice([-50, WIDTH + 50])
                zombie_y = GROUND_Y - 30
                zombies.append(Zombie(zombie_x, zombie_y, wave, zombie_type))
                spawn_timer = 30
            else:
                spawn_timer -= 1
        elif len(zombies) == 0 and wave_timer <= 0:
            wave += 1
            zombies_to_spawn = 5 + wave // 2
            wave_timer = 180
            # Спавн аптечек
            for _ in range(random.randint(1, 3)):
                items.append(Item(random.randint(100, WIDTH-100), GROUND_Y - 30, "health"))
                
        if wave_timer > 0:
            wave_timer -= 1
            
        # Обновление зомби
        for zombie in zombies[:]:
            zombie.update(player.x, player.y, platforms)
            
            # Атака зомби
            if (abs(zombie.x - player.x) < 40 and abs(zombie.y - player.y) < 40):
                damage = zombie.attack(player)
                if damage > 0:
                    if player.take_damage(damage):
                        game_over = True
                        
        # Обновление пуль
        for bullet in bullets[:]:
            bullet.update()
            if bullet.x < -100 or bullet.x > WIDTH + 100 or bullet.y < -100 or bullet.y > HEIGHT + 100:
                bullets.remove(bullet)
                continue
                
            # Попадания в зомби
            for zombie in zombies[:]:
                if (bullet.x > zombie.x and bullet.x < zombie.x + zombie.width and
                    bullet.y > zombie.y and bullet.y < zombie.y + zombie.height):
                    if zombie.take_damage(bullet.damage):
                        zombies.remove(zombie)
                        score += 10
                        kills += 1
                        # Шанс выпадения предметов
                        if random.random() < 0.3:
                            items.append(Item(zombie.x, zombie.y, random.choice(["health", "ammo"])))
                    bullet.hit_count += 1
                    if bullet.hit_count >= bullet.pierce:
                        if bullet in bullets:
                            bullets.remove(bullet)
                    break
                    
        # Обновление предметов
        for item in items[:]:
            if (player.x < item.x + item.width and
                player.x + player.width > item.x and
                player.y < item.y + item.height and
                player.y + player.height > item.y):
                if item.type == "health":
                    player.character.health = min(player.character.max_health, 
                                                  player.character.health + 30)
                elif item.type == "ammo":
                    player.weapons[player.current_weapon].ammo = min(
                        player.weapons[player.current_weapon].max_ammo,
                        player.weapons[player.current_weapon].ammo + 
                        player.weapons[player.current_weapon].max_ammo // 2)
                items.remove(item)
                
        # Камера
        camera_x = player.x - WIDTH//2
        camera_x = max(0, min(camera_x, 2000 - WIDTH))
        
        # Отрисовка (со смещением камеры)
        for platform in platforms:
            platform.draw()
        for item in items:
            item.draw()
        for zombie in zombies:
            zombie.draw()
        for bullet in bullets:
            bullet.draw()
        player.draw()
        for p in particles:
            p.draw()
            
        # Интерфейс
        weapon = player.weapons[player.current_weapon]
        ui_y = 10
        
        score_text = font.render(f"Счёт: {score}", True, WHITE)
        screen.blit(score_text, (10, ui_y))
        
        kills_text = font.render(f"Убито: {kills}", True, WHITE)
        screen.blit(kills_text, (10, ui_y + 30))
        
        wave_text = font.render(f"Волна: {wave}", True, YELLOW)
        screen.blit(wave_text, (10, ui_y + 60))
        
        weapon_text = font.render(f"Оружие: {weapon.name} [{weapon.ammo}/{weapon.max_ammo}]", True, weapon.color)
        screen.blit(weapon_text, (10, ui_y + 90))
        
        zombies_text = font.render(f"Зомби: {len(zombies)}", True, RED)
        screen.blit(zombies_text, (10, ui_y + 120))
        
        # Индикатор способности
        if player.character.ability_timer > 0:
            ability_text = font.render(f"Способность готова: E", True, GREEN)
            screen.blit(ability_text, (WIDTH - 250, ui_y))
        else:
            ability_text = font.render(f"Способность: {player.character.ability_timer//60}", True, GRAY)
            screen.blit(ability_text, (WIDTH - 250, ui_y))
            
        # Управление
        controls = small_font.render("WASD/←→ - движение | Пробел/CTRL - стрельба | Q/E - оружие | F - перезарядка | E - способность", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 30))
        
        pygame.display.flip()
        
    pygame.quit()

small_font = pygame.font.SysFont("Arial", 16)

if __name__ == "__main__":
    main()