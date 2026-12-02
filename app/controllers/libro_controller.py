import sqlite3

from fastapi import HTTPException, status

from app.models.libro import LibroModel
from app.views import LibroCreate, LibroUpdate


class LibroController:
    """Logica de la entidad B (libros)."""

    @staticmethod
    def list_libros(conn: sqlite3.Connection):
        return [dict(row) for row in LibroModel.get_all(conn)]

    @staticmethod
    def get_libro(conn: sqlite3.Connection, libro_id: int):
        row = LibroModel.get_by_id(conn, libro_id)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El libro con ID {libro_id} no existe",
            )
        return dict(row)

    @staticmethod
    def search_libros(conn: sqlite3.Connection, nombre: str):
        return [dict(row) for row in LibroModel.search_by_nombre(conn, nombre)]

    @staticmethod
    def create_libro(conn: sqlite3.Connection, data: LibroCreate):
        new_id = LibroModel.create(conn, data.nombre, data.ejemplares)
        return {**data.model_dump(), "id": new_id}

    @staticmethod
    def update_libro(conn: sqlite3.Connection, libro_id: int, data: LibroUpdate):
        updated = LibroModel.update(conn, libro_id, data.nombre, data.ejemplares)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El libro con ID {libro_id} no existe",
            )
        return {**data.model_dump(), "id": libro_id}

    @staticmethod
    def delete_libro(conn: sqlite3.Connection, libro_id: int):
        try:
            deleted = LibroModel.delete(conn, libro_id)
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar un libro que tiene retiros asociados",
            )
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El libro con ID {libro_id} no existe",
            )
        return {"detail": "Libro eliminado exitosamente"}
