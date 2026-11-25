from typing import Any, Dict, List

from pydantic import BaseModel


class GrupoCrear(BaseModel):
    # Los campos son opcionales a propósito: la validación (y el 400 del
    # contrato) la hace el servicio, no Pydantic (que respondería 422).
    nombre: str = ""
    descripcion: str = ""


class MiembroAgregar(BaseModel):
    carnet: str = ""


class PublicacionGrupoCrear(BaseModel):
    contenido: str = ""


class MiembroOut(BaseModel):
    carnet: str
    nombre: str


class GrupoOut(BaseModel):
    id: int
    nombre: str
    descripcion: str = ""
    creador: str
    miembros: List[MiembroOut]
    total_miembros: int
    fecha: str


class GrupoDetalleOut(GrupoOut):
    publicaciones: List[Dict[str, Any]] = []
