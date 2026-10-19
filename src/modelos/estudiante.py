class Estudiante:
    def __init__(self, carnet: str, nombre: str, carrera: str):
        self.carnet = carnet
        self.nombre = nombre
        self.carrera = carrera

    def actualizar_datos(self, nombre: str, carrera: str):
        self.nombre = nombre
        self.carrera = carrera

    def obtener_datos(self) -> dict:
        return {
            "codigo": self.carnet,
            "nombre": self.nombre,
            "carrera": self.carrera
        }

    def __str__(self):
        return (
            f"Carnet: {self.carnet} | "
            f"Nombre: {self.nombre} | "
            f"Carrera: {self.carrera}"
        )

