
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    Response,
    status,
)

from src.api.deps import get_current_user, get_red
from src.api.schemas.publicaciones import PublicacionCrear
from src.estructuras.lista_doble import ListaDoblementeEnlazada
from src.servicios.publicaciones_service import PublicacionesService


router = APIRouter(
    prefix="/publicaciones",
    tags=["publicaciones"],
)


def obtener_servicio(red, request):
    # Mantener una única lista compartida durante la ejecución.
    if not hasattr(request.app.state, "publicaciones_lista"):
        request.app.state.publicaciones_lista = ListaDoblementeEnlazada()

    return PublicacionesService(
        red,
        request.app.state.publicaciones_lista,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def crear_publicacion(
    datos: PublicacionCrear,
    request: Request,
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    try:
        publicacion = servicio.crear(
            usuario.carnet,
            datos.contenido,
            datos.grupo_id,
        )

        return servicio.convertir(publicacion)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.get("/buscar")
def buscar_publicaciones(
    request: Request,
    q: str = Query(..., min_length=1),
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    try:
        publicaciones = servicio.buscar(q)

        return servicio.convertir_lista(publicaciones)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.get("")
def listar_publicaciones(
    request: Request,
    limite: int = Query(default=20, ge=1, le=100),
    antes_de: int | None = Query(default=None, ge=1),
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    publicaciones = servicio.listar(
        limite=limite,
        antes_de=antes_de,
    )

    return servicio.convertir_lista(publicaciones)


@router.get("/recientes")
def publicaciones_recientes(
    request: Request,
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    publicaciones = servicio.recientes(3)

    return servicio.convertir_lista(publicaciones)


@router.get("/{id_publicacion}/vecinos")
def navegar_publicacion(
    id_publicacion: int,
    request: Request,
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    try:
        resultado = servicio.navegar(id_publicacion)

        return {
            "actual": servicio.convertir(resultado["actual"]),
            "anterior": (
                servicio.convertir(resultado["anterior"])
                if resultado["anterior"] else None
            ),
            "siguiente": (
                servicio.convertir(resultado["siguiente"])
                if resultado["siguiente"] else None
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )


@router.delete(
    "/{id_publicacion}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar_publicacion(
    id_publicacion: int,
    request: Request,
    red=Depends(get_red),
    usuario=Depends(get_current_user),
):
    servicio = obtener_servicio(red, request)

    try:
        servicio.eliminar(
            id_publicacion,
            usuario.carnet,
        )

        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        )
