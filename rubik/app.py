
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ursina import EditorCamera, Entity
from rubik.async_loop import run_and_wait, spawn, tick
from rubik.cube import CENTERS, SOLVED, apply_moves, random_scramble
from rubik.database import Database
from rubik.gui.cube_view import CubeView
from rubik.gui.interface import HISTORY_SIZE, Interface, create_window, moves_word
from rubik.player import Player
from rubik.solver import SolveError, find_solution
from rubik.validation import validate

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "rubik_simple.db"


class Pump(Entity):

    def update(self):
        tick()


class Keys(Entity):

    def __init__(self, app):
        super().__init__()
        self.app = app

    def input(self, key):
        if key == "right arrow":
            self.app.on_forward()
        elif key == "left arrow":
            self.app.on_back()
        elif key == "space":
            self.app.on_auto()


class App(Interface):
    def __init__(self, db, pool):
        self.db = db
        self.pool = pool            
        self.state = SOLVED         # кубик к-й ввёл пользователь
        self.brush = "U"            # выбранный цвет 
        self.mode = "input"         # input - ввод, solution - показ решения
        self.solving = False   
        self.solution_id = None     # id показываемого решения 

        self.view = CubeView(self.on_sticker_click)
        self.view.set_state(self.state)
        camera = EditorCamera()  # правая кнопка мыши - вращать, колесо - масштаб
        camera.rotation = (25, -35, 0)

        self.player = Player(self.view, self.refresh_playback, self.on_step)
        self.build_ui()
        self.refresh_palette()
        self.refresh_playback()
        spawn(self.refresh_history())

    async def refresh_history(self):
        history = await self.db.get_history(HISTORY_SIZE)
        self.show_history(history)


    def on_palette(self, face):
        self.brush = face
        self.refresh_palette()

    def on_sticker_click(self, index):
        if self.mode != "input" or self.solving:
            self.say("Чтобы изменить кубик, нажмите «К вводу».")
        elif index in CENTERS:
            self.say("Центральные наклейки менять нельзя - по ним определяется сторона.")
        else:
            self.state = self.state[:index] + self.brush + self.state[index + 1:]
            self.view.set_state(self.state)
            self.say("")

    def on_reset(self):
        self.state = SOLVED
        self.on_to_input()

    def on_scramble(self):
        self.state = apply_moves(SOLVED, random_scramble(20))
        self.on_to_input()

    def on_to_input(self):
        if self.solving or self.player.busy:
            return
        self.player.unload()
        self.mode = "input"
        self.solution_id = None
        self.view.set_state(self.state)
        self.say("")
        self.refresh_playback()


    def on_solve(self):
        if self.solving or self.player.busy:
            return
        errors = validate(self.state)
        if errors:
            self.say("\n".join(errors), error=True)
            return
        self.player.unload()
        self.mode = "input"
        self.solving = True
        self.say("Ищем решение...\n(первый раз может занять до минуты)")
        spawn(self.solve_task(self.state))

    async def solve_task(self, state):
        try:
            solution_id, moves, from_db = await find_solution(self.db, state, self.pool)
            progress = await self.db.get_progress(solution_id)
        except SolveError as error:
            self.say(str(error), error=True)
            return
        except Exception as error:  
            self.say(f"Ошибка: {error}", error=True)
            return
        finally:
            self.solving = False

        self.solution_id = solution_id
        self.mode = "solution"
        self.player.load(state, moves, progress)
        where = " (взято из базы)" if from_db else ""
        self.say(f"Решение: {moves_word(len(moves))}{where}")
        await self.refresh_history()


    def on_forward(self):
        spawn(self.player.step(1))

    def on_back(self):
        spawn(self.player.step(-1))

    def on_auto(self):
        if self.player.playing:
            self.player.stop()
            self.refresh_playback()
        else:
            spawn(self.player.autoplay())

    def on_step(self, index):   
        if self.solution_id is not None:
            spawn(self.save_progress(self.solution_id, index))

    async def save_progress(self, solution_id, index):
        await self.db.save_progress(solution_id, index)
        await self.refresh_history()

    def open_history(self, item):  # continue from last stop
        if self.solving or self.player.busy:
            return
        solution_id, state, moves, step = item
        self.state = state
        self.solution_id = solution_id
        self.mode = "solution"
        self.player.load(state, moves, step)
        self.say("Открыто из истории.")


def run():
    db = Database(DB_PATH)
    run_and_wait(db.connect())
    pool = ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"))

    app = create_window()
    my_app = App(db, pool)
    Pump()
    Keys(my_app)
    try:
        app.run()
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
        run_and_wait(db.close())
