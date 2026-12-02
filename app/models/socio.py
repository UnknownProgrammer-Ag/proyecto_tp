import sqlite3
from typing import List, Optional

# Columnas que devolvemos siempre (evita SELECT * a ciegas).
COLUMNAS = "id, legajo, nombre, email, phone, suspendido"


class SocioModel:
    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(f"SELECT {COLUMNAS} FROM socios ORDER BY id DESC")
        return cursor.fetchall()

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, socio_id: int) -> Optional[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(f"SELECT {COLUMNAS} FROM socios WHERE id = ?", (socio_id,))
        return cursor.fetchone()

    @staticmethod
    def get_by_legajo(conn: sqlite3.Connection, legajo: str) -> Optional[sqlite3.Row]:
        """Busqueda UNIVOCA: el legajo es UNIQUE, devuelve 0 o 1 fila."""
        cursor = conn.cursor()
        cursor.execute(f"SELECT {COLUMNAS} FROM socios WHERE legajo = ?", (legajo,))
        return cursor.fetchone()

    @staticmethod
    def create(
        conn: sqlite3.Connection,
        legajo: str,
        nombre: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO socios (legajo, nombre, email, phone) VALUES (?, ?, ?, ?)",
            (legajo, nombre, email, phone),
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def set_suspendido(
        conn: sqlite3.Connection, socio_id: int, suspendido: bool
    ) -> bool:
        """Activa o desactiva un socio. Devuelve False si el id no existe."""
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE socios SET suspendido = ? WHERE id = ?",
            (1 if suspendido else 0, socio_id),
        )
        conn.commit()
        return cursor.rowcount > 0

    @staticmethod
    def delete(conn: sqlite3.Connection, socio_id: int) -> bool:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM socios WHERE id = ?", (socio_id,))
        conn.commit()
        return cursor.rowcount > 0
