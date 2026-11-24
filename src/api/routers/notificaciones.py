from fastapi import APIRouter, Depends

from src.api.deps import get_current_user, get_red
from src.api.schemas.notificaciones import NotificacionOut
from src.modelos.estudiante import Estudiante

router = APIRouter(prefix="/notificaciones", tags=["notificaciones"])


def _publica(notificacion) -> NotificacionOut:
    return NotificacionOut(
        id=notificacion.id,
        destinatario=notificacion.destinatario,
        tipo=notificacion.tipo.value,
        mensaje=notificacion.mensaje,
        fecha=notificacion.fecha,
    )


@router.get("", response_model=list[NotificacionOut])
def consultar(
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    notificaciones = red.notificaciones.consultar_notificaciones(
        actual.carnet
    )
    return [_publica(n) for n in notificaciones]


@router.get("/cantidad")
def cantidad(
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    total = red.notificaciones.cantidad_notificaciones(actual.carnet)
    return {"cantidad": total}


@router.post("/procesar", response_model=list[NotificacionOut])
def procesar(
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    notificaciones = red.notificaciones.procesar_notificaciones(
        actual.carnet
    )
    return [_publica(n) for n in notificaciones]
