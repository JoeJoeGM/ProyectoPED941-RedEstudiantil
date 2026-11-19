from fastapi import Header, HTTPException, Request


def get_red(request: Request):
    return request.app.state.red


def get_current_user(
    request: Request,
    authorization: str | None = Header(default=None),
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sesión requerida")

    token = authorization.removeprefix("Bearer ").strip()
    carnet = request.app.state.tokens.get(token)

    if not carnet:
        raise HTTPException(status_code=401, detail="Token inválido")

    estudiante = request.app.state.red.buscar_estudiante(carnet)

    if estudiante is None:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    return estudiante