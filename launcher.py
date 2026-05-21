# launcher.py
import os
import sys
import traceback

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def launch_game(game_module_name, game_number):
    """Безопасный запуск игры с обработкой ошибок"""
    try:
        clear_screen()
        print(f"🚀 Загрузка игры {game_number}...")
        
        game_module = __import__(f"games.{game_module_name}", fromlist=['main'])
        
        if hasattr(game_module, 'main'):
            game_module.main()
        else:
            if hasattr(game_module, 'Game'):
                game = game_module.Game()
                game.run()
            else:
                print(f"❌ Ошибка: В игре {game_module_name} нет функции main()")
                input("\nНажмите Enter для возврата...")
                
    except ImportError as e:
        print(f"❌ Игра {game_module_name} не найдена!")
        print(f"   Ошибка: {e}")
        input("\nНажмите Enter для возврата...")
        
    except Exception as e:
        print(f"❌ Ошибка при запуске {game_module_name}:")
        print(f"   {type(e).__name__}: {e}")
        traceback.print_exc()
        input("\nНажмите Enter для возврата...")

def main_menu():
    games_dict = {
        '1': ('tic_tac_toe', 'Крестики-нолики'),
        '2': ('snake', 'Змейка'),
        '3': ('memory_match', 'Память'),
        '4': ('number_guess', 'Угадай число'),
        '5': ('tanks_2d', 'Танки 2Д'),
        '6': ('zombies_survivor', 'Зомби 2D Сурвайвер'),
        '7': ('kingdoms_war', 'Kingdoms War'),
        '8': ('tnt', 'TNT'),
        '9': ('zombies_2d', 'Зомби 2D классика'),
        '10': ('pong', 'Пинг-понг'),
        '11': ('tetris', 'Тетрис'),
        '12': ('racing', 'Гонки'),
        '13': ('flappy_bird', 'Flappy Bird'),
        '14': ('hangman', 'Виселица'),
        '15': ('battleship', 'Морской бой'),
        '16': ('survival_open_world', 'Выживание'),
        '17': ('tower_defense', 'Защита башни'),
        '18': ('necromancer_story', 'История некроманта'),
        '19': ('dark_forest', 'Тёмный лес'),
        '20': ('war_game', 'Война (RTS)'),
        '21': ('horror_mansion', 'Проклятый особняк'),
        '22': ('stick_war_legacy', 'Stick War Legacy'),
        '23': ('risk_global', 'RISK'),
        '24': ('craftworld', 'CraftWorld'),
        '25': ('among_us', 'Among Us'),
        '26': ('dont_starve', "Don't Starve"),
        '27': ('ninja_village', 'Ninja Village'),
        '28': ('ninja_village2', 'Ninja Village 2'),
        '29': ('undertale_style', 'UNDERTALE STYLE'),
    }
    
    while True:
        clear_screen()
        print("🎮 СБОРНИК МИНИ-ИГР KYKAREK_GAMES")
        print("=" * 40)
        print("1. Крестики-нолики")
        print("2. Змейка (pygame)")
        print("3. Память (tkinter)")
        print("4. Угадай число")
        print("5. Танки 2Д")
        print("6. Зомби 2D Сурвайвер")
        print("7. Kingdoms War")
        print("8. TNT")
        print("9. Зомби 2D (классика)")
        print("10. Пинг-понг")
        print("11. Тетрис")
        print("12. Гонки")
        print("13. Flappy Bird")
        print("14. Виселица")
        print("15. Морской бой")
        print("16. 🏕️ ВЫЖИВАНИЕ")
        print("17. 🗼 ЗАЩИТА БАШНИ")
        print("18. 🧙‍♂️ НЕКРОМАНТ")
        print("19. 🌲 ТЁМНЫЙ ЛЕС")
        print("20. ⚔️ ВОЙНА")
        print("21. 👻 ПРОКЛЯТЫЙ ОСОБНЯК")
        print("22. ⚔️ STICK WAR LEGACY")
        print("23. 🌍 RISK")
        print("24. ⛏️ CRAFTWORLD")
        print("25. 🚀 AMONG US")
        print("26. 🔥 DON'T STARVE")
        print("27. 🥷 NINJA VILLAGE")
        print("28. 🥷 NINJA VILLAGE 2")
        print("29. 💖 UNDERTALE STYLE")
        print("0. Выход")
        print("-" * 40)
        choice = input("Выберите игру (0-29): ").strip()
        
        if choice == '0':
            print("👋 До встречи!")
            break
        elif choice in games_dict:
            module_name = games_dict[choice][0]
            launch_game(module_name, choice)
        else:
            print("❌ Неверный выбор!")
            input("Нажмите Enter...")

if __name__ == "__main__":
    main_menu()