import sqlite3
from typing import Dict, List

from app.models.errors import BusinessError

MAX_EJEMPLARES_POR_LIBRO = 2


class RetiroModel:
    @staticmethod
    def create_transaction(
        conn: sqlite3.Connection, socio_id: int, items: List[Dict]
    ) -> int:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, legajo, nombre, suspendido FROM socios WHERE id = ?",
                (socio_id,),
            )
            socio = cursor.fetchone()
            if socio is None:
                raise BusinessError(f"El socio {socio_id} no existe", 404)
            if socio["suspendido"] == 1:
                raise BusinessError(
                    f"El socio {socio['nombre']} (legajo {socio['legajo']}) esta suspendido y no puede retirar"
                )

            if not items:
                raise BusinessError("El retiro no tiene libros")

            libro_ids = [item["libro_id"] for item in items]
            if len(set(libro_ids)) != len(libro_ids):
                raise BusinessError("El mismo libro no puede repetirse en un retiro")

            total_ejemplares = 0
            detalle = []

            for item in items:
                libro_id = item["libro_id"]
                cantidad = item["ejemplares"]

                if cantidad < 1:
                    raise BusinessError("La cantidad de ejemplares debe ser mayor a 0")
                if cantidad > MAX_EJEMPLARES_POR_LIBRO:
                    raise BusinessError(
                        f"Maximo {MAX_EJEMPLARES_POR_LIBRO} ejemplares por libro"
                    )

                cursor.execute(
                    "SELECT nombre, ejemplares FROM libros WHERE id = ?", (libro_id,)
                )
                libro = cursor.fetchone()
                if libro is None:
                    raise BusinessError(f"El libro {libro_id} no existe", 404)
                if libro["ejemplares"] < cantidad:
                    raise BusinessError(
                        f"No hay ejemplares suficientes de '{libro['nombre']}' "
                        f"(disponibles: {libro['ejemplares']})"
                    )

                detalle.append({"libro_id": libro_id, "ejemplares": cantidad})
                total_ejemplares += cantidad

            cursor.execute(
                "INSERT INTO retiros (socio_id, total) VALUES (?, ?)",
                (socio_id, total_ejemplares),
            )
            retiro_id = cursor.lastrowid

            for fila in detalle:
                cursor.execute(
                    "INSERT INTO detalle_retiro (retiro_id, libro_id, ejemplares) VALUES (?, ?, ?)",
                    (retiro_id, fila["libro_id"], fila["ejemplares"]),
                )
                cursor.execute(
                    "UPDATE libros SET ejemplares = ejemplares - ? "
                    "WHERE id = ? AND ejemplares >= ?",
                    (fila["ejemplares"], fila["libro_id"], fila["ejemplares"]),
                )
                if cursor.rowcount != 1:
                    raise BusinessError(
                        "No se pudo descontar el stock: intenta nuevamente"
                    )

            conn.commit()
            return retiro_id

        except Exception:
            conn.rollback()
            raise

    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[dict]:
        """Historial de retiros con su detalle, para la vista del frontend."""
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT r.id, r.socio_id, s.legajo AS socio_legajo,
                   s.nombre AS socio_nombre, r.fecha, r.total
            FROM retiros r
            JOIN socios s ON r.socio_id = s.id
            ORDER BY r.id DESC
            """
        )
        retiros = [dict(row) for row in cursor.fetchall()]

        for retiro in retiros:
            cursor.execute(
                """
                SELECT dr.id, dr.libro_id, l.nombre AS libro_nombre, dr.ejemplares
                FROM detalle_retiro dr
                JOIN libros l ON dr.libro_id = l.id
                WHERE dr.retiro_id = ?
                ORDER BY dr.id
                """,
                (retiro["id"],),
            )
            retiro["items"] = [dict(fila) for fila in cursor.fetchall()]

        return retiros
