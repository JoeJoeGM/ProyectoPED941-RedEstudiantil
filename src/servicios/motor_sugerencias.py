import unicodedata
from typing import Callable, List, Optional

from src.estructuras.grafo import Grafo


def _normalizar(texto) -> str:
    """Minúsculas, sin tildes y sin espacios sobrantes (para comparar)."""
    texto = " ".join(str(texto or "").split())
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.casefold()


def _materias_de(estudiante) -> List[str]:
    """Materias del estudiante como lista de texto, sin vacías ni repetidas.

    Si el modelo todavía no tiene el atributo, se asume que no tiene materias.
    """
    materias = getattr(estudiante, "materias", None) or []

    if isinstance(materias, str):
        materias = materias.split(",")

    resultado = []
    vistas = set()

    for materia in materias:
        materia = " ".join(str(materia).split())
        clave = _normalizar(materia)

        if clave and clave not in vistas:
            vistas.add(clave)
            resultado.append(materia)

    return resultado


def _resolver_buscador(fuente) -> Callable:
    """Acepta la tabla de estudiantes (buscar) o la fachada RedSocial
    (buscar_estudiante), para no romper el menú de consola mientras se
    migra la fachada."""
    if hasattr(fuente, "buscar"):
        return fuente.buscar

    if hasattr(fuente, "buscar_estudiante"):
        return fuente.buscar_estudiante

    raise TypeError(
        "MotorSugerencias necesita la tabla de estudiantes "
        "(método buscar) o la fachada RedSocial (buscar_estudiante)."
    )


class MotorSugerencias:
    """
    Sugerencias de amistad: amigos de amigos (exactamente 2 grados de
    separación en el grafo) que además tengan afinidad académica con el
    estudiante, es decir, que compartan carrera o al menos una materia.

    Cada sugerencia incluye el motivo y las materias en común.
    """

    GRADOS_OBJETIVO = 2

    MOTIVO_CARRERA = "Misma carrera"
    MOTIVO_MATERIAS = "Materias en común"
    MOTIVO_AMBOS = "Misma carrera y materias en común"

    def __init__(self, grafo: Grafo, estudiantes):
        self.grafo = grafo
        self._buscar = _resolver_buscador(estudiantes)
        self._hay_pendiente: Optional[Callable[[str, str], bool]] = None

    def establecer_filtro_pendientes(
        self,
        hay_pendiente: Optional[Callable[[str, str], bool]]
    ) -> None:
        """
        Conecta el servicio de solicitudes: hay_pendiente(a, b) debe devolver
        True si existe una solicitud pendiente entre a y b. Esos candidatos no
        se sugieren. Mientras no se conecte, no se excluye a nadie por esto.
        """
        self._hay_pendiente = hay_pendiente

    def obtener_sugerencias(
        self,
        carnet: str,
        limite: Optional[int] = None
    ) -> list:
        carnet = carnet.strip()
        origen = self._buscar(carnet)

        if origen is None:
            return []

        distancias = self.grafo.distancias_bfs(carnet)
        amigos_directos = set(self.grafo.obtener_vecinos(carnet))

        carrera_origen = _normalizar(getattr(origen, "carrera", ""))
        materias_origen = _materias_de(origen)

        sugerencias = []

        for carnet_candidato, grados in distancias.items():
            if grados != self.GRADOS_OBJETIVO:
                continue

            if carnet_candidato == carnet or carnet_candidato in amigos_directos:
                continue

            candidato = self._buscar(carnet_candidato)

            if candidato is None:
                continue

            if self._hay_pendiente and self._hay_pendiente(
                carnet, carnet_candidato
            ):
                continue

            claves_candidato = {
                _normalizar(m) for m in _materias_de(candidato)
            }
            materias_comunes = [
                m for m in materias_origen
                if _normalizar(m) in claves_candidato
            ]
            misma_carrera = bool(carrera_origen) and carrera_origen == (
                _normalizar(getattr(candidato, "carrera", ""))
            )

            if not misma_carrera and not materias_comunes:
                continue

            if misma_carrera and materias_comunes:
                motivo = self.MOTIVO_AMBOS
            elif misma_carrera:
                motivo = self.MOTIVO_CARRERA
            else:
                motivo = self.MOTIVO_MATERIAS

            sugerencias.append({
                "carnet": candidato.carnet,
                "nombre": candidato.nombre,
                "carrera": candidato.carrera,
                "grados_separacion": grados,
                "motivo": motivo,
                "materias_comunes": materias_comunes
            })

        # Más afinidad primero: misma carrera, luego más materias en común y,
        # a igualdad, por nombre.
        sugerencias.sort(key=lambda s: (
            0 if s["motivo"] != self.MOTIVO_MATERIAS else 1,
            -len(s["materias_comunes"]),
            _normalizar(s["nombre"]),
            s["carnet"]
        ))

        if limite is not None:
            sugerencias = sugerencias[:max(0, limite)]

        return sugerencias
