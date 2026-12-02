from pydantic import BaseModel, ConfigDict, Field


class LibroBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(..., min_length=1, max_length=150)
    ejemplares: int = Field(..., ge=0)


class LibroCreate(LibroBase):
    pass


class LibroUpdate(LibroBase):
    pass


class LibroResponse(LibroBase):
    id: int

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
