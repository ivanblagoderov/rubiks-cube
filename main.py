"""Запуск программы: python main.py"""


def main():
    # Ursina импортируется внутри функции: процесс-помощник (для решения)
    # заново импортирует этот файл, и окно с 3D ему не нужно.
    from rubik.gui.app import run
    run()


if __name__ == "__main__":
    main()
