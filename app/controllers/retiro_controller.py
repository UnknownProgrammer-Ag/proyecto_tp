import sqlite3

from fastapi import HTTPException

from app.models.errors import BusinessError
from app.models.retiro import RetiroModel
from app.views import RetiroCreate


class RetiroController:
    @staticmethod
    def list_retiros(conn: sqlite3.Connection):
        return RetiroModel.get_all(conn)

    @staticmethod
    def create_retiro(conn: sqlite3.Connection, data: RetiroCreate):
        items = [item.model_dump() for item in data.items]
        try:
            retiro_id = RetiroModel.create_transaction(conn, data.socio_id, items)
        except BusinessError as error:
            raise HTTPException(status_code=error.status_code, detail=error.mensaje)
        return {"message": "Retiro registrado exitosamente", "retiro_id": retiro_id}
