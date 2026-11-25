from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.routers import(
    auth,
    estudiantes,
    grupos,
    notificaciones,
    publicaciones,
    solicitudes,
    sugerencias,
)
from src.red_social import RedSocial
from src.seed import cargar_datos

BASE_DIR = Path(__file__).resolve().parents[2]

def create_app(con_seed:bool=True)->FastAPI:
    app = FastAPI(title="Red Estudiantil UDB", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    red = RedSocial()
    if con_seed:
        cargar_datos(red)
    app.state.red = red
    app.state.publicaciones_lista = red.publicaciones.lista
    app.state.tokens = {}

    for router in (
        auth.router,
        estudiantes.router,
        publicaciones.router,
        sugerencias.router,
        grupos.router,
        solicitudes.router,
        notificaciones.router,
    ):
        app.include_router(router, prefix="/api")

    @app.get("/api/health", tags=["salud"])
    def health():
        return {
            "status": "ok",
            "estudiantes": red.cantidad_estudiantes(),
        }

    app.mount(
        "/",
        StaticFiles(directory=BASE_DIR / "frontend", html=True),
        name="frontend",
    )

    return app


app = create_app()