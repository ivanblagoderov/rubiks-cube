"""3D-кубик на Ursina.

Устройство: 26 деталей (маленьких кубиков), на них 54 цветные наклейки.
Номер наклейки совпадает с номером в строке состояния (см. cube.py).

Анимация хода: детали нужного слоя временно «цепляем» к невидимой оси (pivot),
плавно крутим её на 90 градусов, потом всё возвращаем на места и перекрашиваем
наклейки по новому состоянию. Кубик после поворота выглядит так же, как после
перекраски, поэтому скачка не видно.

Оси в модели: z - К нам. В Ursina z - ОТ нас. Поэтому z меняет знак (to_world).
"""
import asyncio
import sys
import time

from ursina import Entity, Shader, Vec3, color, destroy

from rubik.cube import NORMALS, sticker_place

TURN_SIGN = 1  # если повороты идут в обратную сторону - поставить -1

# Простой цвет наклейки для старого профиля OpenGL на macOS.
MAC_STICKER_SHADER = Shader(
    language=Shader.GLSL,
    vertex="""#version 120
    uniform mat4 p3d_ModelViewProjectionMatrix;
    attribute vec4 p3d_Vertex;
    void main() {
        gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    }
    """,
    fragment="""#version 120
    uniform vec4 p3d_ColorScale;
    void main() {
        gl_FragColor = p3d_ColorScale;
    }
    """,
)

STICKER_COLORS = {
    "U": color.hex("#f5f5f5"),  # белый
    "R": color.hex("#d62828"),  # красный
    "F": color.hex("#2a9d3f"),  # зелёный
    "D": color.hex("#ffd60a"),  # жёлтый
    "L": color.hex("#f77f00"),  # оранжевый
    "B": color.hex("#1d4ed8"),  # синий
}


def to_world(v):
    return Vec3(v[0], v[1], -v[2])


class CubeView(Entity):
    def __init__(self, click_action):
        super().__init__()
        self._click_action = click_action  # вызывается как click_action(номер_наклейки)
        self._cubies = {}                  # (x, y, z) -> деталь
        self._stickers = []                # наклейки по номерам 0..53

        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    if (x, y, z) == (0, 0, 0):
                        continue  # в центре кубика детали нет
                    cubie = Entity(parent=self, position=to_world((x, y, z)))
                    Entity(parent=cubie, model="cube", color=color.black, scale=0.96)
                    self._cubies[(x, y, z)] = cubie

        for index in range(54):
            place, normal = sticker_place(index)
            n = to_world(normal)
            # наклейка - тонкая коробка: тонкая вдоль нормали, широкая в остальных осях
            size = Vec3(0.04 if n.x else 0.86, 0.04 if n.y else 0.86, 0.04 if n.z else 0.86)
            sticker = Entity(parent=self._cubies[place], model="cube",
                             position=n * 0.5, scale=size, collider="box")
            if sys.platform == "darwin":
                sticker.shader = MAC_STICKER_SHADER
            sticker.on_click = lambda i=index: self._click_action(i)
            self._stickers.append(sticker)

    def set_state(self, state):
        """Перекрашивает все наклейки по строке состояния."""
        for index, letter in enumerate(state):
            self._stickers[index].color = STICKER_COLORS.get(letter, color.gray)

    async def animate_move(self, move, duration=0.35):
        """Плавно прокручивает один ход."""
        nx, ny, nz = NORMALS[move[0]]
        if move.endswith("2"):
            angle, duration = 180, duration * 1.5
        elif move.endswith("'"):
            angle = -90
        else:
            angle = 90

        # детали, которые лежат в повёрнутом слое
        layer = [cubie for (x, y, z), cubie in self._cubies.items()
                 if x * nx + y * ny + z * nz == 1]
        axis = Vec3(nx, ny, nz)

        pivot = Entity(parent=self)
        for cubie in layer:
            cubie.parent = pivot
        try:
            start = time.perf_counter()
            while True:
                part = min((time.perf_counter() - start) / duration, 1.0)
                smooth = part * part * (3 - 2 * part)  # плавный старт и остановка
                pivot.rotation = axis * (angle * TURN_SIGN * smooth)
                if part >= 1.0:
                    break
                await asyncio.sleep(0)  # до следующего кадра
        finally:
            pivot.rotation = Vec3(0, 0, 0)
            for cubie in layer:
                cubie.parent = self
            destroy(pivot)
