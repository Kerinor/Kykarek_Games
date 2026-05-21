# games/flappy_bird.py
import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 400, 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (135, 206, 235)
BROWN = (139, 69, 19)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 36)

class Bird:
    def __init__(self):
        self.x = 100
        self.y = HEIGHT // 2
        self.radius = 15
        self.velocity = 0
        self.gravity = 0.5
        self.jump_power = -8
        
    def jump(self):
        self.velocity = self.jump_power
        
    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity
        
    def draw(self):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x + 5), int(self.y - 5)), 3)
        pygame.draw.polygon(screen, RED, [(int(self.x - 10), int(self.y)), 
                                          (int(self.x - 20), int(self.y - 5)),
                                          (int(self.x - 20), int(self.y + 5))])
        
    def off_screen(self):
        return self.y <= 0 or self.y >= HEIGHT

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 60
        self.gap = 150
        self.pipe_top = random.randint(50, HEIGHT - self.gap - 50)
        self.pipe_bottom = self.pipe_top + self.gap
        self.speed = 3
        self.passed = False
        
    def update(self):
        self.x -= self.speed
        
    def draw(self):
        # Верхняя труба
        pygame.draw.rect(screen, GREEN, (self.x, 0, self.width, self.pipe_top))
        pygame.draw.rect(screen, BROWN, (self.x - 5, self.pipe_top - 30, self.width + 10, 30))
        
        # Нижняя труба
        pygame.draw.rect(screen, GREEN, (self.x, self.pipe_bottom, self.width, HEIGHT - self.pipe_bottom))
        pygame.draw.rect(screen, BROWN, (self.x - 5, self.pipe_bottom, self.width + 10, 30))
        
    def off_screen(self):
        return self.x + self.width < 0
        
    def collide(self, bird):
        if bird.x + bird.radius > self.x and bird.x - bird.radius < self.x + self.width:
            if bird.y - bird.radius < self.pipe_top or bird.y + bird.radius > self.pipe_bottom:
                return True
        return False

def main():
    bird = Bird()
    pipes = []
    score = 0
    running = True
    game_over = False
    frame_count = 0
    
    while running:
        screen.fill(BLUE)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    bird.jump()
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_r:
                    main()
                    return
                if event.key == pygame.K_ESCAPE:
                    return
                    
        if not game_over:
            bird.update()
            
            # Спавн труб (каждые 90 кадров)
            frame_count += 1
            if frame_count > 90:
                frame_count = 0
                pipes.append(Pipe(WIDTH))
                
            # Обновление труб
            for pipe in pipes[:]:
                pipe.update()
                if pipe.off_screen():
                    pipes.remove(pipe)
                elif not pipe.passed and pipe.x + pipe.width < bird.x:
                    pipe.passed = True
                    score += 1
                if pipe.collide(bird):
                    game_over = True
                    
            if bird.off_screen():
                game_over = True
                
        # Отрисовка труб
        for pipe in pipes:
            pipe.draw()
        
        bird.draw()
        
        # Отрисовка земли
        pygame.draw.rect(screen, GREEN, (0, HEIGHT - 50, WIDTH, 50))
        pygame.draw.rect(screen, BROWN, (0, HEIGHT - 55, WIDTH, 5))
        
        # Счёт
        score_text = font.render(str(score), True, WHITE)
        screen.blit(score_text, (WIDTH//2 - 20, 50))
        
        if game_over:
            game_over_text = font.render("GAME OVER!", True, RED)
            restart_text = font.render("Press R to restart", True, WHITE)
            score_final = font.render(f"Score: {score}", True, WHITE)
            screen.blit(game_over_text, (WIDTH//2 - 100, HEIGHT//2 - 50))
            screen.blit(score_final, (WIDTH//2 - 60, HEIGHT//2))
            screen.blit(restart_text, (WIDTH//2 - 120, HEIGHT//2 + 50))
            
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()