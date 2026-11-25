import inspect
from typing import Dict, List, Optional

from src.modelos.grupo import Grupo


class DatosInvalidos(ValueError):
    """Datos faltantes o mal formados (HTTP 400)."""


class NoEncontrado(LookupError):
    """El grupo o el estudiante no existe (HTTP 404)."""


class PermisoDenegado(PermissionError):
    """El usuario no puede hacer esta acción (HTTP 403)."""


class Conflicto(Exception):
    """La acción choca con el estado actual, p. ej. ya es miembro (HTTP 409)."""


class GruposService:
    """
    Grupos de trabajo.

    Reglas:
    - El creador queda como miembro automáticamente.
    - Cualquiera puede unirse a sí mismo; un miembro puede agregar a otro.
    - Solo el creador puede quitar a otro miembro; cualquiera puede salir.
    - Publicar en el grupo requiere ser miembro.
    - Si el creador sale, el cargo pasa al miembro más antiguo que queda; si
      no queda nadie, el grupo se elimina.

    No importa RedSocial: recibe la tabla de estudiantes y el servicio de
    publicaciones por constructor.
    """

    NOMBRE_MAX = 80
    DESCRIPCION_MAX = 300

    def __init__(self, estudiantes, publicaciones=None):
        self._estudiantes = estudiantes
        self._publicaciones = publicaciones
        self._grupos: Dict[int, Grupo] = {}
        self._siguiente_id = 1

    # ------------------------------------------------------------------
    # Consulta
    # ------------------------------------------------------------------
    def existe(self, grupo_id: int) -> bool:
        return grupo_id in self._grupos

    def es_miembro(self, grupo_id: int, carnet: str) -> bool:
        """Útil para el servicio de publicaciones (grupo_id solo si es
        miembro)."""
        grupo = self._grupos.get(grupo_id)
        return grupo is not None and grupo.es_miembro((carnet or "").strip())

    def listar(self) -> List[dict]:
        return [g.to_dict(self._nombre_de) for g in self._grupos.values()]

    def obtener(self, grupo_id: int) -> dict:
        return self._grupo(grupo_id).to_dict(self._nombre_de)

    def detalle(self, grupo_id: int, limite: int = 20) -> dict:
        """Grupo + sus publicaciones (GET /api/grupos/{id})."""
        datos = self.obtener(grupo_id)
        datos["publicaciones"] = self._publicaciones_de(grupo_id, limite)
        return datos

    def listar_publicaciones(self, grupo_id: int, limite: int = 20) -> list:
        self._grupo(grupo_id)
        return self._publicaciones_de(grupo_id, limite)

    # ------------------------------------------------------------------
    # Cambios
    # ------------------------------------------------------------------
    def crear(self, creador: str, nombre: str, descripcion: str = "") -> dict:
        creador = self._estudiante_existente(creador)
        nombre = " ".join((nombre or "").split())
        descripcion = " ".join((descripcion or "").split())

        if not nombre:
            raise DatosInvalidos("El nombre del grupo es obligatorio.")

        if len(nombre) > self.NOMBRE_MAX:
            raise DatosInvalidos(
                f"El nombre no puede pasar de {self.NOMBRE_MAX} caracteres."
            )

        if len(descripcion) > self.DESCRIPCION_MAX:
            raise DatosInvalidos(
                f"La descripción no puede pasar de "
                f"{self.DESCRIPCION_MAX} caracteres."
            )

        grupo = Grupo(self._siguiente_id, nombre, descripcion, creador)
        self._grupos[grupo.id] = grupo
        self._siguiente_id += 1

        return grupo.to_dict(self._nombre_de)

    def agregar_miembro(self, grupo_id: int, actor: str, carnet: str) -> dict:
        grupo = self._grupo(grupo_id)
        actor = (actor or "").strip()
        carnet = self._estudiante_existente(carnet)

        if carnet != actor and not grupo.es_miembro(actor):
            raise PermisoDenegado(
                "Solo los miembros del grupo pueden agregar a otros estudiantes."
            )

        if not grupo.agregar_miembro(carnet):
            raise Conflicto("El estudiante ya es miembro del grupo.")

        return grupo.to_dict(self._nombre_de)

    def quitar_miembro(self, grupo_id: int, actor: str, carnet: str) -> None:
        grupo = self._grupo(grupo_id)
        actor = (actor or "").strip()
        carnet = (carnet or "").strip()

        if carnet != actor and actor != grupo.creador:
            raise PermisoDenegado(
                "Solo el creador puede quitar a otros miembros del grupo."
            )

        if not grupo.quitar_miembro(carnet):
            raise NoEncontrado("El estudiante no es miembro del grupo.")

        if not grupo.miembros:
            del self._grupos[grupo.id]
        elif carnet == grupo.creador:
            grupo.creador = grupo.miembros[0]

    def publicar(self, grupo_id: int, carnet: str, contenido: str):
        grupo = self._grupo(grupo_id)
        carnet = (carnet or "").strip()

        if not grupo.es_miembro(carnet):
            raise PermisoDenegado(
                "Solo los miembros del grupo pueden publicar en él."
            )

        if self._publicaciones is None:
            raise RuntimeError("El servicio de publicaciones no está conectado.")

        # El contenido vacío (y cualquier otra regla de la publicación) lo
        # valida el servicio de publicaciones, que lanza ValueError.
        publicacion = self._publicaciones.crear(carnet, contenido, grupo_id)

        return self._a_json(publicacion)

    # ------------------------------------------------------------------
    # Auxiliares
    # ------------------------------------------------------------------
    def _grupo(self, grupo_id: int) -> Grupo:
        grupo = self._grupos.get(grupo_id)

        if grupo is None:
            raise NoEncontrado("El grupo no existe.")

        return grupo

    def _estudiante_existente(self, carnet: Optional[str]) -> str:
        carnet = (carnet or "").strip()

        if not carnet:
            raise DatosInvalidos("El carnet es obligatorio.")

        if not self._estudiantes.existe(carnet):
            raise NoEncontrado("El estudiante no existe.")

        return carnet

    def _nombre_de(self, carnet: str) -> str:
        estudiante = self._estudiantes.buscar(carnet)

        if estudiante is None:
            return carnet

        return estudiante.nombre

    def _a_json(self, publicacion):
        """PublicacionesService devuelve objetos Publicacion; el JSON público
        lo arma su propio convertir() (con autor_nombre, etc.)."""
        if isinstance(publicacion, dict):
            return publicacion

        convertir = getattr(self._publicaciones, "convertir", None)

        return convertir(publicacion) if callable(convertir) else publicacion

    def _publicaciones_de(self, grupo_id: int, limite: int) -> list:
        if self._publicaciones is None:
            return []

        listar = self._publicaciones.listar

        # Si el servicio de publicaciones todavía no filtra por grupo no hay
        # nada que mostrar; es preferible a mezclar el muro global con el
        # grupo o a romper el detalle del grupo.
        if "grupo_id" not in inspect.signature(listar).parameters:
            return []

        resultado = listar(limite=limite, grupo_id=grupo_id)

        # Acepta {"items": [...], "siguiente_cursor": ...} o una lista.
        if isinstance(resultado, dict):
            resultado = resultado.get("items", [])

        return [self._a_json(p) for p in list(resultado)[:limite]]
