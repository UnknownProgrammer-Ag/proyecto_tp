import sqlite3
from typing import List

from fastapi import APIRouter, Depends, status

from app.controllers.retiro_controller import RetiroController
from app.database import get_db_connection
from app.views import RetiroCreate, RetiroResponse

router = APIRouter(prefix="/retiros", tags=["Retiros"])


@router.get("/", response_model=List[RetiroResponse])
def get_retiros(db: sqlite3.Connection = Depends(get_db_connection)):
    return RetiroController.list_retiros(db)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_retiro(data: RetiroCreate, db: sqlite3.Connection = Depends(get_db_connection)):
    return RetiroController.create_retiro(db, data)
