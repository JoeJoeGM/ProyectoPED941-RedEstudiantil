from enum import Enum
from typing import Dict, List, Optional, Set, Tuple

from src.estructuras.cola import Cola
from src.estructuras.grafo import Grafo
from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.modelos.notificacion import Notificacion, TipoNotificacion
from src.modelos.solicitud import Solicitud


class Resultado(Enum):
    """Resultado de una operación; el valor es el mensaje para el usuario."""

    OK = "Operación realizada correctamente."
    DATOS_INVALIDOS = "Los carnets no pueden estar vacíos."
    ESTUDIANTE_INEXISTENTE = "El estudiante no está registrado."
    AUTO_SOLICITUD = "No puedes enviarte una solicitud a ti mismo."
    YA_SON_AMIGOS = "Ya son amigos."
    SOLICITUD_DUPLICADA = "Ya existe una solicitud pendiente hacia ese estudiante."
    SOLICITUD_INVERSA_PENDIENTE = (
        "Ese estudiante ya te envió una solicitud; acéptala desde "
        "tus solicitudes pendientes."
    )
    SOLICITUD_NO_ENCONTRADA = "No hay una solicitud pendiente que coincida."


class GestorSolicitudes:
    """
    Solicitudes de amistad y notificaciones, ambas atendidas en orden FIFO.

    - _pendientes: una Cola de Solicitud por receptor (la más antigua sale
      primero).
    - _notificaciones: una Cola de Notificacion por destinatario.
    - _pares_pendientes: conjunto (emisor, receptor) para detectar
      duplicados en O(1) sin recorrer la cola. Siempre se mantiene
      sincronizado con _pendientes.
    - Al aceptar una solicitud se crea la arista de amistad en el Grafo.
    """

    def __init__(self, estudiantes: TablaHashEstudiantes, grafo: Grafo):
        self._estudiantes = estudiantes
        self._grafo = grafo
        self._pendientes: Dict[str, Cola[Solicitud]] = {}
        self._notificaciones: Dict[str, Cola[Notificacion]] = {}
        self._pares_pendientes: Set[Tuple[str, str]] = set()
        self._siguiente_id_solicitud = 1
        self._siguiente_id_notificacion = 1

    # ------------------------------------------------------------------
    # Solicitudes
    # ------------------------------------------------------------------
    def enviar_solicitud(self, emisor: str, receptor: str) -> Resultado:
        emisor = emisor.strip()
        receptor = receptor.strip()

        if not emisor or not receptor:
            return Resultado.DATOS_INVALIDOS

        if emisor == receptor:
            return Resultado.AUTO_SOLICITUD

        if not self._estudiantes.existe(emisor):
            return Resultado.ESTUDIANTE_INEXISTENTE

        if not self._estudiantes.existe(receptor):
            return Resultado.ESTUDIANTE_INEXISTENTE

        if self._grafo.amigos(emisor, receptor):
            return Resultado.YA_SON_AMIGOS

        if (emisor, receptor) in self._pares_pendientes:
            return Resultado.SOLICITUD_DUPLICADA

        if (receptor, emisor) in self._pares_pendientes:
            return Resultado.SOLICITUD_INVERSA_PENDIENTE

        solicitud = Solicitud(self._siguiente_id_solicitud, emisor, receptor)
        self._siguiente_id_solicitud += 1

        cola = self._pendientes.setdefault(receptor, Cola())
        cola.encolar(solicitud)
        self._pares_pendientes.add((emisor, receptor))

        self._notificar(
            receptor,
            TipoNotificacion.SOLICITUD_RECIBIDA,
            f"{self._nombre(emisor)} ({emisor}) te envió una "
            f"solicitud de amistad."
        )

        return Resultado.OK

    def consultar_pendientes(self, receptor: str) -> List[Solicitud]:
        """Solicitudes pendientes de un receptor, de la más antigua a la
        más reciente. No las consume."""
        cola = self._pendientes.get(receptor.strip())

        if cola is None:
            return []

        return cola.a_lista()

    def aceptar_solicitud(
        self,
        receptor: str,
        emisor: Optional[str] = None
    ) -> Resultado:
        """Acepta la solicitud de `emisor`. Si emisor es None, acepta la
        más antigua (frente de la cola). Crea la amistad en el grafo."""
        resultado, solicitud = self._tomar_pendiente(receptor, emisor)

        if resultado is not Resultado.OK:
            return resultado

        solicitud.aceptar()

        # Si la arista ya existiera, agregar_arista devuelve False; la
        # solicitud igual queda resuelta porque la amistad ya existe.
        self._grafo.agregar_arista(solicitud.emisor, solicitud.receptor)

        self._notificar(
            solicitud.emisor,
            TipoNotificacion.SOLICITUD_ACEPTADA,
            f"{self._nombre(solicitud.receptor)} ({solicitud.receptor}) "
            f"aceptó tu solicitud de amistad."
        )

        return Resultado.OK

    def rechazar_solicitud(
        self,
        receptor: str,
        emisor: Optional[str] = None
    ) -> Resultado:
        """Rechaza la solicitud de `emisor` (o la más antigua si es None).
        No crea amistad. El emisor podrá volver a enviarla más adelante."""
        resultado, solicitud = self._tomar_pendiente(receptor, emisor)

        if resultado is not Resultado.OK:
            return resultado

        solicitud.rechazar()

        self._notificar(
            solicitud.emisor,
            TipoNotificacion.SOLICITUD_RECHAZADA,
            f"{self._nombre(solicitud.receptor)} ({solicitud.receptor}) "
            f"rechazó tu solicitud de amistad."
        )

        return Resultado.OK

    # ------------------------------------------------------------------
    # Notificaciones
    # ------------------------------------------------------------------
    def consultar_notificaciones(self, carnet: str) -> List[Notificacion]:
        """Notificaciones en espera, en orden FIFO. No las consume."""
        cola = self._notificaciones.get(carnet.strip())

        if cola is None:
            return []

        return cola.a_lista()

    def cantidad_notificaciones(self, carnet: str) -> int:
        cola = self._notificaciones.get(carnet.strip())

        if cola is None:
            return 0

        return len(cola)

    def procesar_siguiente_notificacion(
        self,
        carnet: str
    ) -> Optional[Notificacion]:
        """Atiende la notificación más antigua; None si la cola está vacía."""
        cola = self._notificaciones.get(carnet.strip())

        if cola is None:
            return None

        return cola.desencolar()

    def procesar_notificaciones(self, carnet: str) -> List[Notificacion]:
        """Atiende todas las notificaciones en orden FIFO. Devuelve una
        lista vacía si no había ninguna."""
        atendidas = []

        while True:
            notificacion = self.procesar_siguiente_notificacion(carnet)

            if notificacion is None:
                break

            atendidas.append(notificacion)

        return atendidas

    # ------------------------------------------------------------------
    # Auxiliares
    # ------------------------------------------------------------------
    def _tomar_pendiente(
        self,
        receptor: str,
        emisor: Optional[str]
    ) -> Tuple[Resultado, Optional[Solicitud]]:
        receptor = receptor.strip()

        if not receptor:
            return Resultado.DATOS_INVALIDOS, None

        if emisor is not None:
            emisor = emisor.strip()

            if not emisor:
                return Resultado.DATOS_INVALIDOS, None

        if not self._estudiantes.existe(receptor):
            return Resultado.ESTUDIANTE_INEXISTENTE, None

        cola = self._pendientes.get(receptor)

        if cola is None or cola.esta_vacia():
            return Resultado.SOLICITUD_NO_ENCONTRADA, None

        if emisor is None:
            solicitud = cola.desencolar()
        else:
            solicitud = self._extraer_de_cola(cola, emisor)

        if solicitud is None:
            return Resultado.SOLICITUD_NO_ENCONTRADA, None

        self._pares_pendientes.discard((solicitud.emisor, solicitud.receptor))

        return Resultado.OK, solicitud

    @staticmethod
    def _extraer_de_cola(
        cola: Cola[Solicitud],
        emisor: str
    ) -> Optional[Solicitud]:
        """
        Saca de la cola la solicitud de `emisor` sin romper el orden FIFO
        del resto: se desencolan todos los elementos una vez y se vuelven a
        encolar, salvo el buscado. Solo usa operaciones propias de la cola.
        """
        encontrada = None

        for _ in range(len(cola)):
            solicitud = cola.desencolar()

            if encontrada is None and solicitud.emisor == emisor:
                encontrada = solicitud
            else:
                cola.encolar(solicitud)

        return encontrada

    def _notificar(
        self,
        destinatario: str,
        tipo: TipoNotificacion,
        mensaje: str
    ) -> None:
        notificacion = Notificacion(
            self._siguiente_id_notificacion,
            destinatario,
            tipo,
            mensaje
        )
        self._siguiente_id_notificacion += 1

        cola = self._notificaciones.setdefault(destinatario, Cola())
        cola.encolar(notificacion)

    def _nombre(self, carnet: str) -> str:
        estudiante = self._estudiantes.buscar(carnet)

        if estudiante is None:
            return carnet

        return estudiante.nombre
