from datetime import datetime
from enum import Enum


class EstadoSolicitud(Enum):
    PENDIENTE = "PENDIENTE"
    ACEPTADA = "ACEPTADA"
    RECHAZADA = "RECHAZADA"


class Solicitud:
    def __init__(self, id_solicitud: int, emisor: str, receptor: str):
        self.id = id_solicitud
        self.emisor = emisor
        self.receptor = receptor
        self.estado = EstadoSolicitud.PENDIENTE
        self.fecha = datetime.now()

    def aceptar(self):
        self.estado = EstadoSolicitud.ACEPTADA

    def rechazar(self):
        self.estado = EstadoSolicitud.RECHAZADA

    def __str__(self):
        return (
            f"Solicitud #{self.id} | "
            f"De: {self.emisor} | "
            f"Para: {self.receptor} | "
            f"Estado: {self.estado.value} | "
            f"Fecha: {self.fecha.strftime('%d/%m/%Y %H:%M:%S')}"
        )
