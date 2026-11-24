
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Publicacion:
    id: int
    carnet: str
    contenido: str
    fecha: datetime
    grupo_id: int | None = None

    def to_dict(self, autor_nombre="", autor_carrera=""):
        return {
            "id": self.id,
            "carnet": self.carnet,
            "autor_nombre": autor_nombre,
            "autor_carrera": autor_carrera,
            "contenido": self.contenido,
            "fecha": self.fecha.isoformat(),
            "grupo_id": self.grupo_id,
        }
