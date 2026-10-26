from typing import Generic, Iterator, List, Optional, TypeVar

T = TypeVar("T")


class _NodoCola(Generic[T]):
    def __init__(self, dato: T):
        self.dato = dato
        self.siguiente: Optional["_NodoCola[T]"] = None


class Cola(Generic[T]):
    """
    Cola FIFO (primero en entrar, primero en salir) con nodos enlazados.

    Encolar y desencolar son O(1): se guarda una referencia al frente
    (de donde se saca) y otra al final (donde se agrega). No se usa
    list.pop(0), que desplaza todos los elementos y cuesta O(n).

    Si la cola está vacía, desencolar() y ver_frente() devuelven None
    en lugar de lanzar una excepción (mismo estilo que
    TablaHashEstudiantes.buscar).
    """

    def __init__(self):
        self._frente: Optional[_NodoCola[T]] = None
        self._final: Optional[_NodoCola[T]] = None
        self._tamano = 0

    def esta_vacia(self) -> bool:
        return self._frente is None

    def encolar(self, dato: T) -> None:
        nuevo = _NodoCola(dato)

        if self._final is None:
            self._frente = nuevo
        else:
            self._final.siguiente = nuevo

        self._final = nuevo
        self._tamano += 1

    def desencolar(self) -> Optional[T]:
        if self._frente is None:
            return None

        nodo = self._frente
        self._frente = nodo.siguiente

        if self._frente is None:
            self._final = None

        self._tamano -= 1
        return nodo.dato

    def ver_frente(self) -> Optional[T]:
        if self._frente is None:
            return None

        return self._frente.dato

    def tamano(self) -> int:
        return self._tamano

    def a_lista(self) -> List[T]:
        """Elementos en orden FIFO, sin consumirlos."""
        return list(self)

    def __len__(self) -> int:
        return self._tamano

    def __iter__(self) -> Iterator[T]:
        actual = self._frente

        while actual is not None:
            yield actual.dato
            actual = actual.siguiente
