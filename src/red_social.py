from src.modelos.estudiante import Estudiante
from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.estructuras.grafo import Grafo
from src.servicios.gestor_solicitudes import GestorSolicitudes, Resultado


class RedSocial:
    def __init__(self):
        self.estudiantes = TablaHashEstudiantes()
        self.grafo= Grafo()
        self.solicitudes = GestorSolicitudes(self.estudiantes, self.grafo)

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
        registrado = self.estudiantes.registrar(estudiante)

        if registrado:
            self.grafo.agregar_nodo(carnet)

        return registrado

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

        return self.estudiantes.editar(carnet, nombre, carrera)

    def existe_estudiante(self, carnet: str) -> bool:
        return self.estudiantes.existe(carnet.strip())

    def cantidad_estudiantes(self) -> int:
        return self.estudiantes.cantidad()
        
    def registrar_amistad(self, carnet1: str, carnet2: str) -> bool:
        carnet1 = carnet1.strip()
        carnet2 = carnet2.strip()

        if not carnet1 or not carnet2:
            return False

        if not self.estudiantes.existe(carnet1):
            return False

        if not self.estudiantes.existe(carnet2):
            return False

        return self.grafo.agregar_arista(carnet1, carnet2)

    def obtener_amigos(self, carnet: str) -> list:
        carnet = carnet.strip()

        if not self.estudiantes.existe(carnet):
            return []

        amigos = []

        for carnet_amigo in self.grafo.obtener_vecinos(carnet):
            estudiante = self.estudiantes.buscar(carnet_amigo)

            if estudiante is not None:
                amigos.append(estudiante)

        return amigos

    def obtener_sugerencias(self, carnet: str) -> list:
        from src.servicios.motor_sugerencias import MotorSugerencias

        motor = MotorSugerencias(self.grafo, self)
        return motor.obtener_sugerencias(carnet)

    # ------------------------------------------------------------------
    # Solicitudes de amistad y notificaciones
    # ------------------------------------------------------------------
    def enviar_solicitud(self, emisor: str, receptor: str) -> Resultado:
        return self.solicitudes.enviar_solicitud(emisor, receptor)

    def consultar_solicitudes_pendientes(self, receptor: str) -> list:
        return self.solicitudes.consultar_pendientes(receptor)

    def aceptar_solicitud(self, receptor: str, emisor=None) -> Resultado:
        return self.solicitudes.aceptar_solicitud(receptor, emisor)

    def rechazar_solicitud(self, receptor: str, emisor=None) -> Resultado:
        return self.solicitudes.rechazar_solicitud(receptor, emisor)

    def cantidad_notificaciones(self, carnet: str) -> int:
        return self.solicitudes.cantidad_notificaciones(carnet)

    def procesar_notificaciones(self, carnet: str) -> list:
        return self.solicitudes.procesar_notificaciones(carnet)
