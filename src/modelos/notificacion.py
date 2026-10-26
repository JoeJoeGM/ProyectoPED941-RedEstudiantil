from datetime import datetime
from enum import Enum


class TipoNotificacion(Enum):
    SOLICITUD_RECIBIDA = "SOLICITUD_RECIBIDA"
    SOLICITUD_ACEPTADA = "SOLICITUD_ACEPTADA"
    SOLICITUD_RECHAZADA = "SOLICITUD_RECHAZADA"


class Notificacion:
    def __init__(
        self,
        id_notificacion: int,
        destinatario: str,
        tipo: TipoNotificacion,
        mensaje: str
    ):
        self.id = id_notificacion
        self.destinatario = destinatario
        self.tipo = tipo
        self.mensaje = mensaje
        self.fecha = datetime.now()

    def __str__(self):
        return (
            f"[{self.fecha.strftime('%d/%m/%Y %H:%M:%S')}] "
            f"#{self.id} {self.mensaje}"
        )
