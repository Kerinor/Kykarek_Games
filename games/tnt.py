import pygame
import random
import sys

# Инициализация Pygame
pygame.init()

# === КОНСТАНТЫ ===
WIDTH = 800
HEIGHT = 600
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
SKY_BLUE = (135, 206, 235)

# Игровые настройки
GRAVITY = 0.8
JUMP_POWER = -15
PLAYER_SPEED = 5
ENEMY_SPEED = 2
COIN_SIZE = 15
PLAYER_SIZE = 30

# Настройка экрана
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Платформер - Собери монеты!")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 24)

# === КЛАССЫ ===
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PLAYER_SIZE
        self.height = PLAYER_SIZE
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.health = 3
        self.invincible_timer = 0
        self.score = 0
        
    def update(self, platforms, enemies, coins):
        # Горизонтальное движение
        self.x += self.vel_x
        
        # Вертикальное движение и гравитация
        self.vel_y += GRAVITY
        self.y += self.vel_y
        
        # Проверка столкновений с платформами
        self.on_ground = False
        for platform in platforms:
            if self.collide(platform):
                if self.vel_y > 0 and self.y + self.height > platform.y:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0 and self.y < platform.y + platform.height:
                    self.y = platform.y + platform.height
                    self.vel_y = 0
        
        # Сбор монет
        for coin in coins[:]:
            if self.collide_rect(coin):
                coins.remove(coin)
                self.score += 10
                
        # Проверка столкновений с врагами
        for enemy in enemies[:]:
            if self.collide_rect(enemy):
                if self.vel_y > 0 and self.y + self.height > enemy.y + enemy.height//2:
                    # Игрок прыгнул на врага
                    enemies.remove(enemy)
                    self.vel_y = JUMP_POWER / 2
                    self.score += 20
                else:
                    # Враг коснулся игрока сбоку
                    if self.invincible_timer <= 0:
                        self.health -= 1
                        self.invincible_timer = 60  # 1 секунда неуязвимости
                        self.vel_y = JUMP_POWER / 2
                        self.vel_x = -10 if self.facing_right else 10
                        if self.health <= 0:
                            return "dead"
        
        # Обновление таймера неуязвимости
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
        # Проверка выхода за пределы экрана
        if self.y > HEIGHT:
            return "dead"
            
        # Ограничение по краям экрана
        if self.x < 0:
            self.x = 0
        if self.x + self.width > WIDTH:
            self.x = WIDTH - self.width
            
        return "alive"
    
    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_POWER
            
    def move_left(self):
        self.vel_x = -PLAYER_SPEED
        self.facing_right = False
        
    def move_right(self):
        self.vel_x = PLAYER_SPEED
        self.facing_right = True
        
    def stop(self):
        self.vel_x = 0
        
    def collide(self, platform):
        return (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y < platform.y + platform.height and
                self.y + self.height > platform.y)
    
    def collide_rect(self, obj):
        return (self.x < obj.x + obj.width and
                self.x + self.width > obj.x and
                self.y < obj.y + obj.height and
                self.y + self.height > obj.y)
    
    def draw(self):
        # Эффект мигания при неуязвимости
        if self.invincible_timer > 0 and self.invincible_timer % 6 < 3:
            return
            
        # Тело игрока
        if self.facing_right:
            pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
            pygame.draw.circle(screen, WHITE, (self.x + self.width - 5, self.y + 8), 5)
        else:
            pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
            pygame.draw.circle(screen, WHITE, (self.x + 5, self.y + 8), 5)
            
        # Глаза
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width*0.7), int(self.y + self.height*0.3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width*0.3), int(self.y + self.height*0.3)), 3)

class Platform:
    def __init__(self, x, y, width, height, color=GRAY):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Добавляем текстуру
        if self.color == GREEN:
            pygame.draw.rect(screen, (0, 150, 0), (self.x, self.y, self.width, 5))

class Enemy:
    def __init__(self, x, y, width=25, height=25, move_range=100):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.start_x = x
        self.move_range = move_range
        self.direction = 1
        self.speed = ENEMY_SPEED
        
    def update(self):
        self.x += self.speed * self.direction
        if self.x > self.start_x + self.move_range:
            self.direction = -1
        elif self.x < self.start_x - self.move_range:
            self.direction = 1
            
    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
        # Глаза врага
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width*0.7), int(self.y + self.height*0.3)), 3)
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width*0.3), int(self.y + self.height*0.3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width*0.7), int(self.y + self.height*0.3)), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.width*0.3), int(self.y + self.height*0.3)), 2)

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = COIN_SIZE
        self.height = COIN_SIZE
        self.animation_frame = 0
        
    def update(self):
        self.animation_frame += 1
        
    def draw(self):
        # Анимация монеты
        size = COIN_SIZE + abs(self.animation_frame % 10 - 5) // 3
        pygame.draw.circle(screen, YELLOW, (int(self.x + COIN_SIZE//2), int(self.y + COIN_SIZE//2)), size//2)
        pygame.draw.circle(screen, ORANGE, (int(self.x + COIN_SIZE//2), int(self.y + COIN_SIZE//2)), size//4)

class Spike:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        
    def draw(self):
        points = [
            (self.x + self.width//2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, GRAY, points)

# === СОЗДАНИЕ УРОВНЯ ===
def create_level():
    platforms = [
        # Земля
        Platform(0, HEIGHT - 40, WIDTH, 40, GREEN),
        # Платформы для прыжков
        Platform(100, 500, 100, 20, BROWN),
        Platform(250, 450, 80, 20, BROWN),
        Platform(400, 400, 100, 20, BROWN),
        Platform(550, 350, 80, 20, BROWN),
        Platform(700, 300, 100, 20, BROWN),
        # Платформа над землей
        Platform(50, 200, 150, 20, BROWN),
        Platform(600, 150, 150, 20, BROWN),
        # Секретная платформа
        Platform(350, 100, 100, 20, PURPLE),
    ]
    
    enemies = [
        Enemy(150, HEIGHT - 65, move_range=80),
        Enemy(450, HEIGHT - 65, move_range=100),
        Enemy(650, HEIGHT - 65, move_range=60),
        Enemy(100, 475, move_range=60),  # На платформе
        Enemy(500, 375, move_range=80),  # На платформе
    ]
    
    coins = [
        Coin(120, 470),
        Coin(270, 420),
        Coin(430, 370),
        Coin(580, 320),
        Coin(730, 270),
        Coin(80, 170),
        Coin(630, 120),
        Coin(380, 70),
        Coin(200, HEIGHT - 60),
        Coin(500, HEIGHT - 60),
        Coin(700, HEIGHT - 60),
    ]
    
    spikes = [
        Spike(300, HEIGHT - 35),
        Spike(320, HEIGHT - 35),
        Spike(340, HEIGHT - 35),
        Spike(360, HEIGHT - 35),
        Spike(500, HEIGHT - 35),
        Spike(520, HEIGHT - 35),
    ]
    
    return platforms, enemies, coins, spikes

# === ЭКРАН ЗАГРУЗКИ ===
def show_start_screen():
    screen.fill(SKY_BLUE)
    
    title = font.render("2D ПЛАТФОРМЕР", True, BLUE)
    subtitle = small_font.render("Собери монеты и избегай врагов!", True, BLACK)
    controls1 = small_font.render("Управление:", True, BLACK)
    controls2 = small_font.render("← → - движение", True, BLACK)
    controls3 = small_font.render("↑ или ПРОБЕЛ - прыжок", True, BLACK)
    start = small_font.render("Нажмите ПРОБЕЛ для начала", True, GREEN)
    
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
    screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 160))
    screen.blit(controls1, (WIDTH//2 - controls1.get_width()//2, 250))
    screen.blit(controls2, (WIDTH//2 - controls2.get_width()//2, 290))
    screen.blit(controls3, (WIDTH//2 - controls3.get_width()//2, 330))
    screen.blit(start, (WIDTH//2 - start.get_width()//2, 450))
    
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False

# === ОСНОВНАЯ ИГРА ===
def game_loop():
    platforms, enemies, coins, spikes = create_level()
    player = Player(50, HEIGHT - 100)
    
    camera_x = 0
    score = 0
    game_over = False
    victory = False
    
    running = True
    while running:
        screen.fill(SKY_BLUE)
        
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    player.jump()
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT and player.vel_x < 0:
                    player.stop()
                if event.key == pygame.K_RIGHT and player.vel_x > 0:
                    player.stop()
        
        # Управление
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player.move_left()
        if keys[pygame.K_RIGHT]:
            player.move_right()
            
        # Обновление игрока
        status = player.update(platforms, enemies, coins)
        if status == "dead":
            game_over = True
            
        # Проверка на победу (собрать все монеты)
        if len(coins) == 0 and not game_over:
            victory = True
            
        # Обновление врагов
        for enemy in enemies:
            enemy.update()
            
        # Обновление монет
        for coin in coins:
            coin.update()
            
        # Проверка столкновений с шипами
        for spike in spikes:
            if player.collide_rect(spike):
                game_over = True
                
        # Камера следует за игроком
        camera_x = player.x - WIDTH//2
        if camera_x < 0:
            camera_x = 0
        if camera_x > 2000 - WIDTH:
            camera_x = 2000 - WIDTH
            
        # Отрисовка объектов с учетом камеры
        for platform in platforms:
            platform.draw()
        for spike in spikes:
            spike.draw()
        for enemy in enemies:
            enemy.draw()
        for coin in coins:
            coin.draw()
        player.draw()
        
        # Отрисовка интерфейса
        score_text = small_font.render(f"Счёт: {player.score}", True, BLACK)
        health_text = small_font.render(f"Здоровье: {'❤️' * player.health}", True, RED)
        coins_text = small_font.render(f"Монет осталось: {len(coins)}", True, YELLOW)
        
        screen.blit(score_text, (10, 10))
        screen.blit(health_text, (10, 40))
        screen.blit(coins_text, (10, 70))
        
        # Экран победы
        if victory:
            victory_text = font.render("ПОБЕДА!", True, GREEN)
            score_text = small_font.render(f"Финальный счёт: {player.score}", True, BLACK)
            restart_text = small_font.render("Нажмите R для новой игры или ESC для выхода", True, BLACK)
            
            screen.blit(victory_text, (WIDTH//2 - victory_text.get_width()//2, HEIGHT//2 - 50))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
            pygame.display.flip()
            
            # Ожидание нажатия клавиши
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            return "restart"
                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
            return "restart"
            
        # Экран Game Over
        if game_over:
            game_over_text = font.render("GAME OVER!", True, RED)
            score_text = small_font.render(f"Ваш счёт: {player.score}", True, BLACK)
            restart_text = small_font.render("Нажмите R для новой игры или ESC для выхода", True, BLACK)
            
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 50))
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
            pygame.display.flip()
            
            # Ожидание нажатия клавиши
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            return "restart"
                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
            return "restart"
            
        pygame.display.flip()
        clock.tick(FPS)
        
    return "quit"

# === ГЛАВНЫЙ ЦИКЛ ===
def main():
    show_start_screen()
    
    while True:
        result = game_loop()
        if result == "quit":
            break
            
if __name__ == "__main__":
    main()