class Estudiante:
    def __init__(
        self,
        carnet: str,
        nombre: str,
        carrera: str,
        correo: str = "",
        ciclo: str = "",
        materias: list | None = None,
        password_hash: str = "",
    ):
        self.carnet = carnet
        self.nombre = nombre
        self.carrera = carrera
        self.correo = correo
        self.ciclo = ciclo
        self.materias = list(materias or [])
        self.password_hash = password_hash

    def actualizar_datos(self, nombre: str, carrera: str):
        self.nombre = nombre
        self.carrera = carrera

    def actualizar_perfil(
        self,
        nombre: str | None = None,
        carrera: str | None = None,
        correo: str | None = None,
        ciclo: str | None = None,
        materias: list[str] | None = None,
    ):
        if nombre is not None:
            self.nombre = nombre

        if carrera is not None:
            self.carrera = carrera

        if correo is not None:
            self.correo = correo

        if ciclo is not None:
            self.ciclo = ciclo

        if materias is not None:
            self.materias = list(materias)

    def obtener_datos(self) -> dict:
        return {
            "codigo": self.carnet,
            "carnet": self.carnet,
            "nombre": self.nombre,
            "carrera": self.carrera,
            "correo": self.correo,
            "ciclo": self.ciclo,
            "materias": list(self.materias),
        }

    def __str__(self):
        return (
            f"Carnet: {self.carnet} | "
            f"Nombre: {self.nombre} | "
            f"Carrera: {self.carrera}"
        )
