
from pydantic import BaseModel, Field


class PublicacionCrear(BaseModel):
    contenido: str = Field(min_length=1, max_length=2000)
    grupo_id: int | None = None


class PublicacionOut(BaseModel):
    id: int
    carnet: str
    autor_nombre: str
    autor_carrera: str
    contenido: str
    fecha: str
    grupo_id: int | None = None


class VecinosOut(BaseModel):
    actual: PublicacionOut
    anterior: PublicacionOut | None = None
    siguiente: PublicacionOut | None = None
