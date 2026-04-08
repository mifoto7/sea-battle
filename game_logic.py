import random
from enum import Enum


class CellState(Enum):
    EMPTY = 0      # пусто, по этой клетке ещё не стреляли
    SHIP = 1       # тут стоит корабль
    MISS = 2       # сюда стреляли, но мимо
    HIT = 3        # сюда попали по кораблю


class ShotResult(Enum):
    ALREADY_SHOT = "already_shot"
    MISS = "miss"
    HIT = "hit"
    SANK = "sank"
    WIN = "win"


class Board:
    def __init__(self, size=10):
        self.size = size
        # поле size x size, изначально EMPTY
        self.grid = [[CellState.EMPTY for _ in range(size)] for _ in range(size)]
        # корабли храним как список списков координат [(r, c), ...]
        self.ships = []

    def in_bounds(self, row, col):
        return 0 <= row < self.size and 0 <= col < self.size

    def can_place_ship(self, ship_cells):
        """Проверяем, можно ли поставить корабль в эти клетки (не выходят за границы, не пересекаются с другими)."""
        for (r, c) in ship_cells:
            if not self.in_bounds(r, c):
                return False
            if self.grid[r][c] != CellState.EMPTY:
                return False
        return True

    def place_ship(self, length):
        """Пытаемся случайно разместить один корабль указанной длины."""
        # Простая стратегия: случайно выбираем горизонтально/вертикально и позицию,
        # пока не найдём подходящую.
        while True:
            horizontal = random.choice([True, False])
            if horizontal:
                row = random.randint(0, self.size - 1)
                col_start = random.randint(0, self.size - length)
                ship_cells = [(row, col_start + i) for i in range(length)]
            else:
                col = random.randint(0, self.size - 1)
                row_start = random.randint(0, self.size - length)
                ship_cells = [(row_start + i, col) for i in range(length)]

            if self.can_place_ship(ship_cells):
                for (r, c) in ship_cells:
                    self.grid[r][c] = CellState.SHIP
                self.ships.append(ship_cells)
                break

    def place_ships_random(self):
        """Расставляем корабли случайным образом.
        Можно упростить набор кораблей, чтобы не мучиться.
        Классический набор: 1x4, 2x3, 3x2, 4x1
        """
        # Для простоты можно сделать классический набор
        ship_lengths = [4, 3, 3, 2, 2, 2, 1, 1, 1]
        for length in ship_lengths:
            self.place_ship(length)

    def all_ships_sunk(self):
        """Проверяем, не потоплены ли все корабли."""
        for ship in self.ships:
            for (r, c) in ship:
                if self.grid[r][c] == CellState.SHIP:
                    return False
        return True

    def _ship_cells_for(self, row, col):
        """Находим корабль, которому принадлежит клетка (row, col). Возвращаем список клеток корабля или None."""
        for ship in self.ships:
            if (row, col) in ship:
                return ship
        return None

    def shoot(self, row, col):
        """Обработка выстрела по клетке (row, col). Возвращает ShotResult."""
        if not self.in_bounds(row, col):
            # Можно кидать исключение, но для простоты пока не будем
            return ShotResult.MISS

        if self.grid[row][col] in (CellState.MISS, CellState.HIT):
            return ShotResult.ALREADY_SHOT

        if self.grid[row][col] == CellState.EMPTY:
            self.grid[row][col] = CellState.MISS
            return ShotResult.MISS

        if self.grid[row][col] == CellState.SHIP:
            self.grid[row][col] = CellState.HIT
            ship_cells = self._ship_cells_for(row, col)
            # Проверяем, потоплен ли корабль
            sunk = True
            for (r, c) in ship_cells:
                if self.grid[r][c] == CellState.SHIP:
                    sunk = False
                    break

            if self.all_ships_sunk():
                return ShotResult.WIN
            elif sunk:
                return ShotResult.SANK
            else:
                return ShotResult.HIT


class Game:
    def __init__(self, size=10):
        # два поля: player1 стреляет по board2, player2 — по board1
        self.board1 = Board(size=size)
        self.board2 = Board(size=size)

        self.board1.place_ships_random()
        self.board2.place_ships_random()

        # начинаем с игрока 1
        self.current_player = 1
        self.is_over = False
        self.winner = None

    def make_move(self, player, row, col):
        """Игрок player делает ход по координатам (row, col).
        row, col — индексы 0..9.
        Возвращает (result: ShotResult, extra_info: dict)
        """
        if self.is_over:
            return ShotResult.MISS, {"error": "game_over"}

        if player != self.current_player:
            return ShotResult.MISS, {"error": "not_your_turn"}

        # Определяем, по какому полю стреляем
        if player == 1:
            target_board = self.board2
        else:
            target_board = self.board1

        result = target_board.shoot(row, col)

        if result == ShotResult.ALREADY_SHOT:
            # ход не меняем, пусть попробует ещё раз
            return result, {}

        # Если победа
        if result == ShotResult.WIN:
            self.is_over = True
            self.winner = player
            return result, {"winner": player}

        # Ход переходит другому игроку, если это не повторный выстрел по той же клетке
        if result in (ShotResult.MISS, ShotResult.HIT, ShotResult.SANK):
            self.current_player = 2 if self.current_player == 1 else 1

        return result, {}

    def debug_print(self):
        """Простая печать полей в консоль для отладки."""
        print("Board 1:")
        self._print_board(self.board1)
        print("Board 2:")
        self._print_board(self.board2)

    @staticmethod
    def _print_board(board: Board):
        size = board.size
        # Заголовок колонок
        header = "   " + " ".join([chr(ord('A') + i) for i in range(size)])
        print(header)
        for r in range(size):
            row_str = f"{r+1:2} "
            for c in range(size):
                cell = board.grid[r][c]
                if cell == CellState.EMPTY:
                    ch = "."
                elif cell == CellState.SHIP:
                    ch = "■"  # можно скрывать корабли, если нужно
                elif cell == CellState.MISS:
                    ch = "•"
                elif cell == CellState.HIT:
                    ch = "X"
                row_str += ch + " "
            print(row_str)
        print()