import sqlite3
from typing import List

from fastapi import APIRouter, Depends, Query, status

from app.controllers.libro_controller import LibroController
from app.database import get_db_connection
from app.views import LibroCreate, LibroResponse, LibroUpdate

router = APIRouter(prefix="/libros", tags=["Libros"])


@router.get("/", response_model=List[LibroResponse])
def get_libros(db: sqlite3.Connection = Depends(get_db_connection)):
    return LibroController.list_libros(db)


@router.get("/search", response_model=List[LibroResponse])
def search_libros(
    nombre: str = Query(..., min_length=1, description="Parte del nombre del libro"),
    db: sqlite3.Connection = Depends(get_db_connection),
):
    return LibroController.search_libros(db, nombre)


@router.get("/{libro_id}", response_model=LibroResponse)
def get_libro(libro_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    return LibroController.get_libro(db, libro_id)


@router.post("/", response_model=LibroResponse, status_code=status.HTTP_201_CREATED)
def create_libro(
    data: LibroCreate, db: sqlite3.Connection = Depends(get_db_connection)
):
    return LibroController.create_libro(db, data)


@router.put("/{libro_id}", response_model=LibroResponse)
def update_libro(
    libro_id: int,
    data: LibroUpdate,
    db: sqlite3.Connection = Depends(get_db_connection),
):
    return LibroController.update_libro(db, libro_id, data)


@router.delete("/{libro_id}", status_code=status.HTTP_200_OK)
def delete_libro(libro_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    return LibroController.delete_libro(db, libro_id)
