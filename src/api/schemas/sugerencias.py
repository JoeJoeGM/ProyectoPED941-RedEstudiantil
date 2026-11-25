from typing import List

from pydantic import BaseModel


class SugerenciaOut(BaseModel):
    carnet: str
    nombre: str
    carrera: str
    grados_separacion: int
    motivo: str
    materias_comunes: List[str] = []
