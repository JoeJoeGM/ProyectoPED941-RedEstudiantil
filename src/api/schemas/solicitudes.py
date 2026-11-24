from datetime import datetime
from pydantic import BaseModel


class SolicitudIn(BaseModel):
    receptor: str


class SolicitudRespuesta(BaseModel):
    emisor: str | None = None


class SolicitudOut(BaseModel):
    id: int
    emisor: str
    receptor: str
    estado: str
    fecha: datetime
