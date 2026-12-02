import sqlite3

from fastapi import HTTPException, status

from app.models.socio import SocioModel
from app.views import SocioCreate


class SocioController:
    """Logica de la entidad A (socios).

    Traduce lo que devuelve el Model a respuestas HTTP:
    404 si no existe, 400 si viola una restriccion (legajo duplicado, etc).
    """

    @staticmethod
    def list_socios(conn: sqlite3.Connection):
        return [dict(row) for row in SocioModel.get_all(conn)]

    @staticmethod
    def get_by_legajo(conn: sqlite3.Connection, legajo: str):
        row = SocioModel.get_by_legajo(conn, legajo)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe un socio con legajo {legajo}",
            )
        return dict(row)

    @staticmethod
    def create_socio(conn: sqlite3.Connection, data: SocioCreate):
        try:
            new_id = SocioModel.create(
                conn, data.legajo, data.nombre, data.email, data.phone
            )
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un socio con el legajo {data.legajo}",
            )
        return {**data.model_dump(), "suspendido": False, "id": new_id}

    @staticmethod
    def set_suspendido(conn: sqlite3.Connection, socio_id: int, suspendido: bool):
        if not SocioModel.set_suspendido(conn, socio_id, suspendido):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El socio con ID {socio_id} no existe",
            )
        return dict(SocioModel.get_by_id(conn, socio_id))

    @staticmethod
    def delete_socio(conn: sqlite3.Connection, socio_id: int):
        try:
            deleted = SocioModel.delete(conn, socio_id)
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar un socio con retiros asociados",
            )
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El socio con ID {socio_id} no existe",
            )
        return {"detail": "Socio eliminado exitosamente"}
