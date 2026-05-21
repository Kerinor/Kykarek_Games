# games/ninja_village.py
import pygame
import random
import sys
import math

pygame.init()

# === КОНСТАНТЫ ===
WIDTH, HEIGHT = 1400, 800
FPS = 60
TILE_SIZE = 50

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
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
BROWN = (139, 69, 19)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NINJA VILLAGE - Путь Шиноби")
clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 16)
huge_font = pygame.font.SysFont("Arial", 60)

# === ЭЛЕМЕНТЫ ===
class Element:
    FIRE = "Огонь"
    WATER = "Вода"
    EARTH = "Земля"
    WIND = "Ветер"
    LIGHTNING = "Молния"

ELEMENTS = {
    Element.FIRE: {"strong_against": Element.WIND, "weak_against": Element.WATER, "icon": "🔥"},
    Element.WATER: {"strong_against": Element.FIRE, "weak_against": Element.EARTH, "icon": "💧"},
    Element.EARTH: {"strong_against": Element.WATER, "weak_against": Element.LIGHTNING, "icon": "⛰️"},
    Element.WIND: {"strong_against": Element.LIGHTNING, "weak_against": Element.FIRE, "icon": "💨"},
    Element.LIGHTNING: {"strong_against": Element.EARTH, "weak_against": Element.WIND, "icon": "⚡"},
}

# === РАНГИ НИНДЗЯ ===
class Rank:
    STUDENT = {"name": "Ученик Академии", "exp_needed": 0, "bonus": 1.0}
    GENIN = {"name": "Генин", "exp_needed": 100, "bonus": 1.2}
    CHUNIN = {"name": "Чунин", "exp_needed": 50000, "bonus": 1.5}
    JONIN = {"name": "Джонин", "exp_needed": 200000, "bonus": 2.0}
    ANBU = {"name": "АНБУ", "exp_needed": 500000, "bonus": 2.5}
    KAGE = {"name": "Каге", "exp_needed": 1500000, "bonus": 3.5}

# === ДЗЮЦУ (ТЕХНИКИ) ===
class Jutsu:
    def __init__(self, name, element, damage, chakra_cost, level_req, description):
        self.name = name
        self.element = element
        self.damage = damage
        self.chakra_cost = chakra_cost
        self.level_req = level_req
        self.description = description
        self.cooldown = 0
        self.max_cooldown = 60

JUTSU_LIST = [
    Jutsu("Огненный шар", Element.FIRE, 30, 20, 1, "Базовое огненное дзюцу"),
    Jutsu("Водяной кнут", Element.WATER, 25, 15, 1, "Атака водой"),
    Jutsu("Каменный шип", Element.EARTH, 28, 18, 1, "Атака землей"),
    Jutsu("Воздушный клинок", Element.WIND, 22, 12, 2, "Быстрая атака ветром"),
    Jutsu("Молния", Element.LIGHTNING, 35, 25, 3, "Мощная электрическая атака"),
    Jutsu("Огненный дракон", Element.FIRE, 60, 45, 5, "Продвинутая техника огня"),
    Jutsu("Цунами", Element.WATER, 55, 40, 5, "Мощная волна"),
    Jutsu("Землетрясение", Element.EARTH, 50, 38, 6, "Сотрясает землю"),
    Jutsu("Торнадо", Element.WIND, 45, 30, 4, "Вихрь разрушения"),
    Jutsu("Абсолютная молния", Element.LIGHTNING, 80, 60, 8, "Запретная техника"),
    Jutsu("Техника теней", None, 40, 50, 7, "Секретная техника клана"),
]

# === ПЕРСОНАЖ ИГРОКА ===
class Ninja:
    def __init__(self, name, element):
        self.name = name
        self.element = element
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.level = 1
        self.exp = 0
        self.rank = Rank.STUDENT
        
        # Статы
        self.max_hp = 100
        self.hp = 100
        self.max_chakra = 100
        self.chakra = 100
        self.attack = 10
        self.defense = 5
        self.speed = 5
        
        # Очки навыков
        self.stat_points = 0
        self.skill_points = 0
        
        # Изученные дзюцу
        self.jutsus = []
        if element:
            for jutsu in JUTSU_LIST:
                if jutsu.element == element and jutsu.level_req == 1:
                    self.jutsus.append(jutsu)
                    break
        
        # Прогресс
        self.missions_completed = 0
        self.money = 100
        self.reputation = 0
        
        # Экипировка
        self.weapon = "Кунай"
        self.armor = "Одежда ученика"
        
    def add_exp(self, amount):
        self.exp += amount
        exp_needed = self.level * 100
        while self.exp >= exp_needed:
            self.level_up()
            self.exp -= exp_needed
            exp_needed = self.level * 100
            
    def level_up(self):
        self.level += 1
        self.stat_points += 3
        self.skill_points += 1
        
        self.max_hp += 20
        self.hp = self.max_hp
        self.max_chakra += 15
        self.chakra = self.max_chakra
        self.attack += 5
        self.defense += 3
        self.speed += 1
        
        self.check_rank_up()
        
    def check_rank_up(self):
        ranks = [Rank.STUDENT, Rank.GENIN, Rank.CHUNIN, Rank.JONIN, Rank.ANBU, Rank.KAGE]
        current_index = ranks.index(self.rank)
        
        if current_index < len(ranks) - 1:
            next_rank = ranks[current_index + 1]
            if self.exp >= next_rank["exp_needed"]:
                self.rank = next_rank
                return True
        return False
        
    def use_jutsu(self, jutsu, target):
        if self.chakra >= jutsu.chakra_cost:
            if jutsu.cooldown <= 0:
                self.chakra -= jutsu.chakra_cost
                jutsu.cooldown = jutsu.max_cooldown
                
                damage = jutsu.damage * self.rank["bonus"]
                if target.element and jutsu.element:
                    if ELEMENTS[jutsu.element]["strong_against"] == target.element:
                        damage *= 1.5
                    elif ELEMENTS[jutsu.element]["weak_against"] == target.element:
                        damage *= 0.5
                
                target.take_damage(damage)
                return damage
        return 0
        
    def take_damage(self, damage):
        actual_damage = max(1, damage - self.defense)
        self.hp -= actual_damage
        return self.hp <= 0
        
    def meditate(self):
        self.chakra = min(self.max_chakra, self.chakra + 20)
        
    def rest(self):
        self.hp = self.max_hp
        self.chakra = self.max_chakra

# === ВРАГИ ===
class Enemy:
    def __init__(self, name, level, element=None):
        self.name = name
        self.level = level
        self.element = element
        self.max_hp = 50 + level * 15
        self.hp = self.max_hp
        self.attack = 8 + level * 3
        self.defense = 3 + level * 2
        self.speed = 2 + level
        self.exp_reward = level * 30
        self.money_reward = level * 15
        
        self.jutsus = []
        if element:
            for jutsu in JUTSU_LIST:
                if jutsu.element == element and jutsu.level_req <= level:
                    self.jutsus.append(jutsu)
                    if len(self.jutsus) >= 2:
                        break
        
    def take_damage(self, damage):
        actual_damage = max(1, damage - self.defense)
        self.hp -= actual_damage
        return self.hp <= 0
        
    def use_jutsu(self, player):
        if self.jutsus and random.random() < 0.3:
            jutsu = random.choice(self.jutsus)
            damage = jutsu.damage * 0.7
            return player.take_damage(damage)
        else:
            damage = self.attack + random.randint(-3, 3)
            return player.take_damage(damage)

# === МИССИИ ===
class Mission:
    def __init__(self, name, description, difficulty, rewards, enemy_count, min_level):
        self.name = name
        self.description = description
        self.difficulty = difficulty
        self.rewards = rewards
        self.enemy_count = enemy_count
        self.min_level = min_level
        self.completed = False
        
    def generate_enemies(self):
        enemies = []
        enemy_names = [
            "Бандит", "Ниндзя-отступник", "Самурай", "Теневой воин",
            "Демон", "Павший шиноби", "Член Акацуки", "Хокаге теней"
        ]
        
        for _ in range(self.enemy_count):
            level = self.min_level + random.randint(0, 2)
            name = random.choice(enemy_names)
            element = random.choice([None, Element.FIRE, Element.WATER, Element.EARTH, Element.WIND, Element.LIGHTNING])
            enemies.append(Enemy(name, level, element))
            
        return enemies

# === ДЕРЕВНЯ ===
class Village:
    def __init__(self):
        self.name = "Деревня Скрытого Листа"
        self.missions = []
        self.shop_items = []
        self.generate_missions()
        self.generate_shop()
        
    def generate_missions(self):
        missions_data = [
            ("D-ранг: Прополка", "Прополоть огород старушки", "D", 
             {"exp": 5000000, "money": 300000000}, 2, 1),
            ("D-ранг: Поиск кота", "Найти потерявшегося кота", "D", 
             {"exp": 40, "money": 25}, 0, 1),
            ("C-ранг: Охрана каравана", "Защитить торговый караван", "C", 
             {"exp": 150, "money": 100}, 3, 3),
            ("C-ранг: Устранение бандитов", "Разобраться с бандой", "C", 
             {"exp": 200, "money": 120}, 4, 3),
            ("B-ранг: Шпионаж", "Собрать информацию о враге", "B", 
             {"exp": 400, "money": 250}, 5, 5),
            ("B-ранг: Убийство джонина", "Устранить вражеского джонина", "B", 
             {"exp": 500, "money": 300}, 6, 6),
            ("A-ранг: Защита деревни", "Отразить нападение на деревню", "A", 
             {"exp": 1000, "money": 800}, 8, 8),
            ("S-ранг: Убийство Каге", "Убить лидера вражеской деревни", "S", 
             {"exp": 25000000, "money": 2000}, 10, 10),
        ]
        
        for data in missions_data:
            self.missions.append(Mission(*data))
            
    def generate_shop(self):
        self.shop_items = [
            {"name": "Кунай", "price": 30, "attack_bonus": 5},
            {"name": "Сюрикен", "price": 25, "attack_bonus": 3},
            {"name": "Катана", "price": 150, "attack_bonus": 15},
            {"name": "Жилет Чунина", "price": 200, "defense_bonus": 10},
            {"name": "Броня АНБУ", "price": 500, "defense_bonus": 25},
            {"name": "Свиток лечения", "price": 50, "heal": 50},
            {"name": "Свиток чакры", "price": 40, "chakra": 50},
            {"name": "Эликсир силы", "price": 100, "attack_temp": 10},
            {"name": "Книга дзюцу", "price": 300, "new_jutsu": True},
        ]

# === БОЕВАЯ СИСТЕМА ===
class Battle:
    def __init__(self, player, enemies):
        self.player = player
        self.enemies = enemies
        self.current_enemy_index = 0
        self.turn = "player"
        self.battle_log = []
        self.battle_over = False
        self.victory = False
        
    def player_attack(self):
        if self.turn == "player" and not self.battle_over:
            enemy = self.enemies[self.current_enemy_index]
            damage = self.player.attack + random.randint(-5, 5)
            enemy.take_damage(damage)
            self.battle_log.append(f"Вы атакуете {enemy.name} на {damage} урона!")
            
            if enemy.hp <= 0:
                self.battle_log.append(f"{enemy.name} побежден!")
                self.player.add_exp(enemy.exp_reward)
                self.player.money += enemy.money_reward
                
                if self.current_enemy_index < len(self.enemies) - 1:
                    self.current_enemy_index += 1
                    self.battle_log.append(f"Новый противник: {self.enemies[self.current_enemy_index].name}")
                else:
                    self.battle_over = True
                    self.victory = True
                    self.battle_log.append("ПОБЕДА! Все враги повержены!")
                    
            self.turn = "enemy"
            
    def player_jutsu(self, jutsu):
        if self.turn == "player" and not self.battle_over:
            if self.player.chakra >= jutsu.chakra_cost:
                enemy = self.enemies[self.current_enemy_index]
                damage = self.player.use_jutsu(jutsu, enemy)
                
                # Проверка на эффективность стихии
                if enemy.element and jutsu.element:
                    if ELEMENTS[jutsu.element]["strong_against"] == enemy.element:
                        self.battle_log.append(f"💥 СУПЕР-ЭФФЕКТИВНО! {jutsu.name} наносит {damage} урона!")
                    elif ELEMENTS[jutsu.element]["weak_against"] == enemy.element:
                        self.battle_log.append(f"🔻 Неэффективно... {jutsu.name} наносит {damage} урона")
                    else:
                        self.battle_log.append(f"Вы используете {jutsu.name} на {damage} урона!")
                else:
                    self.battle_log.append(f"Вы используете {jutsu.name} на {damage} урона!")
                
                if enemy.hp <= 0:
                    self.battle_log.append(f"{enemy.name} побежден!")
                    self.player.add_exp(enemy.exp_reward)
                    self.player.money += enemy.money_reward
                    
                    if self.current_enemy_index < len(self.enemies) - 1:
                        self.current_enemy_index += 1
                        self.battle_log.append(f"Новый противник: {self.enemies[self.current_enemy_index].name}")
                    else:
                        self.battle_over = True
                        self.victory = True
                        self.battle_log.append("ПОБЕДА! Все враги повержены!")
                        
                self.turn = "enemy"
            else:
                self.battle_log.append("❌ Недостаточно чакры!")
                
    def player_defend(self):
        if self.turn == "player" and not self.battle_over:
            self.player.defense += 10
            self.battle_log.append("🛡️ Вы защищаетесь! +10 к защите")
            self.turn = "enemy"
            
    def player_item(self):
        if self.turn == "player" and not self.battle_over:
            if self.player.money >= 50:
                heal_amount = 30
                self.player.hp = min(self.player.max_hp, self.player.hp + heal_amount)
                self.player.money -= 50
                self.battle_log.append(f"🧪 Использовано лечащее зелье! +{heal_amount} HP")
                self.turn = "enemy"
            else:
                self.battle_log.append("❌ Недостаточно денег для зелья! (нужно 50 рё)")
                
    def enemy_turn(self):
        if self.turn == "enemy" and not self.battle_over:
            # Убираем бафф защиты после хода игрока
            self.player.defense = max(5, self.player.defense - 10)
            
            enemy = self.enemies[self.current_enemy_index]
            
            if enemy.use_jutsu(self.player):
                self.battle_log.append(f"💥 {enemy.name} использует дзюцу!")
            else:
                self.battle_log.append(f"👊 {enemy.name} атакует вас!")
                
            if self.player.hp <= 0:
                self.battle_over = True
                self.victory = False
                self.battle_log.append("💀 ПОРАЖЕНИЕ...")
                
            self.turn = "player"

# === ИНТЕРФЕЙС ===
class GameUI:
    def __init__(self):
        self.current_screen = "village"
        self.selected_mission = None
        self.selected_item = 0
        self.battle = None
        
    def draw_village(self, player, village):
        screen.fill(DARK_GREEN)
        
        # Название деревни
        title = huge_font.render(village.name, True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        # Информация о персонаже
        info_y = 120
        element_icon = ELEMENTS[player.element]["icon"] if player.element else "⬜"
        info_texts = [
            f"Ниндзя: {player.name}",
            f"Стихия: {element_icon} {player.element if player.element else 'Нет'}",
            f"Ранг: {player.rank['name']}",
            f"Уровень: {player.level} | Опыт: {player.exp}/{player.level * 100}",
            f"❤️ HP: {player.hp}/{player.max_hp} | 💙 Чакра: {player.chakra}/{player.max_chakra}",
            f"⚔️ Атака: {player.attack} | 🛡️ Защита: {player.defense}",
            f"💰 Деньги: {player.money} рё | ⭐ Репутация: {player.reputation}",
        ]
        
        for text in info_texts:
            t = font.render(text, True, WHITE)
            screen.blit(t, (50, info_y))
            info_y += 30
            
        # Действия
        actions = [
            ("1", "📋 Миссии"),
            ("2", "🛒 Магазин"),
            ("3", "🏋️ Тренировка (+50 EXP)"),
            ("4", "📊 Статистика"),
            ("5", "🧘 Медитация (восстановление чакры)"),
        ]
        
        action_y = 480
        for num, action in actions:
            t = big_font.render(f"{num}. {action}", True, YELLOW)
            screen.blit(t, (50, action_y))
            action_y += 45
            
        # Подсказка
        tip = small_font.render("💡 Используйте ЦИФРЫ 1-5 для выбора | ESC - выход", True, WHITE)
        screen.blit(tip, (50, HEIGHT - 40))
        
    def draw_missions(self, village):
        screen.fill((50, 50, 100))
        
        title = big_font.render("📋 ДОСТУПНЫЕ МИССИИ", True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        for i, mission in enumerate(village.missions):
            y = 100 + i * 80
            color = GREEN if i == self.selected_item else WHITE
            
            pygame.draw.rect(screen, color, (50, y, WIDTH - 100, 70), 2)
            
            name = font.render(mission.name, True, color)
            screen.blit(name, (70, y + 10))
            
            desc = small_font.render(mission.description, True, GRAY)
            screen.blit(desc, (70, y + 35))
            
            diff = small_font.render(f"Сложность: {mission.difficulty}", True, RED)
            screen.blit(diff, (WIDTH - 250, y + 10))
            
            lvl = small_font.render(f"Мин. уровень: {mission.min_level}", True, BLUE)
            screen.blit(lvl, (WIDTH - 250, y + 35))
            
            rewards_text = small_font.render(f"Награда: {mission.rewards['exp']} EXP, {mission.rewards['money']} рё", True, YELLOW)
            screen.blit(rewards_text, (70, y + 55))
            
        info = font.render("⬆⬇ - Выбор | ENTER - Принять | ESC - Назад", True, YELLOW)
        screen.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 50))
        
    def draw_battle(self, battle):
        screen.fill((20, 20, 40))
        
        # Информация о бое
        battle_info = font.render(f"⚔️ БОЙ | Ход: {'ВАШ' if battle.turn == 'player' else 'ВРАГА'}", True, YELLOW)
        screen.blit(battle_info, (WIDTH//2 - battle_info.get_width()//2, 20))
        
        # Игрок слева
        player_x = 200
        player_y = 350
        
        # Рамка игрока
        pygame.draw.rect(screen, BLUE, (player_x - 10, player_y - 10, 120, 200), 3)
        
        # Имя и ранг
        name_text = big_font.render(battle.player.name, True, WHITE)
        screen.blit(name_text, (player_x, player_y - 50))
        
        rank_text = small_font.render(battle.player.rank['name'], True, YELLOW)
        screen.blit(rank_text, (player_x, player_y - 25))
        
        # Изображение игрока
        pygame.draw.rect(screen, BLUE, (player_x + 10, player_y, 80, 120))
        # Голова
        pygame.draw.circle(screen, (255, 200, 150), (player_x + 50, player_y + 20), 20)
        
        # HP бар
        hp_ratio = max(0, battle.player.hp / battle.player.max_hp)
        pygame.draw.rect(screen, RED, (player_x, player_y + 135, 100, 15))
        pygame.draw.rect(screen, GREEN, (player_x, player_y + 135, 100 * hp_ratio, 15))
        hp_text = small_font.render(f"HP: {battle.player.hp}/{battle.player.max_hp}", True, WHITE)
        screen.blit(hp_text, (player_x, player_y + 155))
        
        # Чакра бар
        chakra_ratio = max(0, battle.player.chakra / battle.player.max_chakra)
        pygame.draw.rect(screen, GRAY, (player_x, player_y + 175, 100, 10))
        pygame.draw.rect(screen, BLUE, (player_x, player_y + 175, 100 * chakra_ratio, 10))
        chakra_text = small_font.render(f"Чакра: {battle.player.chakra}/{battle.player.max_chakra}", True, WHITE)
        screen.blit(chakra_text, (player_x, player_y + 190))
        
        # VS
        vs_text = huge_font.render("VS", True, RED)
        screen.blit(vs_text, (WIDTH//2 - vs_text.get_width()//2, player_y + 30))
        
        # Враг справа
        if battle.current_enemy_index < len(battle.enemies):
            enemy = battle.enemies[battle.current_enemy_index]
            enemy_x = 1000
            enemy_y = 300
            
            # Рамка врага
            pygame.draw.rect(screen, RED, (enemy_x - 10, enemy_y - 10, 120, 200), 3)
            
            # Имя врага
            enemy_name = big_font.render(enemy.name, True, RED)
            screen.blit(enemy_name, (enemy_x, enemy_y - 50))
            
            # Стихия врага
            if enemy.element:
                elem_text = small_font.render(f"Стихия: {ELEMENTS[enemy.element]['icon']} {enemy.element}", True, ORANGE)
                screen.blit(elem_text, (enemy_x, enemy_y - 25))
            
            # Изображение врага
            pygame.draw.rect(screen, RED, (enemy_x + 10, enemy_y, 80, 120))
            pygame.draw.circle(screen, (150, 50, 50), (enemy_x + 50, enemy_y + 20), 20)
            
            # HP бар врага
            hp_ratio = max(0, enemy.hp / enemy.max_hp)
            pygame.draw.rect(screen, RED, (enemy_x, enemy_y + 135, 100, 15))
            pygame.draw.rect(screen, GREEN, (enemy_x, enemy_y + 135, 100 * hp_ratio, 15))
            hp_text = small_font.render(f"HP: {enemy.hp}/{enemy.max_hp}", True, WHITE)
            screen.blit(hp_text, (enemy_x, enemy_y + 155))
            
            # Счетчик врагов
            enemy_count = f"Враг {battle.current_enemy_index + 1}/{len(battle.enemies)}"
            count_text = small_font.render(enemy_count, True, YELLOW)
            screen.blit(count_text, (enemy_x, enemy_y + 175))
            
        # Действия игрока
        action_y = HEIGHT - 160
        actions = [
            ("1", "⚔️ Атака", "Обычная атака"),
            ("2", "🔥 Дзюцу", "Использовать технику"),
            ("3", "🛡️ Защита", "+10 к защите"),
            ("4", "🧪 Зелье (50 рё)", "Восстановить 30 HP"),
        ]
        
        for i, (num, name, desc) in enumerate(actions):
            x = 50 + i * 330
            # Фон кнопки
            pygame.draw.rect(screen, (50, 50, 80), (x, action_y, 300, 60))
            pygame.draw.rect(screen, YELLOW, (x, action_y, 300, 60), 2)
            
            # Номер
            num_text = big_font.render(num, True, YELLOW)
            screen.blit(num_text, (x + 10, action_y + 15))
            
            # Название
            name_text = font.render(name, True, WHITE)
            screen.blit(name_text, (x + 50, action_y + 5))
            
            # Описание
            desc_text = small_font.render(desc, True, GRAY)
            screen.blit(desc_text, (x + 50, action_y + 35))
            
        # Лог боя
        log_bg = pygame.Surface((WIDTH - 100, 100))
        log_bg.set_alpha(128)
        log_bg.fill(BLACK)
        screen.blit(log_bg, (50, action_y - 120))
        
        log_title = small_font.render("📜 ЛОГ БОЯ:", True, YELLOW)
        screen.blit(log_title, (60, action_y - 115))
        
        for i, log in enumerate(battle.battle_log[-4:]):
            t = small_font.render(log, True, WHITE)
            screen.blit(t, (60, action_y - 95 + i * 20))
            
        # Подсказки
        tips = [
            "💡 ЦИФРЫ 1-4 работают в ЛЮБОЙ раскладке!",
            "💡 ENTER - продолжить после боя",
        ]
        for i, tip in enumerate(tips):
            t = small_font.render(tip, True, GREEN)
            screen.blit(t, (50, HEIGHT - 30 + i * 20))
            
    def draw_shop(self, village, player):
        screen.fill((50, 30, 30))
        
        title = big_font.render("🛒 МАГАЗИН НИНДЗЯ", True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        money_text = big_font.render(f"💰 Ваши деньги: {player.money} рё", True, YELLOW)
        screen.blit(money_text, (50, 100))
        
        for i, item in enumerate(village.shop_items):
            y = 160 + i * 50
            color = GREEN if i == self.selected_item else WHITE
            
            # Фон строки
            if i == self.selected_item:
                pygame.draw.rect(screen, (50, 50, 50), (60, y - 5, WIDTH - 120, 40))
            
            text = f"{item['name']} - {item['price']} рё"
            if "attack_bonus" in item:
                text += f" (⚔️ +{item['attack_bonus']} атаки)"
            elif "defense_bonus" in item:
                text += f" (🛡️ +{item['defense_bonus']} защиты)"
            elif "heal" in item:
                text += f" (❤️ +{item['heal']} HP)"
                
            t = font.render(text, True, color)
            screen.blit(t, (80, y))
            
            # Кнопка покупки
            if i == self.selected_item:
                buy_text = small_font.render("[ENTER - КУПИТЬ]", True, GREEN)
                screen.blit(buy_text, (WIDTH - 250, y + 5))
            
        info = font.render("⬆⬇ - Выбор | ENTER - Купить | ESC - Назад", True, YELLOW)
        screen.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 50))

# === ОСНОВНАЯ ИГРА ===
class Game:
    def __init__(self):
        self.running = True
        self.player = None
        self.village = Village()
        self.ui = GameUI()
        self.state = "character_creation"
        self.selected_element = 0
        self.elements_list = [Element.FIRE, Element.WATER, Element.EARTH, Element.WIND, Element.LIGHTNING, None]
        
    def character_creation(self):
        screen.fill(BLACK)
        title = huge_font.render("🥷 СОЗДАНИЕ НИНДЗЯ", True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
        
        # Инструкция
        inst = big_font.render("Выберите СТИХИЮ (нажмите ЦИФРУ):", True, WHITE)
        screen.blit(inst, (WIDTH//2 - inst.get_width()//2, 180))
        
        elements_data = [
            ("1", Element.FIRE, "🔥", "Сильна против Ветра 💨", "Слаба против Воды 💧"),
            ("2", Element.WATER, "💧", "Сильна против Огня 🔥", "Слаба против Земли ⛰️"),
            ("3", Element.EARTH, "⛰️", "Сильна против Воды 💧", "Слаба против Молнии ⚡"),
            ("4", Element.WIND, "💨", "Сильна против Молнии ⚡", "Слаба против Огня 🔥"),
            ("5", Element.LIGHTNING, "⚡", "Сильна против Земли ⛰️", "Слаба против Ветра 💨"),
            ("6", None, "⬜", "Нет стихии", "Нет слабостей и усилений"),
        ]
        
        for i, (num, element, icon, strength, weakness) in enumerate(elements_data):
            y = 280 + i * 70
            color = YELLOW if i == self.selected_element else WHITE
            
            # Фон выбора
            if i == self.selected_element:
                pygame.draw.rect(screen, (50, 50, 50), (200, y - 5, WIDTH - 400, 60))
            
            # Номер
            num_text = big_font.render(num, True, color)
            screen.blit(num_text, (220, y + 10))
            
            # Иконка и название
            name = element if element else "Без стихии"
            name_text = font.render(f"{icon} {name}", True, color)
            screen.blit(name_text, (300, y + 5))
            
            # Сильные/слабые стороны
            strength_text = small_font.render(f"✅ {strength}", True, GREEN)
            screen.blit(strength_text, (300, y + 35))
            
            weakness_text = small_font.render(f"❌ {weakness}", True, RED)
            screen.blit(weakness_text, (600, y + 35))
            
        # Подсказка
        tip = font.render("💡 Нажмите ЦИФРУ 1-6 для выбора стихии", True, YELLOW)
        screen.blit(tip, (WIDTH//2 - tip.get_width()//2, HEIGHT - 80))
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                # Выбор стихии при создании персонажа
                if self.state == "character_creation":
                    if event.key == pygame.K_1:
                        self.player = Ninja("Наруто", Element.FIRE)
                        self.state = "village"
                    elif event.key == pygame.K_2:
                        self.player = Ninja("Наруто", Element.WATER)
                        self.state = "village"
                    elif event.key == pygame.K_3:
                        self.player = Ninja("Наруто", Element.EARTH)
                        self.state = "village"
                    elif event.key == pygame.K_4:
                        self.player = Ninja("Наруто", Element.WIND)
                        self.state = "village"
                    elif event.key == pygame.K_5:
                        self.player = Ninja("Наруто", Element.LIGHTNING)
                        self.state = "village"
                    elif event.key == pygame.K_6:
                        self.player = Ninja("Наруто", None)
                        self.state = "village"
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        
                # Управление в деревне
                elif self.state == "village":
                    if event.key == pygame.K_1:
                        self.state = "missions"
                    elif event.key == pygame.K_2:
                        self.state = "shop"
                    elif event.key == pygame.K_3:
                        self.player.add_exp(50)
                        print("+50 опыта!")
                    elif event.key == pygame.K_5:
                        self.player.meditate()
                        print("Чакра восстановлена!")
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        
                # Управление в миссиях
                elif self.state == "missions":
                    if event.key == pygame.K_UP:
                        self.ui.selected_item = max(0, self.ui.selected_item - 1)
                    elif event.key == pygame.K_DOWN:
                        self.ui.selected_item = min(len(self.village.missions) - 1, self.ui.selected_item + 1)
                    elif event.key == pygame.K_RETURN:
                        mission = self.village.missions[self.ui.selected_item]
                        if self.player.level >= mission.min_level:
                            enemies = mission.generate_enemies()
                            self.ui.battle = Battle(self.player, enemies)
                            self.state = "battle"
                        else:
                            print("Недостаточный уровень!")
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "village"
                        
                # Управление в бою
                elif self.state == "battle":
                    if self.ui.battle and not self.ui.battle.battle_over:
                        if event.key == pygame.K_1:
                            self.ui.battle.player_attack()
                            self.ui.battle.enemy_turn()
                        elif event.key == pygame.K_2:
                            if self.player.jutsus:
                                jutsu = self.player.jutsus[0]
                                self.ui.battle.player_jutsu(jutsu)
                                self.ui.battle.enemy_turn()
                            else:
                                self.ui.battle.battle_log.append("❌ Нет изученных дзюцу!")
                        elif event.key == pygame.K_3:
                            self.ui.battle.player_defend()
                            self.ui.battle.enemy_turn()
                        elif event.key == pygame.K_4:
                            self.ui.battle.player_item()
                            self.ui.battle.enemy_turn()
                    elif event.key == pygame.K_RETURN and self.ui.battle.battle_over:
                        self.state = "village"
                        self.player.rest()
                        
                # Управление в магазине
                elif self.state == "shop":
                    if event.key == pygame.K_UP:
                        self.ui.selected_item = max(0, self.ui.selected_item - 1)
                    elif event.key == pygame.K_DOWN:
                        self.ui.selected_item = min(len(self.village.shop_items) - 1, self.ui.selected_item + 1)
                    elif event.key == pygame.K_RETURN:
                        item = self.village.shop_items[self.ui.selected_item]
                        if self.player.money >= item["price"]:
                            self.player.money -= item["price"]
                            if "attack_bonus" in item:
                                self.player.attack += item["attack_bonus"]
                            elif "defense_bonus" in item:
                                self.player.defense += item["defense_bonus"]
                            elif "heal" in item:
                                self.player.hp = min(self.player.max_hp, self.player.hp + item["heal"])
                        else:
                            print("Недостаточно денег!")
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "village"
                        
    def draw(self):
        if self.state == "character_creation":
            self.character_creation()
        elif self.state == "village":
            self.ui.draw_village(self.player, self.village)
        elif self.state == "missions":
            self.ui.draw_missions(self.village)
        elif self.state == "battle":
            if self.ui.battle:
                self.ui.draw_battle(self.ui.battle)
        elif self.state == "shop":
            self.ui.draw_shop(self.village, self.player)
            
    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            pygame.display.flip()
            clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

def main():
    """Точка входа для лаунчера"""
    game = Game()
    game.run()

if __name__ == "__main__":
    main()