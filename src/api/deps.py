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
src/api/security.py
import hashlib
import secrets


def hash_password(password: str) -> str:
    salt = secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return secrets.compare_digest(digest.hex(), expected)


def nuevo_token() -> str:
    return secrets.token_urlsafe(32)