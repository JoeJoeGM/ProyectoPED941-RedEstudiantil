from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.deps import get_current_user, get_red
from src.api.schemas.estudiantes import EstudianteOut, EstudianteUpdate
from src.modelos.estudiante import Estudiante

router = APIRouter(prefix="/estudiantes", tags=["estudiantes"])


def _publico(estudiante: Estudiante) -> EstudianteOut:
    return EstudianteOut(
        carnet=estudiante.carnet,
        nombre=estudiante.nombre,
        carrera=estudiante.carrera,
        correo=estudiante.correo,
        ciclo=estudiante.ciclo,
        materias=estudiante.materias,
    )


@router.get("", response_model=list[EstudianteOut])
def listar(
    q: str = Query(default=""),
    red=Depends(get_red),
    _: Estudiante = Depends(get_current_user),
):
    estudiantes = (
        red.buscar_por_texto(q) if q.strip() else red.listar_estudiantes()
    )
    return [_publico(estudiante) for estudiante in estudiantes]


@router.get("/{carnet}", response_model=EstudianteOut)
def obtener(
    carnet: str,
    red=Depends(get_red),
    _: Estudiante = Depends(get_current_user),
):
    estudiante = red.buscar_estudiante(carnet)

    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado",
        )

    return _publico(estudiante)


@router.patch("/{carnet}", response_model=EstudianteOut)
def actualizar(
    carnet: str,
    datos: EstudianteUpdate,
    red=Depends(get_red),
    actual: Estudiante = Depends(get_current_user),
):
    if actual.carnet != carnet.strip():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo puedes editar tu propio perfil",
        )

    estudiante = red.buscar_estudiante(carnet)

    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado",
        )

    if datos.nombre is not None and not datos.nombre.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El nombre no puede estar vacío",
        )

    if datos.carrera is not None and not datos.carrera.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La carrera no puede estar vacía",
        )

    estudiante.actualizar_perfil(
        nombre=datos.nombre.strip() if datos.nombre is not None else None,
        carrera=datos.carrera.strip() if datos.carrera is not None else None,
        correo=datos.correo,
        ciclo=datos.ciclo,
        materias=datos.materias,
    )

    return _publico(estudiante)


@router.get("/{carnet}/amigos", response_model=list[EstudianteOut])
def amigos(
    carnet: str,
    red=Depends(get_red),
    _: Estudiante = Depends(get_current_user),
):
    if not red.existe_estudiante(carnet):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado",
        )

    return [
        _publico(estudiante)
        for estudiante in red.obtener_amigos(carnet)
    ]