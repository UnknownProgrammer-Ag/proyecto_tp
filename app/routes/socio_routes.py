import sqlite3
from typing import List

from fastapi import APIRouter, Depends, Query, status

from app.controllers.socio_controller import SocioController
from app.database import get_db_connection
from app.views import SocioCreate, SocioResponse, SocioSuspendido

router = APIRouter(prefix="/socios", tags=["Socios"])


@router.get("/", response_model=List[SocioResponse])
def get_socios(db: sqlite3.Connection = Depends(get_db_connection)):
    return SocioController.list_socios(db)


@router.get("/search", response_model=SocioResponse)
def search_socio(
    legajo: str = Query(
        ..., pattern=r"^\d{4,8}$", description="Legajo unico del socio"
    ),
    db: sqlite3.Connection = Depends(get_db_connection),
):
    return SocioController.get_by_legajo(db, legajo)


@router.post("/", response_model=SocioResponse, status_code=status.HTTP_201_CREATED)
def create_socio(
    data: SocioCreate, db: sqlite3.Connection = Depends(get_db_connection)
):
    return SocioController.create_socio(db, data)


@router.patch("/{socio_id}/suspender", response_model=SocioResponse)
def suspender_socio(
    socio_id: int,
    data: SocioSuspendido,
    db: sqlite3.Connection = Depends(get_db_connection),
):
    return SocioController.set_suspendido(db, socio_id, data.suspendido)


@router.delete("/{socio_id}")
def delete_socio(socio_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    return SocioController.delete_socio(db, socio_id)
