# games/tetris.py
import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 400, 600
BLOCK_SIZE = 30
COLS = WIDTH // BLOCK_SIZE
ROWS = HEIGHT // BLOCK_SIZE
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
COLORS = [(0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255), 
          (255, 255, 0), (255, 0, 255), (0, 255, 255), (255, 165, 0)]

SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[1, 1, 0], [0, 1, 1]],
    [[0, 1, 1], [1, 1, 0]]
]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Тетрис")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

class Tetris:
    def __init__(self):
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.current_piece = self.new_piece()
        self.score = 0
        self.game_over = False
        
    def new_piece(self):
        shape = random.choice(SHAPES)
        color = random.randint(1, len(COLORS)-1)
        return {'shape': [row[:] for row in shape], 'color': color, 'x': COLS//2 - len(shape[0])//2, 'y': 0}
        
    def collide(self, piece, x, y):
        for i, row in enumerate(piece['shape']):
            for j, cell in enumerate(row):
                if cell:
                    if x + j < 0 or x + j >= COLS or y + i >= ROWS:
                        return True
                    if y + i >= 0 and self.grid[y + i][x + j] != 0:
                        return True
        return False
        
    def merge(self):
        for i, row in enumerate(self.current_piece['shape']):
            for j, cell in enumerate(row):
                if cell and self.current_piece['y'] + i >= 0:
                    self.grid[self.current_piece['y'] + i][self.current_piece['x'] + j] = self.current_piece['color']
        self.clear_lines()
        self.current_piece = self.new_piece()
        if self.collide(self.current_piece, self.current_piece['x'], self.current_piece['y']):
            self.game_over = True
            
    def clear_lines(self):
        lines_cleared = 0
        i = ROWS - 1
        while i >= 0:
            if all(self.grid[i]):
                del self.grid[i]
                self.grid.insert(0, [0 for _ in range(COLS)])
                lines_cleared += 1
            else:
                i -= 1
        self.score += lines_cleared * 100
        
    def rotate(self):
        rotated_shape = list(zip(*self.current_piece['shape'][::-1]))
        rotated = {'shape': [list(row) for row in rotated_shape], 
                   'color': self.current_piece['color'], 
                   'x': self.current_piece['x'], 
                   'y': self.current_piece['y']}
        if not self.collide(rotated, rotated['x'], rotated['y']):
            self.current_piece = rotated
            
    def move(self, dx, dy):
        if not self.collide(self.current_piece, self.current_piece['x'] + dx, self.current_piece['y'] + dy):
            self.current_piece['x'] += dx
            self.current_piece['y'] += dy
            return True
        elif dy == 1:
            self.merge()
        return False
        
    def draw(self):
        for i, row in enumerate(self.grid):
            for j, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(screen, COLORS[cell], (j*BLOCK_SIZE, i*BLOCK_SIZE, BLOCK_SIZE-1, BLOCK_SIZE-1))
                    
        if self.current_piece:
            for i, row in enumerate(self.current_piece['shape']):
                for j, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(screen, COLORS[self.current_piece['color']], 
                                       ((self.current_piece['x'] + j)*BLOCK_SIZE, 
                                        (self.current_piece['y'] + i)*BLOCK_SIZE, 
                                        BLOCK_SIZE-1, BLOCK_SIZE-1))

def main():
    game = Tetris()
    fall_time = 0
    fall_speed = 500
    running = True
    
    while running:
        screen.fill(BLACK)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and not game.game_over:
                if event.key == pygame.K_LEFT:
                    game.move(-1, 0)
                if event.key == pygame.K_RIGHT:
                    game.move(1, 0)
                if event.key == pygame.K_DOWN:
                    game.move(0, 1)
                if event.key == pygame.K_UP:
                    game.rotate()
                if event.key == pygame.K_SPACE:
                    while game.move(0, 1):
                        pass
                    
        if not game.game_over:
            fall_time += clock.get_rawtime()
            if fall_time >= fall_speed:
                game.move(0, 1)
                fall_time = 0
                
        game.draw()
        
        score_text = font.render(f"Score: {game.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if game.game_over:
            game_over_text = font.render("GAME OVER!", True, WHITE)
            restart_text = font.render("Press R to restart", True, WHITE)
            screen.blit(game_over_text, (WIDTH//2 - 80, HEIGHT//2 - 30))
            screen.blit(restart_text, (WIDTH//2 - 100, HEIGHT//2 + 10))
            
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:
                game = Tetris()
                fall_time = 0
            
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()