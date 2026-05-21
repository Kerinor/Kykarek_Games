# games/undertale_style.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1200, 800
FPS = 60
GROUND_Y = HEIGHT - 100

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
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
DARK_GRAY = (64, 64, 64)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 100)
PINK = (255, 192, 203)
LIGHT_GREEN = (144, 238, 144)
DARK_PURPLE = (48, 25, 52)
SKY_BLUE = (135, 206, 235)
SAND = (238, 214, 175)
DARK_BROWN = (101, 67, 33)
NIGHT_BLUE = (25, 25, 50)
CRIMSON = (220, 20, 60)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("UNDERTALE STYLE - Реши свою судьбу")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
title_font = pygame.font.SysFont("Arial", 48)
small_font = pygame.font.SysFont("Arial", 16)
huge_font = pygame.font.SysFont("Arial", 72)

# === ЗВУКИ ===
try:
    talk_sound = pygame.mixer.Sound("assets/talk.wav")
    fight_sound = pygame.mixer.Sound("assets/fight.wav")
    mercy_sound = pygame.mixer.Sound("assets/mercy.wav")
    levelup_sound = pygame.mixer.Sound("assets/levelup.wav")
except:
    class DummySound:
        def play(self): pass
    talk_sound = fight_sound = mercy_sound = levelup_sound = DummySound()

# === ДИАЛОГИ ===
DIALOGS = {
    "flowey_start": ["Какой...", "Какой интересный маленький цветочек...", "Хи-хи-хи...", "Добро пожаловать в ПОДЗЕМЕЛЬЕ!"],
    "toriel_start": ["О, дитя...", "Тебе не стоит здесь находиться.", "Пойдём со мной, я отведу тебя в безопасное место."],
    "sans": ["* ты чувствуешь, что за тобой кто-то наблюдает...", "* как дела?", "* ...", "* ладно, пока."],
    "papyrus": ["* НЬЕХЕХЕХЕ!", "* Я, ВЕЛИКИЙ ПАПИРУС, поймаю тебя!", "* ГОТОВЬСЯ К БИТВЕ!"],
    "mercy_success": ["* Ты проявил милосердие...", "* Враг больше не хочет сражаться.", "* Ты получил 0 опыта, но чувствуешь тепло в душе."],
    "kill_success": ["* Ты победил врага!", "* Получено 50 XP", "* Твоя душа стала немного темнее..."],
    "game_over": ["* Ты умер...", "* GAME OVER", "* Но ты можешь попробовать снова."],
    "ending_pacifist": ["* Все монстры свободны!", "* Ты спас подземелье!", "* ИСТИННЫЙ ПАЦИФИСТ"],
    "ending_genocide": ["* Ты уничтожил всех...", "* МИР УНИЧТОЖЕН...", "* ПОБЕДА ГЕНОЦИДА"],
    "ending_neutral": ["* Ты победил, но...", "* Не всё так просто...", "* НЕЙТРАЛЬНАЯ КОНЦОВКА"],
}

# === ИГРОК ===
class Player:
    def __init__(self):
        self.name = "Frisk"
        self.health = 20
        self.max_health = 20
        self.level = 1
        self.exp = 0
        self.exp_to_next = 30
        self.gold = 0
        self.kills = 0
        self.spared = 0
        self.love = 1  # Level Of Violence
        self.weapon = "Стик"
        self.armor = "Свитер"
        self.inventory = ["Стик", "Свитер"]
        self.items = {"Стик": 1, "Свитер": 1, "Лекарство": 0}
        self.choice = "fight"  # fight, mercy, act, item
        
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.level_up()
            
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.3)
        self.max_health += 4
        self.health = self.max_health
        self.love += 1
        levelup_sound.play()
        
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)

# === ВРАГ ===
class Enemy:
    def __init__(self, name, health, attack, defense, exp, gold, dialog, bullet_pattern):
        self.name = name
        self.health = health
        self.max_health = health
        self.attack = attack
        self.defense = defense
        self.exp_reward = exp
        self.gold_reward = gold
        self.dialog = dialog
        self.bullet_pattern = bullet_pattern
        self.mercy_value = 0
        self.fight_value = 0
        self.color = self.get_color_by_name(name)
        self.heart_x = WIDTH//2
        self.heart_y = HEIGHT//2
        self.heart_radius = 15
        self.bullets = []
        self.attack_timer = 0
        
    def get_color_by_name(self, name):
        colors = {
            "Flowey": YELLOW,
            "Toriel": PURPLE,
            "Sans": CYAN,
            "Papyrus": ORANGE,
            "Undyne": BLUE,
            "Mettaton": PINK,
            "Asgore": BROWN,
            "Asriel": GOLD,
        }
        return colors.get(name, RED)
        
    def update_bullets(self, player_heart_x, player_heart_y):
        if self.attack_timer <= 0:
            self.attack_timer = self.bullet_pattern(self.bullets, player_heart_x, player_heart_y)
            
        for bullet in self.bullets[:]:
            bullet["x"] += bullet["vx"]
            bullet["y"] += bullet["vy"]
            if bullet["x"] < 0 or bullet["x"] > WIDTH or bullet["y"] < 0 or bullet["y"] > HEIGHT:
                self.bullets.remove(bullet)
            else:
                if abs(bullet["x"] - player_heart_x) < 10 and abs(bullet["y"] - player_heart_y) < 10:
                    return bullet["damage"]
        return 0
        
    def draw_bullets(self):
        for bullet in self.bullets:
            color = bullet.get("color", WHITE)
            pygame.draw.circle(screen, color, (int(bullet["x"]), int(bullet["y"])), 5)
            
    def draw_heart(self, x, y):
        # Рисуем душу (сердце)
        points = []
        for i in range(20):
            t = i / 20 * 2 * math.pi
            r = 12 + 3 * math.sin(t * 2)
            px = x + r * math.cos(t)
            py = y + r * math.sin(t) * 0.8
            points.append((px, py))
        pygame.draw.polygon(screen, RED, points)
        
# === ФУНКЦИИ УЗОРОВ ПУЛЬ ===
def pattern_circle(bullets, px, py):
    for i in range(12):
        angle = random.uniform(0, 2 * math.pi)
        bullets.append({
            "x": px + random.randint(-100, 100),
            "y": py - 100,
            "vx": 3 * math.cos(angle),
            "vy": 3 * math.sin(angle),
            "damage": 2
        })
    return 60

def pattern_spiral(bullets, px, py):
    for i in range(8):
        angle = i * math.pi / 4
        bullets.append({
            "x": px,
            "y": py,
            "vx": 4 * math.cos(angle),
            "vy": 4 * math.sin(angle),
            "damage": 2,
            "color": YELLOW
        })
    return 50

def pattern_wave(bullets, px, py):
    for i in range(5):
        bullets.append({
            "x": 0,
            "y": py - 100 + i * 50,
            "vx": 4,
            "vy": 0,
            "damage": 2,
            "color": CYAN
        })
        bullets.append({
            "x": WIDTH,
            "y": py - 100 + i * 50,
            "vx": -4,
            "vy": 0,
            "damage": 2,
            "color": CYAN
        })
    return 40

def pattern_targeted(bullets, px, py):
    for i in range(6):
        angle = math.atan2(py - HEIGHT//2, px - WIDTH//2) + random.uniform(-0.5, 0.5)
        bullets.append({
            "x": WIDTH//2,
            "y": HEIGHT//2,
            "vx": 5 * math.cos(angle),
            "vy": 5 * math.sin(angle),
            "damage": 3,
            "color": RED
        })
    return 70

def pattern_bomb(bullets, px, py):
    for i in range(3):
        bullets.append({
            "x": random.randint(100, WIDTH - 100),
            "y": random.randint(100, HEIGHT - 100),
            "vx": 0,
            "vy": 0,
            "damage": 4,
            "color": ORANGE,
            "timer": 60
        })
    return 80

def pattern_flower(bullets, px, py):
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        bullets.append({
            "x": WIDTH//2,
            "y": HEIGHT//2,
            "vx": 3 * math.cos(rad),
            "vy": 3 * math.sin(rad),
            "damage": 2,
            "color": YELLOW
        })
    return 45

# === ВРАГИ ===
ENEMIES = [
    Enemy("Flowey", 30, 5, 0, 20, 10, DIALOGS["flowey_start"], pattern_flower),
    Enemy("Toriel", 80, 8, 5, 50, 30, DIALOGS["toriel_start"], pattern_targeted),
    Enemy("Papyrus", 60, 6, 3, 40, 20, DIALOGS["papyrus"], pattern_spiral),
    Enemy("Sans", 1, 20, 0, 0, 0, DIALOGS["sans"], pattern_bomb),
    Enemy("Undyne", 100, 12, 8, 70, 50, [], pattern_wave),
    Enemy("Mettaton", 90, 10, 6, 80, 60, [], pattern_targeted),
    Enemy("Asgore", 120, 15, 10, 100, 80, [], pattern_circle),
]

# === БОЕВАЯ СЦЕНА ===
class Battle:
    def __init__(self, enemy, player):
        self.enemy = enemy
        self.player = player
        self.battle_active = True
        self.turn = "player"  # player, enemy
        self.action = None
        self.dialog_index = 0
        self.dialog_timer = 0
        self.message = ""
        self.message_timer = 0
        self.heart_x = WIDTH//2
        self.heart_y = HEIGHT//2
        self.heart_vx = 0
        self.heart_vy = 0
        self.damage_taken = 0
        self.damage_timer = 0
        
    def update(self):
        if self.dialog_timer > 0:
            self.dialog_timer -= 1
            return
            
        if self.message_timer > 0:
            self.message_timer -= 1
            
        if self.damage_timer > 0:
            self.damage_timer -= 1
            
        if self.turn == "enemy":
            damage = self.enemy.update_bullets(self.heart_x, self.heart_y)
            if damage > 0:
                self.player.health -= damage
                self.damage_taken = damage
                self.damage_timer = 30
                if self.player.health <= 0:
                    self.battle_active = False
                    return "game_over"
            return
                
    def attack(self):
        damage = max(1, self.player.level * 5 + random.randint(5, 15) - self.enemy.defense)
        self.enemy.health -= damage
        self.player.add_exp(self.enemy.exp_reward)
        self.player.gold += self.enemy.gold_reward
        self.player.kills += 1
        self.show_message(f"Нанесено {damage} урона!", RED)
        
        if self.enemy.health <= 0:
            self.battle_active = False
            return "win"
        return "continue"
        
    def mercy(self):
        self.enemy.mercy_value += 20
        if self.enemy.mercy_value >= 100:
            self.player.spared += 1
            self.battle_active = False
            return "spare"
        self.show_message("Враг колеблется...", YELLOW)
        return "continue"
        
    def act(self, action_name):
        actions = ["Поговорить", "Приободрить", "Заплакать", "Пошутить"]
        if action_name == "Поговорить":
            if self.enemy.dialog and len(self.enemy.dialog) > 0:
                self.set_dialog(self.enemy.dialog)
            else:
                self.show_message("* ...", GRAY)
        elif action_name == "Приободрить":
            self.enemy.mercy_value += 10
            self.show_message("Враг выглядит лучше!", GREEN)
        elif action_name == "Заплакать":
            self.enemy.mercy_value += 15
            self.show_message("Враг почувствовал сострадание...", CYAN)
        elif action_name == "Пошутить":
            self.show_message("* хи-хи-хи...", YELLOW)
        return "continue"
        
    def use_item(self, item_name):
        if item_name == "Стик" and self.player.items.get("Стик", 0) > 0:
            self.player.items["Стик"] -= 1
            self.player.health += 5
            self.show_message("Стик! Здоровье +5", GREEN)
        elif item_name == "Свитер":
            self.show_message("Ты чувствуешь тепло", CYAN)
        elif item_name == "Лекарство" and self.player.items.get("Лекарство", 0) > 0:
            self.player.items["Лекарство"] -= 1
            self.player.heal(20)
            self.show_message("Вылечено 20 HP!", GREEN)
        else:
            self.show_message("Нет такого предмета!", RED)
        return "continue"
        
    def set_dialog(self, dialog):
        self.dialog_index = 0
        self.dialog_timer = 0
        
    def show_message(self, text, color=WHITE):
        self.message = text
        self.message_color = color
        self.message_timer = 90
        
    def draw(self):
        # Фон битвы
        pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, HEIGHT))
        
        # Информация о враге
        pygame.draw.rect(screen, (30, 30, 30), (50, 50, 300, 120))
        pygame.draw.rect(screen, self.enemy.color, (50, 50, 300, 120), 3)
        
        name_text = big_font.render(self.enemy.name, True, self.enemy.color)
        screen.blit(name_text, (70, 60))
        
        hp_ratio = self.enemy.health / self.enemy.max_health
        pygame.draw.rect(screen, RED, (70, 110, 260, 20))
        pygame.draw.rect(screen, GREEN, (70, 110, 260 * hp_ratio, 20))
        hp_text = font.render(f"HP: {self.enemy.health}/{self.enemy.max_health}", True, WHITE)
        screen.blit(hp_text, (150, 140))
        
        # Информация об игроке
        pygame.draw.rect(screen, (30, 30, 30), (WIDTH - 350, 50, 300, 120))
        pygame.draw.rect(screen, BLUE, (WIDTH - 350, 50, 300, 120), 3)
        
        player_text = big_font.render(self.player.name, True, BLUE)
        screen.blit(player_text, (WIDTH - 330, 60))
        
        hp_ratio = self.player.health / self.player.max_health
        pygame.draw.rect(screen, RED, (WIDTH - 330, 110, 260, 20))
        pygame.draw.rect(screen, GREEN, (WIDTH - 330, 110, 260 * hp_ratio, 20))
        hp_text = font.render(f"HP: {self.player.health}/{self.player.max_health}", True, WHITE)
        screen.blit(hp_text, (WIDTH - 250, 140))
        
        # Полоска LOVE
        love_text = font.render(f"LOVE: {self.player.love}", True, GOLD)
        screen.blit(love_text, (WIDTH - 330, 165))
        
        # Душа игрока
        self.enemy.draw_heart(self.heart_x, self.heart_y)
        
        # Пули
        self.enemy.draw_bullets()
        
        # Урон
        if self.damage_timer > 0:
            damage_text = title_font.render(str(self.damage_taken), True, RED)
            screen.blit(damage_text, (self.heart_x - 20, self.heart_y - 30))
            
        # Сообщение
        if self.message_timer > 0:
            msg_text = font.render(self.message, True, self.message_color)
            screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, HEIGHT - 100))
            
        # Панель действий
        y_offset = HEIGHT - 150
        pygame.draw.rect(screen, (30, 30, 30), (0, y_offset, WIDTH, 150))
        
        actions = [
            ("FIGHT", "Бой", RED, self.turn == "player"),
            ("ACT", "Действие", GREEN, self.turn == "player"),
            ("MERCY", "Пощада", YELLOW, self.turn == "player"),
            ("ITEM", "Предмет", BLUE, self.turn == "player"),
        ]
        
        for i, (key, name, color, enabled) in enumerate(actions):
            x = 200 + i * 200
            btn_color = color if self.player.choice == key.lower() else GRAY
            pygame.draw.rect(screen, (50, 50, 50), (x, y_offset + 20, 150, 50))
            pygame.draw.rect(screen, btn_color, (x, y_offset + 20, 150, 50), 3)
            name_text = big_font.render(name, True, color if enabled else GRAY)
            screen.blit(name_text, (x + 30, y_offset + 35))

# === ОСНОВНАЯ ИГРА ===
def main():
    clock_tick = pygame.time.Clock()
    
    player = Player()
    # Начинаем с Flowey
    current_enemy = ENEMIES[0]
    battle = Battle(current_enemy, player)
    
    running = True
    game_over = False
    ending = None
    
    pygame.mouse.set_visible(False)
    
    while running:
        dt = clock_tick.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over and battle.battle_active:
                if battle.turn == "player":
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        battle.heart_x -= 20
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        battle.heart_x += 20
                    elif event.key == pygame.K_UP or event.key == pygame.K_w:
                        battle.heart_y -= 20
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        battle.heart_y += 20
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if player.choice == "fight":
                            result = battle.attack()
                            if result == "win":
                                battle.battle_active = False
                                battle.turn = "player"
                                fight_sound.play()
                        elif player.choice == "mercy":
                            result = battle.mercy()
                            if result == "spare":
                                battle.battle_active = False
                                mercy_sound.play()
                        elif player.choice == "act":
                            result = battle.act("Поговорить")
                        elif player.choice == "item":
                            result = battle.use_item("Стик")
                        battle.turn = "enemy"
                        battle.attack_timer = 0
                    elif event.key == pygame.K_TAB or event.key == pygame.K_q:
                        actions = ["fight", "act", "mercy", "item"]
                        current_idx = actions.index(player.choice)
                        new_idx = (current_idx + 1) % 4
                        player.choice = actions[new_idx]
                        
        if not game_over and battle.battle_active:
            # Движение души (ограничение)
            battle.heart_x = max(50, min(WIDTH - 50, battle.heart_x))
            battle.heart_y = max(100, min(HEIGHT - 200, battle.heart_y))
            
            result = battle.update()
            if result == "game_over":
                game_over = True
            elif result == "win":
                battle.battle_active = False
                
        # Выбор следующего врага после победы
        if not battle.battle_active and not game_over and not ending:
            # Переход к следующему врагу
            current_idx = ENEMIES.index(current_enemy)
            if current_idx + 1 < len(ENEMIES):
                current_enemy = ENEMIES[current_idx + 1]
                battle = Battle(current_enemy, player)
            else:
                # Игра завершена
                if player.kills > 0 and player.spared > 0:
                    ending = "neutral"
                elif player.kills == 0:
                    ending = "pacifist"
                else:
                    ending = "genocide"
                    
        # Отрисовка
        if game_over:
            screen.fill(BLACK)
            game_over_text = title_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
            
            message = DIALOGS["game_over"]
            for i, line in enumerate(message):
                text = font.render(line, True, WHITE)
                screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 20 + i * 40))
                
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, GRAY)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 100))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_ESCAPE:
                        return
            continue
            
        elif ending:
            screen.fill(BLACK)
            
            if ending == "pacifist":
                end_text = title_font.render("ИСТИННЫЙ ПАЦИФИСТ", True, GOLD)
                screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 80))
                messages = DIALOGS["ending_pacifist"]
            elif ending == "genocide":
                end_text = title_font.render("ГЕНОЦИД", True, RED)
                screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 80))
                messages = DIALOGS["ending_genocide"]
            else:
                end_text = title_font.render("НЕЙТРАЛЬНАЯ КОНЦОВКА", True, GRAY)
                screen.blit(end_text, (WIDTH//2 - end_text.get_width()//2, HEIGHT//2 - 80))
                messages = DIALOGS["ending_neutral"]
                
            for i, line in enumerate(messages):
                text = font.render(line, True, WHITE)
                screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 20 + i * 40))
                
            stats = font.render(f"Убито: {player.kills} | Пощажено: {player.spared} | LOVE: {player.love}", True, YELLOW)
            screen.blit(stats, (WIDTH//2 - stats.get_width()//2, HEIGHT//2 + 80))
            
            restart_text = font.render("Нажмите R для рестарта или ESC для выхода", True, GRAY)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 140))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_ESCAPE:
                        return
            continue
            
        battle.draw()
        
        # Управление
        controls = small_font.render("↑↓←→ - движение души | TAB - смена действия | ENTER - подтвердить", True, GRAY)
        screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT - 30))
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()