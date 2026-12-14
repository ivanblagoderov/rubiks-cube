#проверка введенного кубика 
from rubik.cube import CENTERS, COLOR_NAMES, FACES

# угол сначала верх/низ, потом по часовой стрелке.
CORNERS = [(8, 9, 20), (6, 18, 38), (0, 36, 47), (2, 45, 11),
           (29, 26, 15), (27, 44, 24), (33, 53, 42), (35, 17, 51)]

CORNER_COLORS = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB"]

EDGES = [(5, 10), (7, 19), (3, 37), (1, 46), (32, 16), (28, 25),
         (30, 43), (34, 52), (23, 12), (21, 41), (50, 39), (48, 14)]

EDGE_COLORS = ["UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR"]


def find_corner(state, place):
    stickers = CORNERS[place]
    for turn in range(3):
        if state[stickers[turn]] in "UD":  # ищем наклейку верха или низа
            colors = state[stickers[turn]]
            colors += state[stickers[(turn + 1) % 3]]
            colors += state[stickers[(turn + 2) % 3]]
            if colors in CORNER_COLORS:
                return CORNER_COLORS.index(colors), turn
            return (None)
    return (None)


def find_edge(state, place):
    colors = state[EDGES[place][0]] + state[EDGES[place][1]]
    if colors in EDGE_COLORS:
        return EDGE_COLORS.index(colors), 0
    if colors[::-1] in EDGE_COLORS:
        return EDGE_COLORS.index(colors[::-1]), 1
    return None


def parity(order):
    # перестановка четная/нечетная 
    count = 0
    for i in range(len(order)):
        for j in range(i + 1, len(order)):
            if order[i] > order[j]:
                count += 1
    return count % 2


def validate(state):
    if len(state) != 54:
        return [f"В кубике должно быть 54 наклейки, а сейчас {len(state)}."]
    for letter in state:
        if letter not in FACES:
            return [f"Неизвестный цвет: {letter}."]

    errors = []
    for i, face in enumerate(FACES):
        if state[CENTERS[i]] != face:
            errors.append(f"Центр грани {face} должен быть {COLOR_NAMES[face]}.")
    for face in FACES:
        count = state.count(face)
        if count != 9:
            errors.append(f"Цвет «{COLOR_NAMES[face]}»: {count} наклеек вместо 9.")
    if len(errors) > 0:
        return errors

    corners = [find_corner(state, place) for place in range(8)]
    if None in corners:
        return ["Такого угла на кубике не бывает. Проверьте цвета в углах."]
    edges = [find_edge(state, place) for place in range(12)]
    if None in edges:
        return ["Такого ребра на кубике не бывает. Проверьте цвета на рёбрах."]

    corner_order = [piece for piece, turn in (corners)]
    edge_order = [piece for piece, flip in (edges)]
    if sorted(corner_order) != list(range(8)):
        return ["Ошибка. Проверьте цвета в углах."]
    if sorted(edge_order) != list(range(12)):
        return ["Ошибка. Проверьте цвета на рёбрах."]

    if sum(turn for piece, turn in corners) % 3 != 0:
        errors.append("Так кубик собрать нельзя. Проверьте углы.")
    if sum(flip for piece, flip in edges) % 2 != 0:
        errors.append("Так кубик собрать нельзя. Проверьте рёбра.")
    if parity(corner_order) != parity(edge_order):
        errors.append("Нарушена чётность: скорее всего, перепутаны две наклейки.")
    return errors
