# games/tic_tac_toe.py
def print_board(board):
    for row in board:
        print(" | ".join(row))
        if row != board[-1]:
            print("-" * 9)

def check_winner(board, player):
    for i in range(3):
        if all(board[i][j] == player for j in range(3)) or all(board[j][i] == player for j in range(3)):
            return True
    if board[0][0] == board[1][1] == board[2][2] == player or board[0][2] == board[1][1] == board[2][0] == player:
        return True
    return False

def main():
    board = [[" " for _ in range(3)] for _ in range(3)]
    current_player = "X"
    for turn in range(9):
        print_board(board)
        print(f"Ход игрока {current_player}")
        try:
            row, col = map(int, input("Введите строку и столбец (0-2, через пробел): ").split())
            if board[row][col] != " ":
                print("Клетка занята!")
                continue
            board[row][col] = current_player
            if check_winner(board, current_player):
                print_board(board)
                print(f"🎉 Победил {current_player}!")
                return
            current_player = "O" if current_player == "X" else "X"
        except (ValueError, IndexError):
            print("Неверный ввод!")
    print_board(board)
    print("🤝 Ничья!")

if __name__ == "__main__":
    main()
