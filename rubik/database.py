
import time

import aiosqlite


class Database:
    def __init__(self, path):
        self.path = path
        self.conn = None

    async def connect(self):
        self.path.parent.mkdir(exist_ok=True)
        self.conn = await aiosqlite.connect(self.path)
        await self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS combinations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS solutions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                combination_id INTEGER NOT NULL UNIQUE,
                moves TEXT NOT NULL,
                created REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS progress (
                solution_id INTEGER PRIMARY KEY,
                step INTEGER NOT NULL,
                updated REAL NOT NULL
            );
        """)
        await self.conn.commit()

    async def close(self):
        await self.conn.close()

    async def save_combination(self, state):
        await self.conn.execute("INSERT OR IGNORE INTO combinations (state) VALUES (?)", (state,))
        await self.conn.commit()
        cursor = await self.conn.execute("SELECT id FROM combinations WHERE state = ?", (state,))
        row = await cursor.fetchone()
        return row[0]

    async def get_solution(self, combination_id):
        cursor = await self.conn.execute(
            "SELECT id, moves FROM solutions WHERE combination_id = ?", (combination_id,))
        row = await cursor.fetchone()
        if row is None:
            return None
        return row[0], row[1].split()

    async def save_solution(self, combination_id, moves):
        await self.conn.execute(
            "INSERT OR REPLACE INTO solutions (combination_id, moves, created) VALUES (?, ?, ?)",
            (combination_id, " ".join(moves), time.time()))
        await self.conn.commit()
        cursor = await self.conn.execute(
            "SELECT id FROM solutions WHERE combination_id = ?", (combination_id,))
        row = await cursor.fetchone()
        return row[0]

    async def save_progress(self, solution_id, step):
        await self.conn.execute(
            "INSERT OR REPLACE INTO progress (solution_id, step, updated) VALUES (?, ?, ?)",
            (solution_id, step, time.time()))
        await self.conn.commit()

    async def get_progress(self, solution_id):
        cursor = await self.conn.execute(
            "SELECT step FROM progress WHERE solution_id = ?", (solution_id,))
        row = await cursor.fetchone()
        return row[0] if row else 0

    async def get_history(self, limit=4):
        cursor = await self.conn.execute("""
            SELECT s.id, c.state, s.moves, COALESCE(p.step, 0)
            FROM solutions s
            JOIN combinations c ON c.id = s.combination_id
            LEFT JOIN progress p ON p.solution_id = s.id
            ORDER BY COALESCE(p.updated, s.created) DESC
            LIMIT ?""", (limit,))
        rows = await cursor.fetchall()
        return [(row[0], row[1], row[2].split(), row[3]) for row in rows]
