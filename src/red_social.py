from src.modelos.estudiante import Estudiante
from src.estructuras.tabla_hash import TablaHashEstudiantes


class RedSocial:
    def __init__(self):
        self.estudiantes = TablaHashEstudiantes()

    def registrar_estudiante(
        self,
        carnet: str,
        nombre: str,
        carrera: str
    ) -> bool:
        carnet = carnet.strip()
        nombre = nombre.strip()
        carrera = carrera.strip()

        if not carnet or not nombre or not carrera:
            return False

        estudiante = Estudiante(carnet, nombre, carrera)

        return self.estudiantes.registrar(estudiante)

    def buscar_estudiante(self, carnet: str):
        carnet = carnet.strip()
        return self.estudiantes.buscar(carnet)

    def listar_estudiantes(self) -> list:
        return self.estudiantes.listar_todos()

    def editar_estudiante(
        self,
        carnet: str,
        nombre: str,
        carrera: str
    ) -> bool:
        carnet = carnet.strip()
        nombre = nombre.strip()
        carrera = carrera.strip()

        if not carnet or not nombre or not carrera:
            return False

        return self.estudiantes.editar(
            carnet,
            nombre,
            carrera
        )

    def existe_estudiante(self, carnet: str) -> bool:
        return self.estudiantes.existe(carnet.strip())

    def cantidad_estudiantes(self) -> int:
        return self.estudiantes.cantidad()
