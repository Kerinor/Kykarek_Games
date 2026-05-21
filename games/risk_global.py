# games/risk_global.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1600, 900
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 200)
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
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 100)
PINK = (255, 192, 203)
LIME = (50, 205, 50)
TEAL = (0, 128, 128)
NAVY = (0, 0, 128)
MAROON = (128, 0, 0)
OLIVE = (128, 128, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RISK: GLOBAL DOMINATION - Захвати мир!")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 20)
big_font = pygame.font.SysFont("Arial", 32)
title_font = pygame.font.SysFont("Arial", 44)
small_font = pygame.font.SysFont("Arial", 14)

# === КОНТИНЕНТЫ ===
CONTINENTS = {
    "north_america": {"name": "Северная Америка", "bonus": 5, "color": (100, 150, 200), "territories": []},
    "south_america": {"name": "Южная Америка", "bonus": 3, "color": (150, 200, 100), "territories": []},
    "europe": {"name": "Европа", "bonus": 7, "color": (200, 100, 150), "territories": []},
    "asia": {"name": "Азия", "bonus": 9, "color": (100, 200, 150), "territories": []},
    "africa": {"name": "Африка", "bonus": 5, "color": (200, 150, 100), "territories": []},
    "australia": {"name": "Австралия", "bonus": 3, "color": (150, 100, 200), "territories": []}
}

# === ТЕРРИТОРИИ ===
class Territory:
    def __init__(self, id, name, continent, x, y, neighbors):
        self.id = id
        self.name = name
        self.continent = continent
        self.x = x
        self.y = y
        self.owner = None
        self.armies = 1
        self.neighbors = neighbors
        self.selected = False
        
    def add_armies(self, amount):
        self.armies += amount
        
    def remove_armies(self, amount):
        self.armies -= amount
        if self.armies <= 0:
            self.armies = 0
            return True
        return False
        
    def draw(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Цвет территории
        if self.owner == "player":
            color = BLUE
        elif self.owner == "enemy1":
            color = RED
        elif self.owner == "enemy2":
            color = GREEN
        elif self.owner == "enemy3":
            color = ORANGE
        else:
            color = GRAY
            
        # Круг территории
        radius = 25
        if self.selected:
            pygame.draw.circle(screen, GOLD, (int(screen_x), int(screen_y)), radius + 3, 3)
        pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), radius)
        pygame.draw.circle(screen, BLACK, (int(screen_x), int(screen_y)), radius, 2)
        
        # Название
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x - 20, screen_y - 8))
        
        # Количество армий
        army_text = big_font.render(str(self.armies), True, WHITE)
        screen.blit(army_text, (screen_x - 10, screen_y + 10))
        
        # Иконка игрока
        if self.owner:
            owner_icon = small_font.render(self.owner[0].upper(), True, WHITE)
            screen.blit(owner_icon, (screen_x - 5, screen_y - 15))

# === КАРТА МИРА ===
class WorldMap:
    def __init__(self):
        self.territories = []
        self.create_territories()
        
    def create_territories(self):
        # Северная Америка
        self.territories.append(Territory(0, "Аляска", "north_america", 200, 200, [1, 4]))
        self.territories.append(Territory(1, "Северо-Запад", "north_america", 320, 180, [0, 2, 4]))
        self.territories.append(Territory(2, "Гренландия", "north_america", 500, 150, [1, 3, 6]))
        self.territories.append(Territory(3, "Квебек", "north_america", 450, 250, [2, 4, 5]))
        self.territories.append(Territory(4, "Запад США", "north_america", 300, 280, [0, 1, 3, 5]))
        self.territories.append(Territory(5, "Восток США", "north_america", 400, 300, [3, 4, 6]))
        self.territories.append(Territory(6, "Центр Америка", "north_america", 380, 360, [2, 5, 7]))
        
        # Южная Америка
        self.territories.append(Territory(7, "Венесуэла", "south_america", 400, 420, [6, 8, 9]))
        self.territories.append(Territory(8, "Перу", "south_america", 380, 500, [7, 9, 10]))
        self.territories.append(Territory(9, "Бразилия", "south_america", 450, 480, [7, 8, 10]))
        self.territories.append(Territory(10, "Аргентина", "south_america", 400, 580, [8, 9]))
        
        # Европа
        self.territories.append(Territory(11, "Исландия", "europe", 600, 180, [2, 12]))
        self.territories.append(Territory(12, "Скандинавия", "europe", 680, 200, [11, 13, 14]))
        self.territories.append(Territory(13, "Великобритания", "europe", 620, 260, [12, 14, 15]))
        self.territories.append(Territory(14, "Северная Европа", "europe", 720, 250, [12, 13, 15, 16]))
        self.territories.append(Territory(15, "Западная Европа", "europe", 660, 320, [13, 14, 16, 17]))
        self.territories.append(Territory(16, "Южная Европа", "europe", 750, 310, [14, 15, 17, 18]))
        self.territories.append(Territory(17, "Украина", "europe", 820, 280, [15, 16, 18, 19]))
        self.territories.append(Territory(18, "Балканы", "europe", 800, 340, [16, 17, 19]))
        
        # Африка
        self.territories.append(Territory(19, "Северная Африка", "africa", 750, 420, [16, 17, 18, 20, 21]))
        self.territories.append(Territory(20, "Египет", "africa", 800, 400, [19, 21, 22]))
        self.territories.append(Territory(21, "Западная Африка", "africa", 700, 480, [19, 20, 22, 23]))
        self.territories.append(Territory(22, "Восточная Африка", "africa", 820, 480, [20, 21, 23, 24]))
        self.territories.append(Territory(23, "Центр Африка", "africa", 760, 520, [21, 22, 24]))
        self.territories.append(Territory(24, "Южная Африка", "africa", 780, 600, [22, 23]))
        
        # Азия
        self.territories.append(Territory(25, "Урал", "asia", 900, 280, [17, 26, 27]))
        self.territories.append(Territory(26, "Сибирь", "asia", 980, 250, [25, 27, 28]))
        self.territories.append(Territory(27, "Средняя Азия", "asia", 950, 330, [25, 26, 28, 29]))
        self.territories.append(Territory(28, "Дальний Восток", "asia", 1080, 280, [26, 27, 29, 30]))
        self.territories.append(Territory(29, "Афганистан", "asia", 900, 380, [27, 28, 30, 31]))
        self.territories.append(Territory(30, "Китай", "asia", 1050, 350, [28, 29, 31, 32]))
        self.territories.append(Territory(31, "Индия", "asia", 980, 430, [29, 30, 32, 33]))
        self.territories.append(Territory(32, "Япония", "asia", 1150, 320, [30, 31]))
        self.territories.append(Territory(33, "Ближний Восток", "asia", 880, 420, [19, 20, 31, 34]))
        self.territories.append(Territory(34, "Юго-Восток Азия", "asia", 1100, 450, [31, 33, 35]))
        self.territories.append(Territory(35, "Индонезия", "asia", 1150, 520, [34, 36]))
        
        # Австралия
        self.territories.append(Territory(36, "Новая Гвинея", "australia", 1200, 550, [35, 37]))
        self.territories.append(Territory(37, "Австралия", "australia", 1250, 600, [36, 38]))
        self.territories.append(Territory(38, "Западная Австралия", "australia", 1180, 630, [37, 39]))
        self.territories.append(Territory(39, "Восточная Австралия", "australia", 1300, 620, [37, 38]))
        
        # Заполняем континенты
        for territory in self.territories:
            CONTINENTS[territory.continent]["territories"].append(territory)
            
    def get_territory_by_id(self, id):
        for t in self.territories:
            if t.id == id:
                return t
        return None

# === ИГРОК ===
class Player:
    def __init__(self, name, color, ai=False):
        self.name = name
        self.color = color
        self.ai = ai
        self.territories = []
        self.armies_to_place = 0
        self.cards = []
        
    def add_territory(self, territory):
        self.territories.append(territory)
        territory.owner = self.name
        
    def remove_territory(self, territory):
        if territory in self.territories:
            self.territories.remove(territory)
        territory.owner = None
        
    def get_continent_bonus(self):
        bonus = 0
        for continent_name, continent in CONTINENTS.items():
            owned = all(t.owner == self.name for t in continent["territories"])
            if owned:
                bonus += continent["bonus"]
        return bonus
        
    def calculate_reinforcements(self):
        total = len(self.territories) // 3
        total += self.get_continent_bonus()
        return max(3, total)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.selected_territory = None
        self.message = ""
        self.message_timer = 0
        self.phase = "reinforce"  # reinforce, attack, move
        self.dice_result = []
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, world_map, current_player, game_over=False, winner=None):
        # Океан
        pygame.draw.rect(screen, LIGHT_BLUE, (0, 0, WIDTH, HEIGHT))
        
        # Карта мира (контуры)
        for territory in world_map.territories:
            territory.draw()
            
        # Соединения между территориями
        for territory in world_map.territories:
            for neighbor_id in territory.neighbors:
                neighbor = world_map.get_territory_by_id(neighbor_id)
                pygame.draw.line(screen, GRAY, (territory.x, territory.y), (neighbor.x, neighbor.y), 1)
                
        # Верхняя панель
        pygame.draw.rect(screen, (30, 30, 30), (0, 0, WIDTH, 80))
        pygame.draw.rect(screen, GOLD, (0, 0, WIDTH, 2))
        
        # Информация
        turn_text = big_font.render(f"ХОД: {current_player.name.upper()}", True, YELLOW)
        screen.blit(turn_text, (20, 15))
        
        phase_text = font.render(f"Фаза: {self.phase.upper()}", True, CYAN)
        screen.blit(phase_text, (20, 55))
        
        armies_text = font.render(f"Армий для размещения: {current_player.armies_to_place}", True, GREEN)
        screen.blit(armies_text, (WIDTH - 300, 15))
        
        territories_text = font.render(f"Территорий: {len(current_player.territories)}", True, WHITE)
        screen.blit(territories_text, (WIDTH - 300, 55))
        
        # Статистика игроков
        stats_y = HEIGHT - 150
        pygame.draw.rect(screen, (30, 30, 30), (0, stats_y, WIDTH, 150))
        pygame.draw.rect(screen, GOLD, (0, stats_y, WIDTH, 2))
        
        players = [
            ("Игрок", BLUE, len(player.territories)),
            ("Красный", RED, 0),
            ("Зеленый", GREEN, 0),
            ("Оранжевый", ORANGE, 0)
        ]
        
        for i, (name, color, count) in enumerate(players):
            x = 50 + i * 350
            pygame.draw.rect(screen, color, (x, stats_y + 20, 30, 30))
            name_text = small_font.render(name, True, WHITE)
            screen.blit(name_text, (x + 40, stats_y + 25))
            count_text = small_font.render(f"Территорий: {count}", True, GRAY)
            screen.blit(count_text, (x + 40, stats_y + 45))
            
        # Инструкция
        controls = small_font.render("ЛКМ - выбрать территорию | ПРОБЕЛ - закончить фазу | R - разместить армии | A - атаковать", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 30))
        
        # Сообщение
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 70))
            self.message_timer -= 1
            
        # Экран победы
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if winner:
                win_text = title_font.render(f"{winner.name.upper()} ПОБЕДИЛ!", True, GOLD)
                screen.blit(win_text, (WIDTH//2 - win_text.get_width()//2, HEIGHT//2 - 50))
                
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    # Создание карты
    world_map = WorldMap()
    
    # Создание игроков
    player = Player("Игрок", BLUE, ai=False)
    enemies = [
        Player("Красный", RED, ai=True),
        Player("Зеленый", GREEN, ai=True),
        Player("Оранжевый", ORANGE, ai=True)
    ]
    
    # Начальное распределение территорий
    territories = world_map.territories.copy()
    random.shuffle(territories)
    
    for i, territory in enumerate(territories):
        if i % 4 == 0:
            player.add_territory(territory)
        elif i % 4 == 1:
            enemies[0].add_territory(territory)
        elif i % 4 == 2:
            enemies[1].add_territory(territory)
        else:
            enemies[2].add_territory(territory)
        territory.armies = 1
        
    # Начальные подкрепления
    for p in [player] + enemies:
        p.armies_to_place = p.calculate_reinforcements()
        
    ui = UI()
    current_player = player
    current_player_index = 0
    all_players = [player] + enemies
    
    running = True
    game_over = False
    winner = None
    
    while running:
        dt = clock_tick.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_r and ui.phase == "reinforce":
                    if current_player.armies_to_place > 0 and ui.selected_territory:
                        ui.selected_territory.armies += 1
                        current_player.armies_to_place -= 1
                        ui.show_message(f"+1 армия в {ui.selected_territory.name}", GREEN)
                        
                elif event.key == pygame.K_a and ui.phase == "attack":
                    if ui.selected_territory and ui.selected_territory.owner == current_player.name:
                        ui.phase = "attack_select"
                        ui.show_message("Выберите территорию для атаки", YELLOW)
                        
                elif event.key == pygame.K_SPACE:
                    if ui.phase == "reinforce" and current_player.armies_to_place == 0:
                        ui.phase = "attack"
                        ui.show_message("Фаза атаки", CYAN)
                    elif ui.phase == "attack":
                        ui.phase = "move"
                        ui.show_message("Фаза перемещения", CYAN)
                    elif ui.phase == "move":
                        # Следующий игрок
                        current_player_index = (current_player_index + 1) % len(all_players)
                        current_player = all_players[current_player_index]
                        current_player.armies_to_place = current_player.calculate_reinforcements()
                        ui.phase = "reinforce"
                        ui.selected_territory = None
                        ui.show_message(f"Ход {current_player.name}", YELLOW)
                        
                elif event.key == pygame.K_r and game_over:
                    main()
                    return
                elif event.key == pygame.K_ESCAPE and game_over:
                    running = False
                    
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                for territory in world_map.territories:
                    if math.hypot(mouse_x - territory.x, mouse_y - territory.y) < 25:
                        for t in world_map.territories:
                            t.selected = False
                        territory.selected = True
                        ui.selected_territory = territory
                        ui.show_message(f"Выбрана {territory.name}", WHITE)
                        
                        if ui.phase == "attack_select" and ui.selected_territory:
                            if territory in [world_map.get_territory_by_id(n) for n in ui.selected_territory.neighbors]:
                                if territory.owner != current_player.name:
                                    # Симуляция битвы
                                    attacker_armies = ui.selected_territory.armies
                                    defender_armies = territory.armies
                                    
                                    while attacker_armies > 0 and defender_armies > 0:
                                        attack_roll = random.randint(1, 6) + random.randint(1, 6)
                                        defend_roll = random.randint(1, 6)
                                        
                                        if attack_roll > defend_roll:
                                            defender_armies -= 1
                                        else:
                                            attacker_armies -= 1
                                            
                                    if attacker_armies > 0:
                                        # Победа атакующего
                                        current_player.remove_territory(ui.selected_territory)
                                        current_player.add_territory(territory)
                                        territory.owner = current_player.name
                                        territory.armies = attacker_armies
                                        ui.selected_territory.armies = 1
                                        ui.show_message(f"Захвачена {territory.name}!", GREEN)
                                    else:
                                        ui.show_message(f"Атака провалена!", RED)
                                        
                                    ui.phase = "attack"
                                    ui.selected_territory = None
                                    for t in world_map.territories:
                                        t.selected = False
                                        
        # AI ход
        if current_player.ai and not game_over:
            pygame.time.wait(500)
            
            # Размещение армий
            while current_player.armies_to_place > 0 and current_player.territories:
                territory = random.choice(current_player.territories)
                territory.armies += 1
                current_player.armies_to_place -= 1
                
            # Атака
            for territory in current_player.territories:
                for neighbor_id in territory.neighbors:
                    neighbor = world_map.get_territory_by_id(neighbor_id)
                    if neighbor.owner != current_player.name and territory.armies > 1:
                        # Симуляция битвы
                        attacker_armies = territory.armies
                        defender_armies = neighbor.armies
                        
                        while attacker_armies > 0 and defender_armies > 0:
                            attack_roll = random.randint(1, 6) + random.randint(1, 6)
                            defend_roll = random.randint(1, 6)
                            
                            if attack_roll > defend_roll:
                                defender_armies -= 1
                            else:
                                attacker_armies -= 1
                                
                        if attacker_armies > 0:
                            current_player.remove_territory(territory)
                            current_player.add_territory(neighbor)
                            neighbor.owner = current_player.name
                            neighbor.armies = attacker_armies
                            territory.armies = 1
                        break
                        
            # Конец хода
            current_player_index = (current_player_index + 1) % len(all_players)
            current_player = all_players[current_player_index]
            current_player.armies_to_place = current_player.calculate_reinforcements()
            
        # Проверка победы
        for p in all_players:
            if len(p.territories) == len(world_map.territories):
                game_over = True
                winner = p
                break
                
        # Отрисовка
        ui.draw(player, world_map, current_player, game_over, winner)
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()