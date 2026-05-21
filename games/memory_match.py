# games/memory_match.py# games/memory_match.py
import tkinter as tk
import random

class MemoryGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Память: Найди пары")
        self.root.resizable(False, False)
        self.cards = []
        self.flipped = []
        self.matches = 0
        self.moves = 0
        self.timer = 0
        self.timer_running = False
        self.create_board()

    def create_board(self):
        symbols = ['🍎', '🍌', '🍒', '🍓', '🍇', '🍊', '🍋', '🍉'] * 2
        random.shuffle(symbols)
        self.cards = symbols

        frame = tk.Frame(self.root)
        frame.pack(pady=10)
        self.buttons = []

        for i in range(8):
            row = []
            for j in range(4):
                btn = tk.Button(
                    frame,
                    text='?',
                    width=6,
                    height=3,
                    font=('Arial', 16),
                    command=lambda idx=i*4+j: self.flip_card(idx)
                )
                btn.grid(row=i, column=j, padx=2, pady=2)
                row.append(btn)
            self.buttons.append(row)

        self.info_label = tk.Label(self.root, text="Ходов: 0 | Найдено: 0/8", font=("Arial", 12))
        self.info_label.pack()

        self.timer_label = tk.Label(self.root, text="Время: 0s", font=("Arial", 12))
        self.timer_label.pack()

        self.start_timer()

    def start_timer(self):
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        if self.timer_running:
            self.timer_label.config(text=f"Время: {self.timer}s")
            self.timer += 1
            self.root.after(1000, self.update_timer)

    def flip_card(self, idx):
        if len(self.flipped) == 2:
            return
        if idx in self.flipped:
            return

        self.flipped.append(idx)
        self.buttons[idx//4][idx%4].config(text=self.cards[idx], state="disabled")

        if len(self.flipped) == 2:
            self.root.after(800, self.check_match)

    def check_match(self):
        idx1, idx2 = self.flipped
        self.flipped = []
        self.moves += 1

        if self.cards[idx1] == self.cards[idx2]:
            self.matches += 1
            self.buttons[idx1//4][idx1%4].config(bg="lightgreen")
            self.buttons[idx2//4][idx2%4].config(bg="lightgreen")
            if self.matches == 8:
                self.timer_running = False
                self.info_label.config(text=f"🏆 Победа! За {self.moves} ходов и {self.timer} сек.")
                self.root.after(2000, self.restart)
        else:
            self.buttons[idx1//4][idx1%4].config(text="?", state="normal")
            self.buttons[idx2//4][idx2%4].config(text="?", state="normal")

        self.info_label.config(text=f"Ходов: {self.moves} | Найдено: {self.matches}/8")

    def restart(self):
        # Очищаем всё и пересоздаём
        for widget in self.root.winfo_children():
            widget.destroy()
        self.__init__(self.root)


def main():
    root = tk.Tk()
    game = MemoryGame(root)
    root.mainloop()
