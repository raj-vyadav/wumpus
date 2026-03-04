from flask import Flask, render_template, jsonify, request
import random

app = Flask(__name__)

SIZE = 4

game_state = {}


def random_cell(exclude=[]):
    while True:
        cell = {"x": random.randint(0, SIZE-1), "y": random.randint(0, SIZE-1)}
        if cell not in exclude:
            return cell


def init_game():
    global game_state
    player_start = {"x": 0, "y": 0}

    wumpus = random_cell([player_start])
    gold = random_cell([player_start, wumpus])
    pit1 = random_cell([player_start, wumpus, gold])
    pit2 = random_cell([player_start, wumpus, gold, pit1])

    game_state = {
        "player": player_start,
        "wumpus": wumpus,
        "gold": gold,
        "pits": [pit1, pit2],
        "gameOver": False,
        "message": "",
        "percepts": []
    }

def get_neighbors(x, y):
    neighbors = []
    if x > 0: neighbors.append({"x": x-1, "y": y})
    if x < SIZE-1: neighbors.append({"x": x+1, "y": y})
    if y > 0: neighbors.append({"x": x, "y": y-1})
    if y < SIZE-1: neighbors.append({"x": x, "y": y+1})
    return neighbors

def get_percepts():
    percepts = []
    px = game_state["player"]["x"]
    py = game_state["player"]["y"]
    neighbors = get_neighbors(px, py)

    for n in neighbors:
        if n == game_state["wumpus"]:
            percepts.append("Stench")

    for pit in game_state["pits"]:
        for n in neighbors:
            if n == pit:
                percepts.append("Breeze")

    if game_state["player"] == game_state["gold"]:
        percepts.append("Glitter")

    return percepts

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/init", methods=["GET"])
def start():
    init_game()
    return jsonify(game_state)

@app.route("/move", methods=["POST"])
def move():
    if game_state["gameOver"]:
        return jsonify(game_state)

    direction = request.json["direction"]
    player = game_state["player"]

    if direction == "up" and player["x"] > 0:
        player["x"] -= 1
    if direction == "down" and player["x"] < SIZE - 1:
        player["x"] += 1
    if direction == "left" and player["y"] > 0:
        player["y"] -= 1
    if direction == "right" and player["y"] < SIZE - 1:
        player["y"] += 1

    # Check outcomes
    if player == game_state["wumpus"]:
        game_state["gameOver"] = True
        game_state["message"] = "💀 Eaten by Wumpus!"
    elif player in game_state["pits"]:
        game_state["gameOver"] = True
        game_state["message"] = "💀 Fell into a Pit!"
    elif player == game_state["gold"]:
        game_state["gameOver"] = True
        game_state["message"] = "🏆 Found the Gold!"

    game_state["percepts"] = get_percepts()
    return jsonify(game_state)

if __name__ == "__main__":
    init_game()
    app.run(debug=True)
