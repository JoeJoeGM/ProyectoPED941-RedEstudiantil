from pydantic import BaseModel, Field

from src.api.schemas.estudiantes import EstudianteOut


class LoginIn(BaseModel):
    carnet: str
    password: str


class RegistroIn(BaseModel):
    carnet: str
    nombre: str
    carrera: str
    correo: str = ""
    ciclo: str = ""
    materias: list[str] = Field(default_factory=list)
    password: str = Field(min_length=6)


class TokenOut(BaseModel):
    token: str
    estudiante: EstudianteOut