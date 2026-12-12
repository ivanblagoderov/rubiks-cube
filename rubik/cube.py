
import random

FACES = "URFDLB"
SOLVED = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
CENTERS = [4, 13, 22, 31, 40, 49]  # static 
COLOR_NAMES = {
    "U": "белый",
    "R": "красный",
    "F": "зелёный",
    "D": "жёлтый",
    "L": "оранжевый",
    "B": "синий",
}

#направление грани: x - вправо, y - вверх, z - к наблюдателю
NORMALS = {
    "U": (0, 1, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
    "D": (0, -1, 0),
    "L": (-1, 0, 0),
    "B": (0, 0, -1),
}

TURNS = {
    "U": [
        6, 3, 0, 7, 4, 1, 8, 5, 2, 45, 46, 47, 12, 13, 14, 15, 16, 17,
        9, 10, 11, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35,
        18, 19, 20, 39, 40, 41, 42, 43, 44, 36, 37, 38, 48, 49, 50, 51, 52, 53,
    ],
    "R": [
        0, 1, 20, 3, 4, 23, 6, 7, 26, 15, 12, 9, 16, 13, 10, 17, 14, 11,
        18, 19, 29, 21, 22, 32, 24, 25, 35, 27, 28, 51, 30, 31, 48, 33, 34, 45,
        36, 37, 38, 39, 40, 41, 42, 43, 44, 8, 46, 47, 5, 49, 50, 2, 52, 53,
    ],
    "F": [
        0, 1, 2, 3, 4, 5, 44, 41, 38, 6, 10, 11, 7, 13, 14, 8, 16, 17,
        24, 21, 18, 25, 22, 19, 26, 23, 20, 15, 12, 9, 30, 31, 32, 33, 34, 35,
        36, 37, 27, 39, 40, 28, 42, 43, 29, 45, 46, 47, 48, 49, 50, 51, 52, 53,
    ],
    "D": [
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 24, 25, 26,
        18, 19, 20, 21, 22, 23, 42, 43, 44, 33, 30, 27, 34, 31, 28, 35, 32, 29,
        36, 37, 38, 39, 40, 41, 51, 52, 53, 45, 46, 47, 48, 49, 50, 15, 16, 17,
    ],
    "L": [
        53, 1, 2, 50, 4, 5, 47, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17,
        0, 19, 20, 3, 22, 23, 6, 25, 26, 18, 28, 29, 21, 31, 32, 24, 34, 35,
        42, 39, 36, 43, 40, 37, 44, 41, 38, 45, 46, 33, 48, 49, 30, 51, 52, 27,
    ],
    "B": [
        11, 14, 17, 3, 4, 5, 6, 7, 8, 9, 10, 35, 12, 13, 34, 15, 16, 33,
        18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 36, 39, 42,
        2, 37, 38, 1, 40, 41, 0, 43, 44, 51, 48, 45, 52, 49, 46, 53, 50, 47,
    ],
}


def apply_move(state, move):
    table = TURNS[move[0]]
    if move.endswith("2"):
        times = 2
    elif move.endswith("'"):
        times = 3
    else:
        times = 1
    for _ in range(times):
        state = "".join(state[i] for i in table)
    return state


def apply_moves(state, moves):
    if isinstance(moves, str):
        moves = moves.split()
    for move in moves:
        state = apply_move(state, move)
    return state


def invert_move(move):
    if move.endswith("2"):
        return move
    if move.endswith("'"):
        return move[0]
    return (move + "'")


def random_scramble(length=20):
    moves = []
    last_face = ""
    for _ in range(length):
        allowed_faces = []
        for face in FACES:
            if face != last_face:
                allowed_faces.append(face)
        face = random.choice(allowed_faces)
        moves.append(face + random.choice(["", "2", "'"]))
        last_face = face
    return moves


def sticker_place(index):
    #U - верх, R - право, F - перед, D - низ, L - лево, B - зад
    face = FACES[index // 9]
    row = (index % 9) // 3
    col = index % 3
    if face == "U":
        place = (col - 1, 1, row - 1)
    elif face == "R":
        place = (1, 1 - row, 1 - col)
    elif face == "F":
        place = (col - 1, 1 - row, 1)
    elif face == "D":
        place = (col - 1, -1, 1 - row)
    elif face == "L":
        place = (-1, 1 - row, col - 1)
    else:  # B
        place = (1 - col, 1 - row, -1)
    normal = NORMALS[face]
    return place, normal
