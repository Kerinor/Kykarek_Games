import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 400, 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Гонки")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

class Player:
    def __init__(self):
        self.x = WIDTH//2 - 25
        self.y = HEIGHT - 100
        self.width = 50
        self.height = 80
        self.speed = 7
        
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
            
    def draw(self):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
        pygame.draw.circle(screen, BLACK, (self.x + self.width//2, self.y + self.height//2), 10)

class Enemy:
    def __init__(self):
        self.x = random.randint(0, WIDTH - 50)
        self.y = -80
        self.width = 50
        self.height = 80
        self.speed = random.randint(3, 8)
        
    def move(self):
        self.y += self.speed
        
    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
        
    def off_screen(self):
        return self.y > HEIGHT

def main():
    player = Player()
    enemies = []
    score = 0
    running = True
    
    while running:
        screen.fill(BLACK)
        
        # Рисуем дорогу
        pygame.draw.rect(screen, GREEN, (0, 0, WIDTH, HEIGHT))
        pygame.draw.rect(screen, WHITE, (WIDTH//2 - 25, 0, 50, HEIGHT))
        pygame.draw.line(screen, YELLOW, (WIDTH//2, 0), (WIDTH//2, HEIGHT), 5)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
                
        keys = pygame.key.get_pressed()
        player.move(keys)
        
        # Спавн врагов
        if random.randint(1, 30) == 1:
            enemies.append(Enemy())
            
        # Обновление врагов
        for enemy in enemies[:]:
            enemy.move()
            if enemy.off_screen():
                enemies.remove(enemy)
                score += 10
                
            # Проверка столкновения
            if (player.x < enemy.x + enemy.width and
                player.x + player.width > enemy.x and
                player.y < enemy.y + enemy.height and
                player.y + player.height > enemy.y):
                
                # Экран Game Over
                screen.fill(BLACK)
                text1 = font.render("GAME OVER!", True, RED)
                text2 = font.render(f"Счёт: {score}", True, WHITE)
                screen.blit(text1, (WIDTH//2 - text1.get_width()//2, HEIGHT//2 - 50))
                screen.blit(text2, (WIDTH//2 - text2.get_width()//2, HEIGHT//2))
                pygame.display.flip()
                
                waiting = True
                while waiting:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            return
                        if event.type == pygame.KEYDOWN:
                            waiting = False
                return
                
        # Отрисовка
        player.draw()
        for enemy in enemies:
            enemy.draw()
            
        # Счёт
        score_text = font.render(f"Счёт: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        pygame.display.flip()
        clock.tick(FPS)
        
if __name__ == "__main__":
    main()