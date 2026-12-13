"""Связка asyncio с окном Ursina.

Главный цикл принадлежит Ursina, поэтому asyncio мы «крутим» сами: каждый кадр
tick() даёт asyncio сделать один шаг. Строка `await asyncio.sleep(0)` внутри
анимации означает «подожди до следующего кадра».
"""
import asyncio
import logging

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)


def spawn(coroutine):
    """Запускает корутину в фоне (не ждём её). Ошибки пишем в лог, а не теряем."""
    task = loop.create_task(coroutine)
    task.add_done_callback(report_error)
    return task


def report_error(task):
    if not task.cancelled() and task.exception() is not None:
        logging.error("Ошибка в фоновой задаче", exc_info=task.exception())


def tick():
    """Вызывать каждый кадр: один шаг asyncio."""
    loop.call_soon(loop.stop)
    loop.run_forever()


def run_and_wait(coroutine):
    """Выполняет корутину и ждёт результат (только до запуска окна и при выходе)."""
    return loop.run_until_complete(coroutine)
