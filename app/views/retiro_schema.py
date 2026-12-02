from typing import List

from pydantic import BaseModel, ConfigDict, Field


class RetiroDetalleCreate(BaseModel):
    libro_id: int = Field(..., gt=0)
    ejemplares: int = Field(..., gt=0)


class RetiroCreate(BaseModel):
    socio_id: int = Field(..., gt=0)
    items: List[RetiroDetalleCreate]


class RetiroDetalleResponse(BaseModel):
    id: int
    libro_id: int
    libro_nombre: str
    ejemplares: int

    model_config = ConfigDict(from_attributes=True)


class RetiroResponse(BaseModel):
    id: int
    socio_id: int
    socio_legajo: str
    socio_nombre: str
    fecha: str
    total: int
    items: List[RetiroDetalleResponse] = []

    model_config = ConfigDict(from_attributes=True)
