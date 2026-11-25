from contextlib import contextmanager
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response

from src.api.deps import get_current_user, get_red
from src.api.schemas.grupos import (
    GrupoCrear,
    GrupoDetalleOut,
    GrupoOut,
    MiembroAgregar,
    PublicacionGrupoCrear,
)
from src.servicios.grupos_service import (
    Conflicto,
    NoEncontrado,
)

router = APIRouter(prefix="/grupos", tags=["grupos"])

LIMITE_MAXIMO = 100


def _carnet(usuario) -> str:
    """Carnet del usuario autenticado, venga como objeto, dict o texto."""
    if isinstance(usuario, str):
        return usuario

    if isinstance(usuario, dict):
        return usuario["carnet"]

    return usuario.carnet


@contextmanager
def _errores_http():
    """Traduce los errores del servicio a los códigos del contrato."""
    try:
        yield
    except ValueError as error:  # incluye DatosInvalidos
        raise HTTPException(status_code=400, detail=str(error))
    except NoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error))
    except PermissionError as error:  # incluye PermisoDenegado
        raise HTTPException(status_code=403, detail=str(error))
    except Conflicto as error:
        raise HTTPException(status_code=409, detail=str(error))


def _limite(valor: int) -> int:
    return max(1, min(valor, LIMITE_MAXIMO))


@router.get(
    "",
    response_model=List[GrupoOut],
    dependencies=[Depends(get_current_user)]
)
def listar_grupos(red=Depends(get_red)):
    return red.grupos.listar()


@router.post("", response_model=GrupoOut, status_code=201)
def crear_grupo(
    datos: GrupoCrear,
    red=Depends(get_red),
    usuario=Depends(get_current_user)
):
    with _errores_http():
        return red.grupos.crear(
            _carnet(usuario), datos.nombre, datos.descripcion
        )


@router.get(
    "/{grupo_id}",
    response_model=GrupoDetalleOut,
    dependencies=[Depends(get_current_user)]
)
def obtener_grupo(grupo_id: int, red=Depends(get_red)):
    with _errores_http():
        return red.grupos.detalle(grupo_id)


@router.post("/{grupo_id}/miembros", response_model=GrupoOut)
def agregar_miembro(
    grupo_id: int,
    datos: MiembroAgregar,
    red=Depends(get_red),
    usuario=Depends(get_current_user)
):
    with _errores_http():
        return red.grupos.agregar_miembro(
            grupo_id, _carnet(usuario), datos.carnet
        )


@router.delete("/{grupo_id}/miembros/{carnet}", status_code=204)
def quitar_miembro(
    grupo_id: int,
    carnet: str,
    red=Depends(get_red),
    usuario=Depends(get_current_user)
):
    with _errores_http():
        red.grupos.quitar_miembro(grupo_id, _carnet(usuario), carnet)

    return Response(status_code=204)


@router.get(
    "/{grupo_id}/publicaciones",
    dependencies=[Depends(get_current_user)]
)
def listar_publicaciones_del_grupo(
    grupo_id: int,
    limite: int = 20,
    red=Depends(get_red)
):
    with _errores_http():
        return red.grupos.listar_publicaciones(grupo_id, _limite(limite))


@router.post("/{grupo_id}/publicaciones", status_code=201)
def publicar_en_el_grupo(
    grupo_id: int,
    datos: PublicacionGrupoCrear,
    red=Depends(get_red),
    usuario=Depends(get_current_user)
):
    with _errores_http():
        return red.grupos.publicar(
            grupo_id, _carnet(usuario), datos.contenido
        )
