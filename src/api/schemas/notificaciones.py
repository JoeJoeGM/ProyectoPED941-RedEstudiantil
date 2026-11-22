from datetime import datetime
from pydantic import BaseModel


class NotificacionOut(BaseModel):
    id: int
    destinatario: str
    tipo: str
    mensaje: str
    fecha: datetime
