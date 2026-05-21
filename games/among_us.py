# games/among_us.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
TILE_SIZE = 40
MAP_WIDTH = 25
MAP_HEIGHT = 20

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
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (200, 200, 200)
PINK = (255, 192, 203)
LIME = (50, 205, 50)
DARK_RED = (150, 0, 0)
DARK_BLUE = (0, 0, 100)
LIGHT_BLUE = (173, 216, 230)
GOLD = (255, 215, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AMONG US - Космический предатель")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ИГРОК (АСТРОНАВТ) ===
class Player:
    def __init__(self, x, y, color, name, is_impostor=False):
        self.x = x
        self.y = y
        self.color = color
        self.name = name
        self.is_impostor = is_impostor
        self.width = 30
        self.height = 30
        self.speed = 4
        self.tasks_completed = 0
        self.visible = True
        self.kill_cooldown = 0
        self.report_cooldown = 0
        
    def move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = max(30, min(WIDTH - 30, self.x))
        self.y = max(30, min(HEIGHT - 30, self.y))
        
    def update(self):
        if self.kill_cooldown > 0:
            self.kill_cooldown -= 1
        if self.report_cooldown > 0:
            self.report_cooldown -= 1
            
    def kill(self, target):
        if self.is_impostor and self.kill_cooldown == 0:
            self.kill_cooldown = 120
            return True
        return False
        
    def report(self):
        if self.report_cooldown == 0:
            self.report_cooldown = 60
            return True
        return False
        
    def draw(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Тело
        pygame.draw.ellipse(screen, self.color, (screen_x - 15, screen_y - 20, 30, 40))
        # Шлем
        pygame.draw.circle(screen, LIGHT_GRAY, (screen_x, screen_y - 25), 12)
        pygame.draw.circle(screen, WHITE, (screen_x, screen_y - 27), 6)
        # Стекло шлема
        pygame.draw.circle(screen, CYAN, (screen_x - 3, screen_y - 29), 3)
        pygame.draw.circle(screen, CYAN, (screen_x + 3, screen_y - 29), 3)
        # Рюкзак
        pygame.draw.rect(screen, self.color, (screen_x + 8, screen_y - 15, 10, 20))
        # Имя
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x - 15, screen_y - 45))
        
        # Полоска здоровья (только для предателей)
        if self.is_impostor and self.kill_cooldown > 0:
            bar_width = 30
            cooldown_ratio = self.kill_cooldown / 120
            pygame.draw.rect(screen, RED, (screen_x - 15, screen_y - 38, bar_width, 4))
            pygame.draw.rect(screen, GREEN, (screen_x - 15, screen_y - 38, bar_width * (1 - cooldown_ratio), 4))

# === ЗАДАНИЕ ===
class Task:
    def __init__(self, x, y, task_type, room):
        self.x = x
        self.y = y
        self.type = task_type
        self.room = room
        self.completed = False
        self.progress = 0
        
        tasks_data = {
            "swipe_card": {"name": "Провести картой", "icon": "💳", "duration": 30},
            "download": {"name": "Загрузить данные", "icon": "📥", "duration": 40},
            "upload": {"name": "Выгрузить данные", "icon": "📤", "duration": 40},
            "fix_wiring": {"name": "Починить проводку", "icon": "🔧", "duration": 50},
            "empty_garbage": {"name": "Выбросить мусор", "icon": "🗑️", "duration": 30},
            "water_plants": {"name": "Полить растения", "icon": "💧", "duration": 30},
        }
        
        data = tasks_data.get(task_type, tasks_data["swipe_card"])
        self.name = data["name"]
        self.icon = data["icon"]
        self.duration = data["duration"]
        
    def interact(self):
        if not self.completed:
            self.progress += 1
            if self.progress >= self.duration:
                self.completed = True
                return True
        return False
        
    def draw(self, camera_x=0, camera_y=0):
        if self.completed:
            return
            
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.circle(screen, YELLOW, (int(screen_x), int(screen_y)), 15)
        pygame.draw.circle(screen, BLACK, (int(screen_x), int(screen_y)), 15, 2)
        
        icon_text = font.render(self.icon, True, WHITE)
        screen.blit(icon_text, (screen_x - 10, screen_y - 12))
        
        if self.progress > 0:
            bar_width = 30
            progress_ratio = self.progress / self.duration
            pygame.draw.rect(screen, RED, (screen_x - 15, screen_y - 20, bar_width, 4))
            pygame.draw.rect(screen, GREEN, (screen_x - 15, screen_y - 20, bar_width * progress_ratio, 4))

# === КОМНАТЫ ===
class Room:
    def __init__(self, name, x, y, width, height, color):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.tasks = []
        
    def contains(self, px, py):
        return (self.x < px < self.x + self.width and 
                self.y < py < self.y + self.height)
                
    def draw(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        pygame.draw.rect(screen, self.color, (screen_x, screen_y, self.width, self.height))
        pygame.draw.rect(screen, BLACK, (screen_x, screen_y, self.width, self.height), 2)
        
        name_text = small_font.render(self.name, True, WHITE)
        screen.blit(name_text, (screen_x + 10, screen_y + 5))

# === КАРТА ===
class Map:
    def __init__(self):
        self.rooms = []
        self.tasks = []
        self.create_map()
        
    def create_map(self):
        # Комнаты
        self.rooms.append(Room("Кафетерий", 100, 200, 250, 200, (100, 100, 150)))
        self.rooms.append(Room("Медицинский", 400, 150, 180, 150, (150, 100, 100)))
        self.rooms.append(Room("Электрика", 650, 200, 180, 150, (100, 150, 100)))
        self.rooms.append(Room("Оружейная", 900, 150, 180, 150, (150, 150, 100)))
        self.rooms.append(Room("Ядерный реактор", 650, 400, 200, 180, (100, 100, 150)))
        self.rooms.append(Room("Системы жизнеобеспечения", 100, 450, 200, 180, (150, 100, 150)))
        self.rooms.append(Room("Управление", 400, 450, 250, 180, (100, 150, 150)))
        
        # Задания
        tasks_config = [
            ("swipe_card", "Кафетерий"), ("download", "Кафетерий"),
            ("fix_wiring", "Медицинский"), ("upload", "Медицинский"),
            ("empty_garbage", "Электрика"), ("water_plants", "Электрика"),
            ("fix_wiring", "Оружейная"), ("download", "Оружейная"),
            ("swipe_card", "Ядерный реактор"), ("upload", "Ядерный реактор"),
            ("empty_garbage", "Системы жизнеобеспечения"), ("water_plants", "Системы жизнеобеспечения"),
            ("fix_wiring", "Управление"), ("download", "Управление"),
        ]
        
        for task_type, room_name in tasks_config:
            for room in self.rooms:
                if room.name == room_name:
                    x = room.x + random.randint(30, room.width - 30)
                    y = room.y + random.randint(30, room.height - 30)
                    self.tasks.append(Task(x, y, task_type, room_name))
                    room.tasks.append(self.tasks[-1])
                    break
                    
    def get_room_at(self, x, y):
        for room in self.rooms:
            if room.contains(x, y):
                return room
        return None
        
    def draw(self, camera_x=0, camera_y=0):
        for room in self.rooms:
            room.draw(camera_x, camera_y)
        for task in self.tasks:
            task.draw(camera_x, camera_y)

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.show_tasks = False
        self.show_meeting = False
        self.votes = {}
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def draw(self, player, map, camera_x, camera_y, players, tasks_completed, total_tasks):
        # Верхняя панель
        pygame.draw.rect(screen, (30, 30, 30), (0, 0, WIDTH, 60))
        
        tasks_text = font.render(f"📋 Задачи: {tasks_completed}/{total_tasks}", True, WHITE)
        screen.blit(tasks_text, (20, 15))
        
        if player.is_impostor:
            impostor_text = font.render("⚠️ ВЫ - ПРЕДАТЕЛЬ! Убейте всех! ⚠️", True, RED)
            screen.blit(impostor_text, (WIDTH//2 - 200, 20))
            
        # Панель способностей
        ability_y = HEIGHT - 80
        pygame.draw.rect(screen, (30, 30, 30), (0, ability_y, WIDTH, 80))
        
        buttons = [
            ("ТАБ - Задания", 20),
            ("ПРОБЕЛ - Взаимодействие", 250),
            ("К - Убить (предатель)", 480),
            ("R - Срочное собрание", 750),
        ]
        
        for text, x in buttons:
            btn_text = small_font.render(text, True, YELLOW)
            screen.blit(btn_text, (x, ability_y + 25))
            
        # Мини-карта
        minimap_size = 200
        minimap_x = WIDTH - minimap_size - 10
        minimap_y = 70
        pygame.draw.rect(screen, (20, 20, 20), (minimap_x, minimap_y, minimap_size, minimap_size))
        pygame.draw.rect(screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
        
        scale = minimap_size / 1000
        for room in map.rooms:
            map_x = minimap_x + (room.x + room.width//2) * scale
            map_y = minimap_y + (room.y + room.height//2) * scale
            pygame.draw.circle(screen, room.color, (int(map_x), int(map_y)), 5)
            
        map_x = minimap_x + player.x * scale
        map_y = minimap_y + player.y * scale
        pygame.draw.circle(screen, player.color, (int(map_x), int(map_y)), 4)
        pygame.draw.circle(screen, WHITE, (int(map_x), int(map_y)), 4, 1)
        
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 100))
            self.message_timer -= 1
            
        if self.show_tasks:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            tasks_title = big_font.render("СПИСОК ЗАДАНИЙ", True, WHITE)
            screen.blit(tasks_title, (WIDTH//2 - tasks_title.get_width()//2, 50))
            
            y_offset = 120
            for i, task in enumerate(map.tasks):
                color = GREEN if task.completed else GRAY
                status = "✅" if task.completed else "❌"
                task_text = font.render(f"{status} {task.name} - {task.room}", True, color)
                screen.blit(task_text, (100, y_offset + i * 40))
                
            close_text = small_font.render("Нажмите TAB для закрытия", True, GRAY)
            screen.blit(close_text, (WIDTH//2 - close_text.get_width()//2, HEIGHT - 50))
            
        if self.show_meeting:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            meeting_title = big_font.render("СРОЧНОЕ СОБРАНИЕ", True, RED)
            screen.blit(meeting_title, (WIDTH//2 - meeting_title.get_width()//2, 50))
            
            y_offset = 150
            for i, p in enumerate(players):
                if p != player and p.visible:
                    color = GREEN if p.name in self.votes else WHITE
                    vote_text = font.render(f"{i+1}. {p.name}", True, color)
                    screen.blit(vote_text, (100, y_offset + i * 50))
                    
            vote_inst = small_font.render("Нажмите номер игрока для голосования", True, YELLOW)
            screen.blit(vote_inst, (WIDTH//2 - vote_inst.get_width()//2, HEIGHT - 100))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player = Player(WIDTH//2, HEIGHT//2, BLUE, "Вы", False)
    bots = []
    
    bot_names = ["Красный", "Зеленый", "Желтый", "Фиолетовый", "Оранжевый", "Розовый"]
    bot_colors = [RED, GREEN, YELLOW, PURPLE, ORANGE, PINK]
    
    impostor_index = random.randint(0, len(bot_names) - 1)
    
    for i, (name, color) in enumerate(zip(bot_names, bot_colors)):
        x = random.randint(200, WIDTH - 200)
        y = random.randint(200, HEIGHT - 200)
        is_imp = (i == impostor_index)
        bots.append(Player(x, y, color, name, is_imp))
        
    world_map = Map()
    ui = UI()
    
    camera_x = 0
    camera_y = 0
    game_over = False
    winner = None
    
    all_players = [player] + bots
    
    running = True
    
    while running:
        dt = clock_tick.tick(FPS)
        
        screen.fill(DARK_BLUE)
        for _ in range(50):
            star_x = random.randint(0, WIDTH)
            star_y = random.randint(0, HEIGHT)
            pygame.draw.circle(screen, WHITE, (star_x, star_y), 1)
            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_TAB:
                    ui.show_tasks = not ui.show_tasks
                elif event.key == pygame.K_SPACE:
                    current_room = world_map.get_room_at(player.x, player.y)
                    if current_room:
                        for task in current_room.tasks:
                            if not task.completed:
                                if task.interact():
                                    player.tasks_completed += 1
                                    ui.show_message(f"Задание выполнено: {task.name}", GREEN)
                                break
                elif event.key == pygame.K_k and player.is_impostor:
                    for bot in bots:
                        if bot.visible and abs(player.x - bot.x) < 50 and abs(player.y - bot.y) < 50:
                            if player.kill(bot):
                                bot.visible = False
                                ui.show_message(f"Вы убили {bot.name}!", RED)
                            break
                elif event.key == pygame.K_r:
                    if not ui.show_meeting:
                        ui.show_meeting = True
                        ui.votes = {}
                        ui.show_message("СРОЧНОЕ СОБРАНИЕ!", RED)
                        
        if not game_over:
            keys = pygame.key.get_pressed()
            dx = dy = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx = 1
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy = -1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy = 1
            if dx != 0 or dy != 0:
                player.move(dx, dy)
                
            player.update()
            
            for bot in bots:
                if bot.visible:
                    if random.randint(1, 60) == 1:
                        direction = random.choice([(-1,0), (1,0), (0,-1), (0,1)])
                        bot.move(direction[0], direction[1])
                    if bot.is_impostor and bot.kill_cooldown == 0:
                        if abs(bot.x - player.x) < 50 and abs(bot.y - player.y) < 50:
                            if bot.kill(player):
                                player.visible = False
                                ui.show_message(f"Вас убил {bot.name}! Игра окончена!", RED)
                                game_over = True
                                winner = "Предатели победили!"
                    bot.update()
                    
            total_tasks = len(world_map.tasks)
            completed_tasks = sum(1 for t in world_map.tasks if t.completed)
            
            if completed_tasks >= total_tasks:
                game_over = True
                winner = "Команда победила! Все задания выполнены!"
                
            alive_crew = sum(1 for p in all_players if p.visible and not p.is_impostor)
            impostors_alive = sum(1 for p in all_players if p.is_impostor and p.visible)
            if alive_crew <= impostors_alive:
                game_over = True
                winner = "Предатели победили!"
                
        camera_x = player.x - WIDTH//2
        camera_y = player.y - HEIGHT//2
        camera_x = max(0, min(camera_x, 1000))
        camera_y = max(0, min(camera_y, 800))
        
        world_map.draw(camera_x, camera_y)
        
        for p in all_players:
            if p.visible:
                p.draw(camera_x, camera_y)
                
        completed_tasks = sum(1 for t in world_map.tasks if t.completed)
        total_tasks = len(world_map.tasks)
        ui.draw(player, world_map, camera_x, camera_y, all_players, completed_tasks, total_tasks)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if winner:
                game_over_text = title_font.render(winner, True, GOLD)
                screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 80))
                
            score_text = font.render(f"Заданий выполнено: {completed_tasks}/{total_tasks}", True, WHITE)
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
            
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 80))
            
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