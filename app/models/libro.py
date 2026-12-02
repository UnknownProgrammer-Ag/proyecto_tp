import sqlite3
from typing import List, Optional

COLUMNAS = "id, nombre, ejemplares"


class LibroModel:
    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(f"SELECT {COLUMNAS} FROM libros ORDER BY id DESC")
        return cursor.fetchall()

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, libro_id: int) -> Optional[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(f"SELECT {COLUMNAS} FROM libros WHERE id = ?", (libro_id,))
        return cursor.fetchone()

    @staticmethod
    def search_by_nombre(conn: sqlite3.Connection, texto: str) -> List[sqlite3.Row]:

        cursor = conn.cursor()
        cursor.execute(
            f"SELECT {COLUMNAS} FROM libros WHERE nombre LIKE ? ORDER BY nombre",
            (f"%{texto}%",),
        )
        return cursor.fetchall()

    @staticmethod
    def create(conn: sqlite3.Connection, nombre: str, ejemplares: int) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO libros (nombre, ejemplares) VALUES (?, ?)",
            (nombre, ejemplares),
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def update(
        conn: sqlite3.Connection, libro_id: int, nombre: str, ejemplares: int
    ) -> bool:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE libros SET nombre = ?, ejemplares = ? WHERE id = ?",
            (nombre, ejemplares, libro_id),
        )
        conn.commit()
        return cursor.rowcount > 0

    @staticmethod
    def delete(conn: sqlite3.Connection, libro_id: int) -> bool:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM libros WHERE id = ?", (libro_id,))
        conn.commit()
        return cursor.rowcount > 0
