from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SocioBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    legajo: str = Field(..., pattern=r"^\d{4,8}$", max_length=8)
    nombre: str = Field(..., min_length=1, max_length=150)
    email: Optional[str] = Field(None, max_length=150)
    phone: Optional[str] = Field(None, max_length=150)


class SocioCreate(SocioBase):
    pass


class SocioSuspendido(BaseModel):
    suspendido: bool


class SocioResponse(SocioBase):
    id: int
    suspendido: bool

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
