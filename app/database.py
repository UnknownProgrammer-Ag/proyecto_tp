import sqlite3
from typing import Generator

# Nombre del archivo SQLite del dominio Libreria.
# Se genera solo la primera vez que se llama a init_db().
DB_NAME = "libreria.db"


def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Crea las 4 tablas del modelo relacional si no existen.

    Entidad A: socios
    Entidad B: libros
    Cabecera transaccional: retiros
    Detalle transaccional (N a M descompuesta): detalle_retiro
    """
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS socios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                legajo TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                suspendido INTEGER NOT NULL DEFAULT 0 CHECK (suspendido IN (0, 1))
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS libros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                ejemplares INTEGER NOT NULL DEFAULT 0 CHECK (ejemplares >= 0)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS retiros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                socio_id INTEGER NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (socio_id) REFERENCES socios (id) ON DELETE RESTRICT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detalle_retiro (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                retiro_id INTEGER NOT NULL,
                libro_id INTEGER NOT NULL,
                ejemplares INTEGER NOT NULL CHECK (ejemplares > 0 AND ejemplares <= 2),
                FOREIGN KEY (retiro_id) REFERENCES retiros (id) ON DELETE CASCADE,
                FOREIGN KEY (libro_id) REFERENCES libros (id) ON DELETE RESTRICT,
                UNIQUE (retiro_id, libro_id)
            )
        """)

        conn.commit()
