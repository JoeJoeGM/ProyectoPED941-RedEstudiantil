from src.modelos.estudiante import Estudiante
from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.estructuras.grafo import Grafo
from src.servicios.gestor_solicitudes import GestorSolicitudes
from src.servicios.notificaciones_service import NotificacionesService
from src.servicios.publicaciones_service import PublicacionesService
from src.servicios.grupos_service import GruposService
from src.servicios.motor_sugerencias import MotorSugerencias


class RedSocial:
    def __init__(self):
        self.estudiantes = TablaHashEstudiantes()
        self.grafo = Grafo()
        self.solicitudes = GestorSolicitudes(
            self.estudiantes, self.grafo
        )
        self.notificaciones = NotificacionesService(
            self.solicitudes
        )
        self.publicaciones = PublicacionesService(self)
        self.grupos = GruposService(
            self.estudiantes, self.publicaciones
        )
        self.motor_sugerencias = MotorSugerencias(
            self.grafo, self.estudiantes
        )

    def registrar_estudiante(
        self,
        carnet: str,
        nombre: str,
        carrera: str,
        correo: str = "",
        ciclo: str = "",
        materias: list | None = None,
        password_hash: str = "",
    ) -> bool:
        carnet = carnet.strip()
        nombre = nombre.strip()
        carrera = carrera.strip()

        if not carnet or not nombre or not carrera:
            return False

        estudiante = Estudiante(
            carnet,
            nombre,
            carrera,
            correo=correo,
            ciclo=ciclo,
            materias=materias,
            password_hash=password_hash,
        )
        registrado = self.estudiantes.registrar(estudiante)

        if registrado:
            self.grafo.agregar_nodo(carnet)

        return registrado

    def buscar_estudiante(self, carnet: str):
        carnet = carnet.strip()
        return self.estudiantes.buscar(carnet)

    def listar_estudiantes(self) -> list:
        return self.estudiantes.listar_todos()

    def buscar_por_texto(self, texto: str) -> list:
        return self.estudiantes.buscar_por_texto(texto)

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
        return self.motor_sugerencias.obtener_sugerencias(carnet)

    # SOLICITUDES

    def enviar_solicitud(self, emisor: str, receptor: str):
        return self.solicitudes.enviar_solicitud(emisor, receptor)

    def consultar_solicitudes_pendientes(self, receptor: str):
        return self.solicitudes.consultar_pendientes(receptor)

    def aceptar_solicitud(self, receptor: str, emisor: str = None):
        return self.solicitudes.aceptar_solicitud(receptor, emisor)

    def rechazar_solicitud(self, receptor: str, emisor: str = None):
        return self.solicitudes.rechazar_solicitud(receptor, emisor)

    # NOTIFICACIONES

    def consultar_notificaciones(self, carnet: str):
        return self.notificaciones.consultar_notificaciones(carnet)

    def cantidad_notificaciones(self, carnet: str):
        return self.notificaciones.cantidad_notificaciones(carnet)

    def procesar_notificaciones(self, carnet: str):
        return self.notificaciones.procesar_notificaciones(carnet)
