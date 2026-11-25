from typing import List

from fastapi import APIRouter, Depends, HTTPException

from src.api.deps import get_current_user, get_red
from src.api.schemas.sugerencias import SugerenciaOut

router = APIRouter(prefix="/estudiantes", tags=["sugerencias"])

LIMITE_MAXIMO = 50


@router.get(
    "/{carnet}/sugerencias",
    response_model=List[SugerenciaOut],
    dependencies=[Depends(get_current_user)]
)
def listar_sugerencias(
    carnet: str,
    limite: int = 10,
    red=Depends(get_red)
):
    """Amigos de amigos (2 grados) con afinidad académica."""
    carnet = carnet.strip()

    if red.buscar_estudiante(carnet) is None:
        raise HTTPException(status_code=404, detail="El estudiante no existe.")

    limite = max(1, min(limite, LIMITE_MAXIMO))

    return red.motor_sugerencias.obtener_sugerencias(carnet, limite)
