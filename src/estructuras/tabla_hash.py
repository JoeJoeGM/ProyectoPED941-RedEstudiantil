from src.modelos.estudiante import Estudiante


class TablaHashEstudiantes:
    def __init__(self):
        self.tabla = {}

    def registrar(self, estudiante: Estudiante) -> bool:
        carnet = estudiante.carnet

        if carnet in self.tabla:
            return False

        self.tabla[carnet] = estudiante
        return True

    def buscar(self, carnet: str):
        return self.tabla.get(carnet)

    def listar_todos(self) -> list:
        return list(self.tabla.values())

    def existe(self, carnet: str) -> bool:
        return carnet in self.tabla

    def editar(
        self,
        carnet: str,
        nombre: str,
        carrera: str
    ) -> bool:
        estudiante = self.buscar(carnet)

        if estudiante is None:
            return False

        estudiante.actualizar_datos(nombre, carrera)
        return True

    def cantidad(self) -> int:
        return len(self.tabla)
