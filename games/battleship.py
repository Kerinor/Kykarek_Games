# games/battleship.py
import random
import os

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

class Battleship:
    def __init__(self):
        self.board_size = 6
        self.player_board = [['~' for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.computer_board = [['~' for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.player_shots = [[' ' for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.computer_shots = [[' ' for _ in range(self.board_size)] for _ in range(self.board_size)]
        
        # Корабли: [длина, количество]
        self.ships = [3, 2, 2, 1, 1, 1]
        
    def place_ships(self, board, is_player=False):
        """Размещение кораблей на доске"""
        ships = self.ships.copy()
        random.shuffle(ships)
        
        for ship in ships:
            placed = False
            attempts = 0
            while not placed and attempts < 100:
                attempts += 1
                horizontal = random.choice([True, False])
                
                if horizontal:
                    x = random.randint(0, self.board_size - ship)
                    y = random.randint(0, self.board_size - 1)
                    if all(board[y][x + i] == '~' for i in range(ship)):
                        for i in range(ship):
                            board[y][x + i] = '■'
                        placed = True
                else:
                    x = random.randint(0, self.board_size - 1)
                    y = random.randint(0, self.board_size - ship)
                    if all(board[y + i][x] == '~' for i in range(ship)):
                        for i in range(ship):
                            board[y + i][x] = '■'
                        placed = True
            
            if not placed:
                # Если не удалось разместить, пробуем снова
                if is_player:
                    return False
                else:
                    for i in range(self.board_size):
                        for j in range(self.board_size):
                            board[i][j] = '~'
                    self.place_ships(board, is_player)
                    break
        return True
    
    def print_board(self, board, title, show_ships=True):
        """Вывод доски на экран"""
        print(f"\n{title}:")
        print("   " + " ".join(str(i) for i in range(self.board_size)))
        for i in range(self.board_size):
            row = f"{i} |"
            for j in range(self.board_size):
                cell = board[i][j]
                if not show_ships and cell == '■':
                    cell = '~'
                row += cell + " "
            print(row)
    
    def player_turn(self):
        """Ход игрока"""
        while True:
            try:
                print("\n🎯 Ваш ход!")
                y = int(input("Введите Y (0-5): "))
                x = int(input("Введите X (0-5): "))
                
                if 0 <= x < self.board_size and 0 <= y < self.board_size:
                    if self.player_shots[y][x] != ' ':
                        print("❌ Вы уже стреляли сюда!")
                        continue
                    
                    if self.computer_board[y][x] == '■':
                        print("💥 ПОПАДАНИЕ!")
                        self.player_shots[y][x] = 'X'
                        self.computer_board[y][x] = 'X'
                        return True
                    else:
                        print("💧 ПРОМАХ!")
                        self.player_shots[y][x] = 'O'
                        return False
                else:
                    print("❌ Неверные координаты! (0-5)")
            except ValueError:
                print("❌ Введите числа!")
    
    def computer_turn(self):
        """Ход компьютера"""
        while True:
            x = random.randint(0, self.board_size - 1)
            y = random.randint(0, self.board_size - 1)
            
            if self.computer_shots[y][x] == ' ':
                print(f"\n🤖 Компьютер стреляет в ({x}, {y})...")
                
                if self.player_board[y][x] == '■':
                    print("💥 ПОПАДАНИЕ!")
                    self.computer_shots[y][x] = 'X'
                    self.player_board[y][x] = 'X'
                    return True
                else:
                    print("💧 ПРОМАХ!")
                    self.computer_shots[y][x] = 'O'
                    return False
    
    def check_win(self):
        """Проверка победы"""
        player_ships = any(cell == '■' for row in self.computer_board for cell in row)
        computer_ships = any(cell == '■' for row in self.player_board for cell in row)
        
        if not player_ships:
            return "computer"
        if not computer_ships:
            return "player"
        return None
    
    def play(self):
        """Основной игровой цикл"""
        clear_screen()
        print("=" * 60)
        print(" " * 20 + "МОРСКОЙ БОЙ")
        print("=" * 60)
        
        # Размещение кораблей
        print("\n🚢 Размещаем корабли...")
        self.place_ships(self.computer_board, False)
        self.place_ships(self.player_board, True)
        
        game_over = False
        
        while not game_over:
            clear_screen()
            
            # Показываем обе доски
            self.print_board(self.player_shots, "🚢 ВАШИ ВЫСТРЕЛЫ", True)
            self.print_board(self.computer_shots, "🤖 ВЫСТРЕЛЫ КОМПЬЮТЕРА", False)
            
            # Ход игрока
            hit = self.player_turn()
            winner = self.check_win()
            if winner:
                game_over = True
                break
                
            if not hit:
                input("\nНажмите Enter для хода компьютера...")
            
            clear_screen()
            
            # Показываем доски после хода игрока
            self.print_board(self.player_shots, "🚢 ВАШИ ВЫСТРЕЛЫ", True)
            self.print_board(self.computer_shots, "🤖 ВЫСТРЕЛЫ КОМПЬЮТЕРА", False)
            
            # Ход компьютера
            hit = self.computer_turn()
            winner = self.check_win()
            if winner:
                game_over = True
                break
                
            input("\nНажмите Enter для продолжения...")
        
        clear_screen()
        print("=" * 60)
        print("\n" + " " * 15 + "ИГРА ОКОНЧЕНА!")
        
        # Показываем финальные доски
        self.print_board(self.player_board, "📋 ВАШЕ ПОЛЕ", True)
        self.print_board(self.computer_board, "📋 ПОЛЕ КОМПЬЮТЕРА", True)
        
        if winner == "player":
            print("\n🎉🎉🎉 ПОЗДРАВЛЯЮ! ВЫ ПОБЕДИЛИ! 🎉🎉🎉")
        else:
            print("\n💀💀💀 КОМПЬЮТЕР ПОБЕДИЛ! 💀💀💀")
        
        input("\nНажмите Enter для возврата в меню...")

def main():
    game = Battleship()
    game.play()

if __name__ == "__main__":
    main()