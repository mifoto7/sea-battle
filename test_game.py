from game_logic import Game, ShotResult

if __name__ == "__main__":
    game = Game(size=10)

    # Печатаем начальные поля (для отладки)
    game.debug_print()

    # Имитируем нескол��ко ходов
    moves = [(0, 0), (0, 1), (5, 5), (3, 7)]
    player = 1

    for (r, c) in moves:
        print(f"Player {player} shoots at ({r}, {c})")
        result, extra = game.make_move(player, r, c)
        print("Result:", result, "Extra:", extra)
        print("Current player now:", game.current_player, "Is over:", game.is_over, "Winner:", game.winner)
        print("-" * 40)
        # меняем игрока только, если игра не кончилась
        if game.is_over:
            break
        player = game.current_player

    # Ещё раз можем посмотреть на поля
    game.debug_print()