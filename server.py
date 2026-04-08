from flask import Flask, request, jsonify, send_from_directory
from game_logic import Game, ShotResult

import random
import string

app = Flask(__name__)

# В памяти будем хранить все игры:
# game_id -> {"game": Game, "players": {1: player_token, 2: player_token}}
games = {}

def generate_game_id(length=4):
    # Простой код игры, например "A3F9"
    chars = string.ascii_uppercase + string.digits
    while True:
        game_id = "".join(random.choice(chars) for _ in range(length))
        if game_id not in games:
            return game_id

def generate_player_token(length=16):
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@app.route('/')
def index():
    # Отдаём статический HTML (фронтенд)
    return send_from_directory('static', 'index.html')


@app.route('/create-game', methods=['POST'])
def create_game():
    # создаём новую игру и регистрируем первого игрока
    game_id = generate_game_id()
    game = Game(size=10)
    player1_token = generate_player_token()

    games[game_id] = {
        "game": game,
        "players": {
            1: player1_token,
            2: None
        }
    }

    return jsonify({
        "game_id": game_id,
        "player_token": player1_token,
        "player_number": 1
    })


@app.route('/join-game', methods=['POST'])
def join_game():
    data = request.get_json()
    game_id = data.get("game_id")

    if not game_id or game_id not in games:
        return jsonify({"error": "game_not_found"}), 404

    game_entry = games[game_id]

    # Проверяем, не занят ли уже второй игрок
    if game_entry["players"][2] is not None:
        return jsonify({"error": "game_full"}), 400

    player2_token = generate_player_token()
    game_entry["players"][2] = player2_token

    return jsonify({
        "game_id": game_id,
        "player_token": player2_token,
        "player_number": 2
    })


def get_game_and_player(game_id, player_token):
    """Вспомогательная функция: достаём игру и номер игрока по токену."""
    if game_id not in games:
        return None, None, {"error": "game_not_found"}

    game_entry = games[game_id]
    players = game_entry["players"]

    player_number = None
    for num, token in players.items():
        if token == player_token:
            player_number = num
            break

    if player_number is None:
        return None, None, {"error": "invalid_player_token"}

    return game_entry["game"], player_number, None


@app.route('/state', methods=['GET'])
def state():
    """Вернуть состояние игры для конкретного игрока.
    Ожидаем query-параметры: game_id, player_token
    """
    game_id = request.args.get("game_id")
    player_token = request.args.get("player_token")

    game, player_number, error = get_game_and_player(game_id, player_token)
    if error:
        return jsonify(error), 400

    # Определяем, какие поля показывать:
    # - своё поле: можно показывать корабли,
    # - поле противника: только попадания/промахи.
    if player_number == 1:
        my_board = game.board1
        enemy_board = game.board2
    else:
        my_board = game.board2
        enemy_board = game.board1

    def board_to_view(board, hide_ships=False):
        view = []
        for r in range(board.size):
            row = []
            for c in range(board.size):
                cell = board.grid[r][c]
                if hide_ships and cell == cell.__class__.SHIP:
                    # скрываем корабли, отображаем как пусто
                    row.append("empty")
                else:
                    if cell.name.lower() == "ship":
                        row.append("ship")
                    elif cell.name.lower() == "empty":
                        row.append("empty")
                    elif cell.name.lower() == "miss":
                        row.append("miss")
                    elif cell.name.lower() == "hit":
                        row.append("hit")
                    else:
                        row.append("empty")
            view.append(row)
        return view

    response = {
        "current_player": game.current_player,
        "you_are": player_number,
        "is_over": game.is_over,
        "winner": game.winner,
        "my_board": board_to_view(my_board, hide_ships=False),
        "enemy_board": board_to_view(enemy_board, hide_ships=True),
    }

    return jsonify(response)


@app.route('/move', methods=['POST'])
def move():
    """Обработать выстрел.
    Ожидаем JSON: {game_id, player_token, row, col}
    row/col — индексы 0..9
    """
    data = request.get_json()
    game_id = data.get("game_id")
    player_token = data.get("player_token")
    row = data.get("row")
    col = data.get("col")

    if row is None or col is None:
        return jsonify({"error": "row_and_col_required"}), 400

    game, player_number, error = get_game_and_player(game_id, player_token)
    if error:
        return jsonify(error), 400

    result, extra = game.make_move(player_number, row, col)

    return jsonify({
        "result": result.value,
        "extra": extra,
        "current_player": game.current_player,
        "is_over": game.is_over,
        "winner": game.winner
    })


if __name__ == '__main__':
    # Для разработки удобно с debug=True
    app.run(host='0.0.0.0', port=8000, debug=True)