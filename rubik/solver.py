
import asyncio

from rubik.cube import SOLVED, apply_moves


class SolveError(Exception):
    pass


def solve_cube(state):

    if state == SOLVED:
        return []
    from rubik_solver import Cube, init_solver, solve  
    init_solver()  
    result = solve(Cube.from_string(state))
    if result is None:
        raise ValueError("решение не найдено")
    return result.split()


async def find_solution(db, state, pool=None, solve_function=solve_cube):
    
    combination_id = await db.save_combination(state)
    saved = await db.get_solution(combination_id)
    if saved is not None:
        solution_id, moves = saved
        return solution_id, moves, True

    loop = asyncio.get_running_loop()
    try:
        moves = await loop.run_in_executor(pool, solve_function, state)
    except Exception as error:
        raise SolveError(f"Не удалось найти решение: {error}")

    
    if apply_moves(state, moves) != SOLVED:
        raise SolveError("Найденное решение не собирает кубик.")

    solution_id = await db.save_solution(combination_id, moves)
    return solution_id, moves, False
