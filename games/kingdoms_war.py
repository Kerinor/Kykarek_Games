# games/kingdoms_war.py
import pygame
import random
import sys
import math

pygame.init()

# Константы
WIDTH, HEIGHT = 1024, 768
TILE_SIZE = 40
GRID_WIDTH = WIDTH // TILE_SIZE
GRID_HEIGHT = HEIGHT // TILE_SIZE
FPS = 60

# Цвета
COLOR_GRASS = (34, 139, 34)
COLOR_ROAD = (139, 69, 19)
COLOR_MOUNTAIN = (101, 67, 33)
COLOR_WATER = (0, 105, 148)
COLOR_RED = (200, 0, 0)
COLOR_BLUE = (0, 0, 200)
COLOR_YELLOW = (255, 215, 0)
COLOR_GREEN = (0, 200, 0)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("⚔️ Войны Королевств")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 18)
font_small = pygame.font.SysFont("Arial", 14)

class Tile:
    def __init__(self, x, y, terrain_type="grass"):
        self.x = x
        self.y = y
        self.terrain = terrain_type  # grass, mountain, water, road
        self.owner = None  # None, "player", "enemy1", "enemy2"
        self.army = 0
        self.is_capital = False

    def draw(self):
        color = COLOR_GRASS
        if self.terrain == "mountain":
            color = COLOR_MOUNTAIN
        elif self.terrain == "water":
            color = COLOR_WATER
        elif self.terrain == "road":
            color = COLOR_ROAD

        pygame.draw.rect(screen, color, (self.x * TILE_SIZE, self.y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        pygame.draw.rect(screen, COLOR_BLACK, (self.x * TILE_SIZE, self.y * TILE_SIZE, TILE_SIZE, TILE_SIZE), 1)

        # Рисуем владельца
        if self.owner:
            if self.owner == "player":
                pygame.draw.circle(screen, COLOR_GREEN, 
                                   (self.x * TILE_SIZE + TILE_SIZE//2, self.y * TILE_SIZE + TILE_SIZE//2), 
                                   TILE_SIZE//4)
            elif self.owner == "enemy1":
                pygame.draw.circle(screen, COLOR_RED, 
                                   (self.x * TILE_SIZE + TILE_SIZE//2, self.y * TILE_SIZE + TILE_SIZE//2), 
                                   TILE_SIZE//4)
            elif self.owner == "enemy2":
                pygame.draw.circle(screen, COLOR_BLUE, 
                                   (self.x * TILE_SIZE + TILE_SIZE//2, self.y * TILE_SIZE + TILE_SIZE//2), 
                                   TILE_SIZE//4)

        # Рисуем количество войск
        if self.army > 0:
            text = font_small.render(str(self.army), True, COLOR_WHITE)
            screen.blit(text, (self.x * TILE_SIZE + TILE_SIZE//2 - text.get_width()//2,
                               self.y * TILE_SIZE + TILE_SIZE//2 - text.get_height()//2))

        # Капитал
        if self.is_capital:
            pygame.draw.circle(screen, COLOR_YELLOW, 
                               (self.x * TILE_SIZE + TILE_SIZE//2, self.y * TILE_SIZE + TILE_SIZE//2), 
                               TILE_SIZE//6)

class Kingdom:
    def __init__(self, color, name, start_x, start_y):
        self.color = color
        self.name = name
        self.capital = (start_x, start_y)
        self.tiles = set()
        self.army_total = 0
        self.resources = 100  # Ресурсы для набора армии
        self.reinforce_timer = 0

    def add_tile(self, tile):
        self.tiles.add((tile.x, tile.y))
        tile.owner = self.name
        tile.is_capital = (tile.x, tile.y) == self.capital
        self.army_total += tile.army

    def update(self, tiles):
        # Постепенное восстановление ресурсов
        self.reinforce_timer += 1
        if self.reinforce_timer >= 60:  # 1 секунда (60 FPS)
            self.resources += 1
            self.reinforce_timer = 0

        # Распределение армии — по одному солдату на каждые 5 тайлов
        if len(self.tiles) > 0:
            new_army = len(self.tiles) // 5
            if new_army > self.army_total:
                diff = new_army - self.army_total
                if self.resources >= diff:
                    self.resources -= diff
                    # Добавляем солдаты на случайные тайлы своего владения
                    for _ in range(diff):
                        tile = random.choice([tiles[y][x] for x, y in self.tiles])
                        tile.army += 1
                    self.army_total = new_army

class Game:
    def __init__(self):
        self.tiles = [[Tile(x, y, self.random_terrain()) for x in range(GRID_WIDTH)] for y in range(GRID_HEIGHT)]
        self.player = Kingdom(COLOR_GREEN, "player", GRID_WIDTH//2, GRID_HEIGHT//2)
        self.enemy1 = Kingdom(COLOR_RED, "enemy1", 5, 5)
        self.enemy2 = Kingdom(COLOR_BLUE, "enemy2", GRID_WIDTH - 6, GRID_HEIGHT - 6)

        # Назначаем столицы
        self.tiles[self.player.capital[1]][self.player.capital[0]].owner = "player"
        self.tiles[self.player.capital[1]][self.player.capital[0]].is_capital = True
        self.tiles[self.player.capital[1]][self.player.capital[0]].army = 10

        self.tiles[self.enemy1.capital[1]][self.enemy1.capital[0]].owner = "enemy1"
        self.tiles[self.enemy1.capital[1]][self.enemy1.capital[0]].is_capital = True
        self.tiles[self.enemy1.capital[1]][self.enemy1.capital[0]].army = 8

        self.tiles[self.enemy2.capital[1]][self.enemy2.capital[0]].owner = "enemy2"
        self.tiles[self.enemy2.capital[1]][self.enemy2.capital[0]].is_capital = True
        self.tiles[self.enemy2.capital[1]][self.enemy2.capital[0]].army = 8

        # Добавляем столицы в владения
        self.player.add_tile(self.tiles[self.player.capital[1]][self.player.capital[0]])
        self.enemy1.add_tile(self.tiles[self.enemy1.capital[1]][self.enemy1.capital[0]])
        self.enemy2.add_tile(self.tiles[self.enemy2.capital[1]][self.enemy2.capital[0]])

        self.selected_tile = None
        self.game_state = "select"  # select, move
        self.turn = "player"  # player, enemy1, enemy2
        self.winner = None

    def random_terrain(self):
        r = random.random()
        if r < 0.6: return "grass"
        elif r < 0.8: return "road"
        elif r < 0.9: return "mountain"
        else: return "water"

    def get_tile_at(self, pos):
        x, y = pos
        grid_x = x // TILE_SIZE
        grid_y = y // TILE_SIZE
        if 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT:
            return self.tiles[grid_y][grid_x]
        return None

    def update(self):
        if self.winner:
            return

        # Ход врагов
        if self.turn != "player":
            self.enemy_turn()
            self.turn = "player"
            return

        # Обновление королевств
        self.player.update(self.tiles)
        self.enemy1.update(self.tiles)
        self.enemy2.update(self.tiles)

        # Проверка победы
        if len(self.player.tiles) == GRID_WIDTH * GRID_HEIGHT:
            self.winner = "player"
        elif len(self.enemy1.tiles) == GRID_WIDTH * GRID_HEIGHT:
            self.winner = "enemy1"
        elif len(self.enemy2.tiles) == GRID_WIDTH * GRID_HEIGHT:
            self.winner = "enemy2"
        elif len(self.player.tiles) == 0:
            self.winner = "enemy1" if len(self.enemy1.tiles) > len(self.enemy2.tiles) else "enemy2"

    def enemy_turn(self):
        # Простая ИИ-логика: атака ближайшего врага
        kingdoms = [self.enemy1, self.enemy2]
        for kingdom in kingdoms:
            if not kingdom.tiles:
                continue
            targets = []
            for x, y in kingdom.tiles:
                tile = self.tiles[y][x]
                if tile.army < 2:
                    continue
                for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT:
                        target = self.tiles[ny][nx]
                        if target.owner and target.owner != kingdom.name:
                            targets.append((tile, target))

            if targets:
                attacker, target = random.choice(targets)
                if attacker.army > target.army:
                    attack_power = attacker.army // 2
                    target.army -= attack_power
                    attacker.army -= attack_power
                    if target.army <= 0:
                        target.owner = kingdom.name
                        kingdom.add_tile(target)
                        if target.is_capital:
                            target.is_capital = False  # Перемещение столицы?
                            # Упрощение: не меняем столицы

    def handle_click(self, pos):
        if self.winner:
            return

        tile = self.get_tile_at(pos)
        if not tile:
            return

        if self.game_state == "select":
            if tile.owner == "player" and tile.army > 1:
                self.selected_tile = tile
                self.game_state = "move"
            else:
                self.selected_tile = None

        elif self.game_state == "move":
            if not self.selected_tile:
                return

            dx = tile.x - self.selected_tile.x
            dy = tile.y - self.selected_tile.y
            if abs(dx) <= 1 and abs(dy) <= 1 and tile.terrain != "water" and tile.terrain != "mountain":
                if tile.owner == "player":
                    # Перемещение внутри своих территорий
                    move_count = min(self.selected_tile.army // 2, 5)
                    self.selected_tile.army -= move_count
                    tile.army += move_count
                elif tile.owner is None:
                    # Захват нейтральной земли
                    move_count = min(self.selected_tile.army // 2, 5)
                    self.selected_tile.army -= move_count
                    tile.army = move_count
                    tile.owner = "player"
                    self.player.add_tile(tile)
                elif tile.owner in ["enemy1", "enemy2"]:
                    # Атака врага
                    attack_power = min(self.selected_tile.army // 2, 10)
                    tile.army -= attack_power
                    self.selected_tile.army -= attack_power
                    if tile.army <= 0:
                        tile.owner = "player"
                        tile.army = max(1, attack_power // 2)
                        self.player.add_tile(tile)

            self.selected_tile = None
            self.game_state = "select"
            self.turn = "enemy1"  # Переход к врагу

    def draw(self):
        screen.fill(COLOR_BLACK)

        # Рисуем карту
        for row in self.tiles:
            for tile in row:
                tile.draw()

        # Выделение выбранной тайлы
        if self.selected_tile:
            pygame.draw.rect(screen, COLOR_YELLOW, 
                             (self.selected_tile.x * TILE_SIZE, self.selected_tile.y * TILE_SIZE, TILE_SIZE, TILE_SIZE), 3)

        # UI
        ui_y = 10
        text = font.render(f"Ваше королевство: {len(self.player.tiles)} тайлов | Ресурсы: {self.player.resources}", True, COLOR_GREEN)
        screen.blit(text, (10, ui_y))
        ui_y += 25

        text = font.render(f"Королевство Красных: {len(self.enemy1.tiles)} тайлов", True, COLOR_RED)
        screen.blit(text, (10, ui_y))
        ui_y += 20

        text = font.render(f"Королевство Синих: {len(self.enemy2.tiles)} тайлов", True, COLOR_BLUE)
        screen.blit(text, (10, ui_y))
        ui_y += 20

        if self.winner:
            win_text = font.render(f"🏆 ПОБЕДИТЕЛЬ: {self.winner.upper()}!", True, COLOR_YELLOW)
            screen.blit(win_text, (WIDTH//2 - win_text.get_width()//2, HEIGHT//2))

        # Инструкции
        if self.game_state == "select":
            instr = font_small.render("🖱️ Кликните на свою тайлу с армией > 1, чтобы выбрать", True, COLOR_WHITE)
            screen.blit(instr, (10, HEIGHT - 30))
        elif self.game_state == "move":
            instr = font_small.render("🖱️ Кликните на соседнюю тайлу (не вода/горы) для перемещения", True, COLOR_WHITE)
            screen.blit(instr, (10, HEIGHT - 30))

        pygame.display.flip()

def main():
    game = Game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    game.handle_click(event.pos)

        game.update()
        game.draw()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

# Запуск только при прямом запуске
if __name__ == "__main__":
    main()
