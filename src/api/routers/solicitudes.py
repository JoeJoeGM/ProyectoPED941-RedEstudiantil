from fastapi import APIRouter, Depends, HTTPException, status

from src.api.deps import get_current_user, get_red
from src.api.schemas.solicitudes import (
    SolicitudIn,
    SolicitudRespuesta,
    SolicitudOut,
)
from src.modelos.estudiante import Estudiante
from src.servicios.gestor_solicitudes import Resultado

router = APIRouter(prefix="/solicitudes", tags=["solicitudes"])


def _publica(solicitud) -> SolicitudOut:
    return SolicitudOut(
        id=solicitud.id,
        emisor=solicitud.emisor,
        receptor=solicitud.receptor,
        estado=solicitud.estado.value,
        fecha=solicitud.fecha,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def enviar(
    datos: SolicitudIn,
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    resultado = red.solicitudes.enviar_solicitud(
        actual.carnet, datos.receptor
    )

    if resultado != Resultado.OK:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=resultado.value,
        )

    return {"mensaje": resultado.value}


@router.get("/pendientes", response_model=list[SolicitudOut])
def pendientes(
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    solicitudes = red.solicitudes.consultar_pendientes(actual.carnet)
    return [_publica(s) for s in solicitudes]


@router.post("/aceptar")
def aceptar(
    datos: SolicitudRespuesta,
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    resultado = red.solicitudes.aceptar_solicitud(
        actual.carnet, datos.emisor
    )

    if resultado.value != "Operación realizada correctamente.":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=resultado.value,
        )

    return {"mensaje": resultado.value}


@router.post("/rechazar")
def rechazar(
    datos: SolicitudRespuesta,
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    resultado = red.solicitudes.rechazar_solicitud(
        actual.carnet, datos.emisor
    )

    if resultado.value != "Operación realizada correctamente.":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=resultado.value,
        )

    return {"mensaje": resultado.value}
