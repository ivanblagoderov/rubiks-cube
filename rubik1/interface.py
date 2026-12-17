"""Окно Ursina, кнопки, палитра и подсказки."""
import sys
import textwrap

from ursina import Button, Entity, Text, Ursina, camera, color, window

from rubik.cube import COLOR_NAMES, FACES
from rubik.gui.cube_view import STICKER_COLORS

HISTORY_SIZE = 4

BACKGROUND = color.hex("#1e1f26")
BUTTON = color.hex("#3a3f52")
BUTTON_OFF = color.hex("#2a2d3a")
GREEN = color.hex("#2f9e44")
RED = color.hex("#ff6b6b")
DARK_TEXT_ON = ["U", "D", "L"]  # на этих цветах палитры подпись чёрная

FACE_NAMES = {"U": "верхнюю", "R": "правую", "F": "переднюю",
              "D": "нижнюю", "L": "левую", "B": "заднюю"}


def describe_move(move):
    """Ход словами: "R'" -> "Поверните правую грань на четверть оборота против часовой..."."""
    face = FACE_NAMES[move[0]]
    if move.endswith("2"):
        return f"Поверните {face} грань на пол-оборота (180°)"
    if move.endswith("'"):
        return f"Поверните {face} грань на четверть оборота против часовой стрелки"
    return f"Поверните {face} грань на четверть оборота по часовой стрелке"


def moves_word(n):
    """1 ход, 2 хода, 5 ходов."""
    if n % 10 == 1 and n % 100 != 11:
        return f"{n} ход"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} хода"
    return f"{n} ходов"


def wrap(text, width):
    """Переносит длинные строки (в Ursina сам текст не переносится)."""
    lines = [textwrap.fill(line, width, break_on_hyphens=False) for line in text.split("\n")]
    return "\n".join(lines)


def create_window():
    if sys.platform == "darwin":
        Entity.default_shader = None
        camera.overlay.set_shader_off()
    app = Ursina(title="Кубик Рубика - пошаговое решение", borderless=False)
    window.update_aspect_ratio()
    window.color = BACKGROUND
    window.exit_button.visible = False
    window.fps_counter.enabled = False
    return app


class Interface:
    def label(self, text, x, y, size=1.0, origin=(-0.5, 0.5), col=color.white):
        return Text(text=text, position=(x, y), origin=origin, scale=size, color=col)

    def button(self, text, x, y, width, height, action, col=BUTTON, text_col=color.white):
        b = Button(text=text or " ", position=(x, y), scale=(width, height),
                   color=col, text_color=text_col)
        b.on_click = action
        b.base_color = col
        return b

    def build_ui(self):
        self.label("ЛКМ - покрасить наклейку   ПКМ + мышь - вращать   колесо - масштаб",
                   0, 0.47, 0.8, (0, 0), color.light_gray)

        # левая колонка: ввод кубика
        self.label("1. Введите кубик", -0.75, 0.43, 1.1)
        self.label("Белый центр сверху,\nзелёный к себе", -0.75, 0.385, 0.8, col=color.light_gray)
        self.palette = {}
        for i, face in enumerate(FACES):
            text_col = color.black if face in DARK_TEXT_ON else color.white
            self.palette[face] = self.button(
                "", -0.65, 0.27 - i * 0.075, 0.18, 0.065,
                lambda f=face: self.on_palette(f), STICKER_COLORS[face], text_col)
        self.button("Собранный", -0.65, -0.22, 0.18, 0.06, self.on_reset)
        self.button("Перемешать", -0.65, -0.29, 0.18, 0.06, self.on_scramble)
        self.button("Решить", -0.65, -0.37, 0.18, 0.07, self.on_solve, GREEN)
        self.status = self.label("", -0.75, -0.43, 0.8)

        # правая колонка: решение
        self.label("2. Решение", 0.37, 0.43, 1.1)
        self.step_text = self.label("", 0.37, 0.35, 0.9)
        self.back_button = self.button("Назад", 0.46, -0.05, 0.18, 0.065, self.on_back)
        self.next_button = self.button("Дальше", 0.66, -0.05, 0.18, 0.065, self.on_forward)
        self.auto_button = self.button("Авто", 0.46, -0.13, 0.18, 0.065, self.on_auto)
        self.input_button = self.button("К вводу", 0.66, -0.13, 0.18, 0.065, self.on_to_input)

        self.label("История", 0.37, -0.21, 1.0)
        self.history_buttons = []
        for i in range(HISTORY_SIZE):
            b = self.button("", 0.56, -0.28 - i * 0.065, 0.36, 0.055, lambda: None, BUTTON_OFF)
            b.enabled = False
            self.history_buttons.append(b)

    # ---------- обновление экрана ----------

    def say(self, text, error=False):
        """Сообщение под кнопками слева."""
        self.status.text = wrap(text, 36)
        self.status.color = RED if error else color.white

    def refresh_palette(self):
        for face, b in self.palette.items():
            name = COLOR_NAMES[face].capitalize()
            b.text = f"[ {name} ]" if face == self.brush else name  # выбранный - в рамке

    def set_enabled(self, b, enabled):
        b.color = b.base_color if enabled else BUTTON_OFF

    def refresh_playback(self):
        p = self.player
        if not p.loaded():
            text = "Решения пока нет.\nВведите кубик и нажмите «Решить»."
        elif p.index < len(p.moves):
            move = p.moves[p.index]
            text = f"Ход {p.index + 1} из {len(p.moves)}:  {move}\n{describe_move(move)}"
        else:
            text = f"Кубик собран!\nВыполнено ходов: {p.index} из {len(p.moves)}"
        self.step_text.text = wrap(text, 30)

        self.auto_button.text = "Стоп" if p.playing else "Авто"
        self.set_enabled(self.back_button, p.can_back() and not p.busy)
        self.set_enabled(self.next_button, p.can_forward() and not p.busy)
        self.set_enabled(self.auto_button, p.playing or p.can_forward())
        self.set_enabled(self.input_button, self.mode == "solution")

    def show_history(self, history):
        for i, b in enumerate(self.history_buttons):
            if i < len(history):
                solution_id, state, moves, step = history[i]
                b.text = f"{moves_word(len(moves))}, сделано {step}/{len(moves)}"
                b.on_click = lambda item=history[i]: self.open_history(item)
                b.enabled = True
            else:
                b.enabled = False
