from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from src.api.deps import get_current_user, get_red
from src.api.schemas.auth import LoginIn, RegistroIn, TokenOut
from src.api.schemas.estudiantes import EstudianteOut
from src.api.security import hash_password, nuevo_token, verify_password
from src.modelos.estudiante import Estudiante

router = APIRouter(prefix="/auth", tags=["auth"])


def _publico(estudiante: Estudiante) -> EstudianteOut:
    return EstudianteOut(
        carnet=estudiante.carnet,
        nombre=estudiante.nombre,
        carrera=estudiante.carrera,
        correo=estudiante.correo,
        ciclo=estudiante.ciclo,
        materias=estudiante.materias,
    )


def _crear_sesion(request: Request, estudiante: Estudiante) -> TokenOut:
    token = nuevo_token()
    request.app.state.tokens[token] = estudiante.carnet
    return TokenOut(token=token, estudiante=_publico(estudiante))


@router.post("/login", response_model=TokenOut)
def login(datos: LoginIn, request: Request):
    red = get_red(request)
    estudiante = red.buscar_estudiante(datos.carnet)

    if estudiante is None or not verify_password(
        datos.password, estudiante.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Carnet o contraseña incorrectos",
        )

    return _crear_sesion(request, estudiante)


@router.post(
    "/registro",
    response_model=TokenOut,
    status_code=status.HTTP_201_CREATED,
)
def registro(datos: RegistroIn, request: Request):
    red = get_red(request)

    if red.existe_estudiante(datos.carnet):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese carnet ya está registrado",
        )

    creado = red.registrar_estudiante(
        datos.carnet,
        datos.nombre,
        datos.carrera,
        correo=datos.correo,
        ciclo=datos.ciclo,
        materias=datos.materias,
        password_hash=hash_password(datos.password),
    )

    if not creado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Datos inválidos",
        )

    estudiante = red.buscar_estudiante(datos.carnet)
    return _crear_sesion(request, estudiante)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión requerida",
        )

    token = authorization.removeprefix("Bearer ").strip()

    if token not in request.app.state.tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )

    request.app.state.tokens.pop(token)
    return None


@router.get("/me", response_model=EstudianteOut)
def me(estudiante: Estudiante = Depends(get_current_user)):
    return _publico(estudiante)