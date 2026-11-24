from datetime import datetime
from typing import Callable, List


class Grupo:
    """Grupo de trabajo: nombre, descripción, creador y miembros (carnets)."""

    def __init__(
        self,
        id_grupo: int,
        nombre: str,
        descripcion: str,
        creador: str
    ):
        self.id = id_grupo
        self.nombre = nombre
        self.descripcion = descripcion
        self.creador = creador
        # El creador queda como miembro automáticamente; el orden es el de
        # ingreso (importa si el creador se va y hay que traspasar el cargo).
        self.miembros: List[str] = [creador]
        self.fecha = datetime.now().isoformat(timespec="seconds")

    def es_miembro(self, carnet: str) -> bool:
        return carnet in self.miembros

    def agregar_miembro(self, carnet: str) -> bool:
        if carnet in self.miembros:
            return False

        self.miembros.append(carnet)
        return True

    def quitar_miembro(self, carnet: str) -> bool:
        if carnet not in self.miembros:
            return False

        self.miembros.remove(carnet)
        return True

    def to_dict(self, nombre_de: Callable[[str], str]) -> dict:
        """JSON público del grupo. nombre_de(carnet) resuelve el nombre."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "creador": self.creador,
            "miembros": [
                {"carnet": c, "nombre": nombre_de(c)} for c in self.miembros
            ],
            "total_miembros": len(self.miembros),
            "fecha": self.fecha
        }
