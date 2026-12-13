"""Показ решения по шагам: ход вперёд, ход назад, автопроигрывание."""
import asyncio

from rubik.cube import apply_moves, invert_move


class Player:
    """view - 3D-кубик (или любой объект с методами set_state и animate_move).
    on_change() вызывается, когда что-то изменилось и надо обновить экран.
    on_step(номер) вызывается после каждого хода - чтобы сохранить прогресс."""

    def __init__(self, view, on_change, on_step):
        self.view = view
        self.on_change = on_change
        self.on_step = on_step
        self.start_state = ""   # кубик до первого хода
        self.moves = []         # все ходы решения
        self.index = 0          # сколько ходов уже сделано
        self.busy = False       # сейчас идёт анимация хода
        self.playing = False    # включено автопроигрывание

    def loaded(self):
        return self.start_state != ""

    def can_forward(self):
        return self.loaded() and self.index < len(self.moves)

    def can_back(self):
        return self.loaded() and self.index > 0

    def state(self):
        """Кубик после index сделанных ходов."""
        return apply_moves(self.start_state, self.moves[:self.index])
    
    def load(self, start_state, moves, index=0):
        """Загружает решение; index - с какого хода продолжить."""
        self.playing = False
        self.start_state = start_state
        self.moves = moves
        self.index = min(index, len(moves))
        self.view.set_state(self.state())
        self.on_change()

    def unload(self):
        self.playing = False
        self.start_state = ""
        self.moves = []
        self.index = 0
        self.on_change()

    async def step(self, direction):
        """Один ход: direction = 1 вперёд, direction = -1 назад."""
        if self.busy:
            return
        if direction == 1 and not self.can_forward():
            return
        if direction == -1 and not self.can_back():
            return

        if direction == 1:
            move = self.moves[self.index]
        else:
            move = invert_move(self.moves[self.index - 1])

        self.busy = True
        self.on_change()
        try:
            await self.view.animate_move(move)
            self.index += direction
        finally:
            self.busy = False
            self.view.set_state(self.state())  # после хода показываем точное состояние
            self.on_change()
        self.on_step(self.index)

    async def autoplay(self):
        """Делает ходы один за другим, пока не кончатся или пока не нажали «Стоп»."""
        if self.playing:
            return
        self.playing = True
        self.on_change()
        while self.playing and self.can_forward():
            await self.step(1)
            await asyncio.sleep(0.2)
        self.playing = False
        self.on_change()

    def stop(self):
        """Отмена автопроигрывания: текущий ход доигрывается, следующий не начнётся."""
        self.playing = False
