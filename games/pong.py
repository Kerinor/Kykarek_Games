# games/pong.py
import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 800, 500
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Пинг-Понг")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 36)

class Paddle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.width = 15
        self.height = 100
        self.color = color
        self.speed = 7
        
    def move(self, up_key, down_key):
        keys = pygame.key.get_pressed()
        if keys[up_key] and self.y > 0:
            self.y -= self.speed
        if keys[down_key] and self.y < HEIGHT - self.height:
            self.y += self.speed
            
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
class Ball:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.radius = 8
        self.speed_x = 5 * random.choice([-1, 1])
        self.speed_y = 5 * random.choice([-1, 1])
        
    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y
        
        if self.y <= 0 or self.y >= HEIGHT:
            self.speed_y *= -1
            
    def draw(self):
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius)
        
    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.speed_x = 5 * random.choice([-1, 1])
        self.speed_y = 5 * random.choice([-1, 1])

def main():
    player = Paddle(20, HEIGHT//2 - 50, BLUE)
    opponent = Paddle(WIDTH - 35, HEIGHT//2 - 50, RED)
    ball = Ball()
    
    player_score = 0
    opponent_score = 0
    running = True
    
    while running:
        screen.fill(BLACK)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
                
        player.move(pygame.K_w, pygame.K_s)
        
        # AI противника
        if opponent.y + opponent.height//2 < ball.y:
            opponent.y += 4
        else:
            opponent.y -= 4
        opponent.y = max(0, min(HEIGHT - opponent.height, opponent.y))
        
        ball.move()
        
        # Столкновение с ракетками
        if (ball.x - ball.radius <= player.x + player.width and 
            player.y < ball.y < player.y + player.height):
            ball.speed_x *= -1
            ball.speed_x += 0.5 if ball.speed_x > 0 else -0.5
            
        if (ball.x + ball.radius >= opponent.x and 
            opponent.y < ball.y < opponent.y + opponent.height):
            ball.speed_x *= -1
            ball.speed_x -= 0.5 if ball.speed_x > 0 else -0.5
            
        # Очки
        if ball.x < 0:
            opponent_score += 1
            ball.reset()
        if ball.x > WIDTH:
            player_score += 1
            ball.reset()
            
        # Отрисовка
        player.draw()
        opponent.draw()
        ball.draw()
        
        # Счёт
        player_text = font.render(str(player_score), True, BLUE)
        opponent_text = font.render(str(opponent_score), True, RED)
        screen.blit(player_text, (WIDTH//4, 20))
        screen.blit(opponent_text, (3*WIDTH//4, 20))
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()