from pydantic import BaseModel, Field


class EstudianteOut(BaseModel):
    carnet: str
    nombre: str
    carrera: str
    correo: str = ""
    ciclo: str = ""
    materias: list[str] = Field(default_factory=list)


class EstudianteUpdate(BaseModel):
    nombre: str | None = None
    carrera: str | None = None
    correo: str | None = None
    ciclo: str | None = None
    materias: list[str] | None = None