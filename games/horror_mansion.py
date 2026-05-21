# games/horror_mansion.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
FOV = 90
HALF_WIDTH = WIDTH // 2
HALF_HEIGHT = HEIGHT // 2

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (150, 0, 0)
BLOOD_RED = (100, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 100, 0)
BLUE = (50, 100, 255)
DARK_BLUE = (0, 0, 100)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ПРОКЛЯТЫЙ ОСОБНЯК - Хоррор игра")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)

# === ЗВУКИ (заглушка) ===
try:
    pygame.mixer.init()
    footstep_sound = pygame.mixer.Sound("assets/footstep.wav")
    scream_sound = pygame.mixer.Sound("assets/scream.wav")
    heartbeat_sound = pygame.mixer.Sound("assets/heartbeat.wav")
    door_sound = pygame.mixer.Sound("assets/door.wav")
except:
    class DummySound:
        def play(self): pass
    footstep_sound = scream_sound = heartbeat_sound = door_sound = DummySound()

# === ВРАГ (ПРИЗРАК) ===
class Ghost:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.health = 3
        self.speed = 1.5
        self.size = 40
        self.visible = False
        self.appear_timer = random.randint(60, 180)
        self.attack_cooldown = 0
        
    def update(self, player_x, player_z):
        if self.appear_timer > 0:
            self.appear_timer -= 1
        else:
            self.visible = True
            dx = player_x - self.x
            dz = player_z - self.z
            dist = math.hypot(dx, dz)
            if dist > 0:
                self.x += self.speed * dx / dist
                self.z += self.speed * dz / dist
                
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            
    def attack(self):
        if self.attack_cooldown == 0 and self.visible:
            self.attack_cooldown = 60
            return True
        return False
        
    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.visible = False
            self.appear_timer = random.randint(180, 300)
            self.health = 3
            return True
        return False
        
    def draw(self, screen, angle_to_player, distance, flashlight_intensity):
        if not self.visible or distance < 0.1:
            return
            
        scale = min(1.0, 500 / distance) / 1.5
        size = int(self.size * scale)
        
        if size < 10:
            return
            
        screen_x = HALF_WIDTH + math.tan(math.radians(angle_to_player)) * 300
        
        if 0 < screen_x < WIDTH:
            alpha = min(255, int(200 * (1 - distance / 300) * flashlight_intensity))
            ghost_surface = pygame.Surface((size, size), pygame.SRCALPHA)
            
            pygame.draw.circle(ghost_surface, (255, 255, 255, alpha), (size//2, size//2), size//2)
            pygame.draw.circle(ghost_surface, (0, 0, 0, alpha), (size//3, size//3), size//6)
            pygame.draw.circle(ghost_surface, (0, 0, 0, alpha), (2*size//3, size//3), size//6)
            pygame.draw.ellipse(ghost_surface, (100, 0, 0, alpha), (size//3, size//2, size//3, size//6))
            
            screen.blit(ghost_surface, (screen_x - size//2, HALF_HEIGHT - size//2))

# === ПРЕДМЕТЫ ===
class Item:
    def __init__(self, x, z, item_type):
        self.x = x
        self.z = z
        self.type = item_type
        self.collected = False
        
        if item_type == "key":
            self.color = YELLOW
            self.size = 15
            self.value = 1
        elif item_type == "medkit":
            self.color = RED
            self.size = 15
            self.value = 30
        elif item_type == "flashlight":
            self.color = CYAN
            self.size = 15
            self.value = 50
        elif item_type == "note":
            self.color = BROWN
            self.size = 15
            self.value = 0
            
    def draw(self, screen, angle_to_player, distance):
        if self.collected or distance < 0.1:
            return
            
        scale = min(1.0, 400 / distance) / 2
        size = int(self.size * scale)
        
        if size < 5:
            return
            
        screen_x = HALF_WIDTH + math.tan(math.radians(angle_to_player)) * 200
        screen_y = HALF_HEIGHT - size//2
        
        if 0 < screen_x < WIDTH:
            pygame.draw.rect(screen, self.color, (screen_x - size//2, screen_y - size//2, size, size))
            if self.type == "key":
                pygame.draw.circle(screen, GOLD, (screen_x, screen_y), size//3)
            elif self.type == "medkit":
                pygame.draw.line(screen, WHITE, (screen_x, screen_y - size//3), (screen_x, screen_y + size//3), 3)
                pygame.draw.line(screen, WHITE, (screen_x - size//3, screen_y), (screen_x + size//3, screen_y), 3)

# === КОМНАТЫ ===
class Room:
    def __init__(self, x, z, width, height):
        self.x = x
        self.z = z
        self.width = width
        self.height = height
        self.visited = False
        self.items = []
        self.ghost = None
        
    def contains(self, px, pz):
        return (self.x < px < self.x + self.width and 
                self.z < pz < self.z + self.height)

# === ИГРОК ===
class Player:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.angle = 0
        self.health = 100
        self.max_health = 100
        self.sanity = 100
        self.max_sanity = 100
        self.keys = 0
        self.flashlight_battery = 100
        self.flashlight_on = True
        self.notes = []
        self.invincible_timer = 0
        self.footstep_timer = 0
        
    def move_forward(self):
        self.x += math.cos(math.radians(self.angle)) * 4
        self.z += math.sin(math.radians(self.angle)) * 4
        
    def move_backward(self):
        self.x -= math.cos(math.radians(self.angle)) * 3
        self.z -= math.sin(math.radians(self.angle)) * 3
        
    def strafe_left(self):
        self.x += math.cos(math.radians(self.angle + 90)) * 3
        self.z += math.sin(math.radians(self.angle + 90)) * 3
        
    def strafe_right(self):
        self.x += math.cos(math.radians(self.angle - 90)) * 3
        self.z += math.sin(math.radians(self.angle - 90)) * 3
        
    def rotate(self, delta):
        self.angle += delta
        
    def take_damage(self, damage):
        if self.invincible_timer <= 0:
            self.health -= damage
            self.sanity -= damage // 2
            self.invincible_timer = 60
            scream_sound.play()
            return self.health <= 0
        return False
        
    def update(self):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            
        if self.flashlight_on and self.flashlight_battery > 0:
            self.flashlight_battery -= 0.2
        elif self.flashlight_on and self.flashlight_battery <= 0:
            self.flashlight_on = False
            
        if self.flashlight_on:
            self.sanity = min(self.max_sanity, self.sanity + 0.2)
        else:
            self.sanity = max(0, self.sanity - 0.3)
            
    def get_flashlight_intensity(self):
        if self.flashlight_on and self.flashlight_battery > 0:
            return min(1.0, self.flashlight_battery / 100)
        return 0.2

# === ГЕНЕРАЦИЯ КАРТЫ ===
def generate_map():
    rooms = []
    rooms.append(Room(100, 100, 300, 300))
    rooms.append(Room(500, 100, 250, 250))
    rooms.append(Room(100, 500, 250, 250))
    rooms.append(Room(500, 500, 300, 300))
    rooms.append(Room(900, 100, 250, 250))
    rooms.append(Room(900, 500, 250, 250))
    
    items = []
    items.append(Item(200, 200, "key"))
    items.append(Item(600, 200, "medkit"))
    items.append(Item(200, 600, "flashlight"))
    items.append(Item(600, 600, "key"))
    items.append(Item(1000, 200, "medkit"))
    items.append(Item(1000, 600, "note"))
    items.append(Item(350, 350, "key"))
    
    ghosts = []
    ghosts.append(Ghost(400, 400))
    ghosts.append(Ghost(700, 700))
    ghosts.append(Ghost(200, 300))
    
    return rooms, items, ghosts

# === ИНТЕРФЕЙС ===
class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.show_note = False
        self.note_text = ""
        
    def show_message(self, text, color=YELLOW):
        self.message = text
        self.message_color = color
        self.message_timer = 180
        
    def show_note_func(self, text):
        self.note_text = text
        self.show_note = True
        
    def draw(self, player, rooms):
        if player.health < 30:
            heartbeat_alpha = int(150 * (1 - player.health / 30))
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(heartbeat_alpha)
            overlay.fill(RED)
            screen.blit(overlay, (0, 0))
            
        if player.sanity < 30:
            sanity_alpha = int(150 * (1 - player.sanity / 30))
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(sanity_alpha)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
        bar_width = 300
        bar_height = 25
        hp_ratio = player.health / player.max_health
        pygame.draw.rect(screen, DARK_RED, (20, 20, bar_width, bar_height))
        pygame.draw.rect(screen, RED, (20, 20, bar_width * hp_ratio, bar_height))
        health_text = font.render(f"❤️ {int(player.health)}/{int(player.max_health)}", True, WHITE)
        screen.blit(health_text, (25, 22))
        
        sanity_ratio = player.sanity / player.max_sanity
        pygame.draw.rect(screen, DARK_BLUE, (20, 55, bar_width, bar_height))
        pygame.draw.rect(screen, PURPLE, (20, 55, bar_width * sanity_ratio, bar_height))
        sanity_text = font.render(f"🧠 {int(player.sanity)}/{int(player.max_sanity)}", True, WHITE)
        screen.blit(sanity_text, (25, 57))
        
        battery_text = font.render(f"🔦 {int(player.flashlight_battery)}%", True, CYAN)
        screen.blit(battery_text, (WIDTH - 150, 20))
        
        keys_text = font.render(f"🔑 Ключи: {player.keys}", True, YELLOW)
        screen.blit(keys_text, (WIDTH - 150, 55))
        
        for room in rooms:
            if room.contains(player.x, player.z):
                if not room.visited:
                    room.visited = True
                room_names = ["Главный зал", "Библиотека", "Кухня", "Спальня", "Лаборатория", "Часовня"]
                room_name = room_names[rooms.index(room)] if rooms.index(room) < len(room_names) else "Комната"
                room_text = font.render(f"📍 {room_name}", True, WHITE)
                screen.blit(room_text, (WIDTH//2 - 50, 20))
                break
                
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 100))
            self.message_timer -= 1
            
        controls = small_font.render("WASD - движение | МЫШЬ - поворот | ЛКМ - атака | F - фонарик | ESC - выход", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 40))
        
        if player.flashlight_on and player.flashlight_battery > 0:
            light_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(light_surface, (0, 0, 0, 200), (WIDTH//2, HEIGHT//2), 400)
            pygame.draw.circle(light_surface, (0, 0, 0, 0), (WIDTH//2, HEIGHT//2), 200)
            screen.blit(light_surface, (0, 0))
            
        if self.show_note:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            note_box = pygame.Rect(WIDTH//2 - 300, HEIGHT//2 - 200, 600, 400)
            pygame.draw.rect(screen, BROWN, note_box)
            pygame.draw.rect(screen, WHITE, note_box, 3)
            
            note_title = big_font.render("СТАРАЯ ЗАПИСКА", True, BLACK)
            screen.blit(note_title, (WIDTH//2 - note_title.get_width()//2, HEIGHT//2 - 150))
            
            lines = self.note_text.split("\n")
            for i, line in enumerate(lines):
                note_text = small_font.render(line, True, BLACK)
                screen.blit(note_text, (WIDTH//2 - note_text.get_width()//2, HEIGHT//2 - 80 + i * 30))
                
            close_text = font.render("Нажмите ПРОБЕЛ для закрытия", True, BLACK)
            screen.blit(close_text, (WIDTH//2 - close_text.get_width()//2, HEIGHT//2 + 150))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    pygame.mouse.set_pos(WIDTH//2, HEIGHT//2)
    
    player = Player(200, 200)
    rooms, items, ghosts = generate_map()
    ui = UI()
    
    running = True
    game_over = False
    winner = False  # <--- ЭТА СТРОКА БЫЛА ДОБАВЛЕНА
    
    last_heartbeat = 0
    
    while running:
        dt = clock_tick.tick(FPS)
        
        screen.fill((20, 20, 40))
        
        for i in range(0, WIDTH, 50):
            pygame.draw.line(screen, (30, 30, 50), (i, 0), (i, HEIGHT), 1)
            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_f:
                    player.flashlight_on = not player.flashlight_on
                    ui.show_message("Фонарик " + ("включён" if player.flashlight_on else "выключен"))
                elif event.key == pygame.K_SPACE and ui.show_note:
                    ui.show_note = False
            elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                if event.button == 1:
                    for ghost in ghosts:
                        dist = math.hypot(ghost.x - player.x, ghost.z - player.z)
                        if dist < 100 and ghost.visible:
                            if ghost.take_damage():
                                ui.show_message("Призрак исчез!", GREEN)
                            else:
                                ui.show_message("Вы ударили призрака!", WHITE)
                            break
                            
        mouse_x, mouse_y = pygame.mouse.get_pos()
        pygame.mouse.set_pos(WIDTH//2, HEIGHT//2)
        mouse_delta = mouse_x - WIDTH//2
        player.rotate(mouse_delta * 0.3)
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            player.move_forward()
            player.footstep_timer += 1
            if player.footstep_timer > 20:
                footstep_sound.play()
                player.footstep_timer = 0
        if keys[pygame.K_s]:
            player.move_backward()
        if keys[pygame.K_a]:
            player.strafe_left()
        if keys[pygame.K_d]:
            player.strafe_right()
            
        player.x = max(50, min(1200, player.x))
        player.z = max(50, min(800, player.z))
        
        player.update()
        
        if player.health < 30:
            current_time = pygame.time.get_ticks()
            if current_time - last_heartbeat > 2000 - player.health * 20:
                heartbeat_sound.play()
                last_heartbeat = current_time
                
        for ghost in ghosts:
            ghost.update(player.x, player.z)
            if ghost.attack():
                if player.take_damage(15):
                    game_over = True
                    break
                    
        for item in items[:]:
            if not item.collected:
                dist = math.hypot(item.x - player.x, item.z - player.z)
                if dist < 30:
                    item.collected = True
                    if item.type == "key":
                        player.keys += 1
                        ui.show_message("Найден ключ! +1", YELLOW)
                    elif item.type == "medkit":
                        player.health = min(player.max_health, player.health + item.value)
                        ui.show_message(f"Аптечка! +{item.value} здоровья", GREEN)
                    elif item.type == "flashlight":
                        player.flashlight_battery = min(100, player.flashlight_battery + item.value)
                        ui.show_message("Батарейка для фонарика!", CYAN)
                    elif item.type == "note":
                        ui.show_note_func("Тысяча девятьсот двадцать третий год...\nЯ заперт в этом проклятом доме.\nПризраки не дают мне покоя.\nЕсли ты читаешь это - беги отсюда!\nИли найди все ключи и открой дверь...")
                        ui.show_message("Найдена старая записка!", BROWN)
                    items.remove(item)
                    
        if player.keys >= 3:
            game_over = True
            winner = True
            
        flashlight_intensity = player.get_flashlight_intensity()
        
        for item in items:
            dx = item.x - player.x
            dz = item.z - player.z
            dist = math.hypot(dx, dz)
            angle_to_item = math.degrees(math.atan2(dz, dx)) - player.angle
            
            while angle_to_item > 180:
                angle_to_item -= 360
            while angle_to_item < -180:
                angle_to_item += 360
                
            if abs(angle_to_item) < FOV / 2 and dist < 200:
                item.draw(screen, angle_to_item, dist)
                
        for ghost in ghosts:
            dx = ghost.x - player.x
            dz = ghost.z - player.z
            dist = math.hypot(dx, dz)
            angle_to_ghost = math.degrees(math.atan2(dz, dx)) - player.angle
            
            while angle_to_ghost > 180:
                angle_to_ghost -= 360
            while angle_to_ghost < -180:
                angle_to_ghost += 360
                
            if abs(angle_to_ghost) < FOV / 2 and dist < 300:
                ghost.draw(screen, angle_to_ghost, dist, flashlight_intensity)
                
        ui.draw(player, rooms)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            if winner:
                end_text = title_font.render("ВЫ СБЕЖАЛИ ИЗ ОСОБНЯКА!", True, GREEN)
                end_text2 = big_font.render("Поздравляем!", True, WHITE)
            else:
                end_text = title_font.render("ВЫ УМЕРЛИ...", True, RED)
                end_text2 = big_font.render("Призраки забрали вашу душу", True, WHITE)
                
            screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 80))
            screen.blit(end_text2, (WIDTH//2 - end_text2.get_width()//2, HEIGHT//2 - 20))
            
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, YELLOW)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
            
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