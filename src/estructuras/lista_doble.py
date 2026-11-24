from datetime import datetime
import unicodedata

from src.modelos.publicacion import Publicacion


class Nodo:
    def __init__(self, publicacion):
        self.publicacion = publicacion
        self.anterior = None
        self.siguiente = None


class ListaDoblementeEnlazada:
    def __init__(self):
        self.primero = None
        self.ultimo = None
        self.tamano = 0
        self.siguiente_id = 1

    def esta_vacia(self):
        return self.primero is None

    def crear_publicacion(self, carnet, contenido, grupo_id=None):
        carnet = carnet.strip()
        contenido = contenido.strip()

        if not carnet:
            raise ValueError("El carnet es obligatorio.")

        if not contenido:
            raise ValueError("El contenido no puede estar vacío.")

        publicacion = Publicacion(
            id=self.siguiente_id,
            carnet=carnet,
            contenido=contenido,
            fecha=datetime.now(),
            grupo_id=grupo_id,
        )

        nuevo = Nodo(publicacion)

        if self.esta_vacia():
            self.primero = nuevo
            self.ultimo = nuevo
        else:
            nuevo.anterior = self.ultimo
            self.ultimo.siguiente = nuevo
            self.ultimo = nuevo

        self.siguiente_id += 1
        self.tamano += 1

        return publicacion

    def consultar_publicaciones(self):
        publicaciones = []
        actual = self.primero

        while actual is not None:
            publicaciones.append(actual.publicacion)
            actual = actual.siguiente

        return publicaciones

    def recorrer_adelante(self):
        return self.consultar_publicaciones()

    def recorrer_atras(self):
        publicaciones = []
        actual = self.ultimo

        while actual is not None:
            publicaciones.append(actual.publicacion)
            actual = actual.anterior

        return publicaciones

    def consultar_recientes(self, cantidad=3):
        return self.recorrer_atras()[:cantidad]

    def buscar_publicacion(self, id_publicacion):
        actual = self.primero

        while actual is not None:
            if actual.publicacion.id == id_publicacion:
                return actual

            actual = actual.siguiente

        return None

    def normalizar_texto(self, texto):
        texto = texto.casefold()
        texto = unicodedata.normalize("NFD", texto)

        return "".join(
            caracter
            for caracter in texto
            if unicodedata.category(caracter) != "Mn"
        )

    def buscar_por_texto(self, texto):
        if not texto or not texto.strip():
            raise ValueError("Debes escribir algo para buscar.")

        termino = self.normalizar_texto(texto.strip())
        resultados = []

        actual = self.ultimo

        while actual is not None:
            contenido = self.normalizar_texto(
                actual.publicacion.contenido
            )

            if termino in contenido:
                resultados.append(actual.publicacion)

            actual = actual.anterior

        return resultados

    def eliminar_publicacion(self, id_publicacion):
        nodo = self.buscar_publicacion(id_publicacion)

        if nodo is None:
            return False

        if nodo.anterior is not None:
            nodo.anterior.siguiente = nodo.siguiente
        else:
            self.primero = nodo.siguiente

        if nodo.siguiente is not None:
            nodo.siguiente.anterior = nodo.anterior
        else:
            self.ultimo = nodo.anterior

        self.tamano -= 1

        if self.tamano == 0:
            self.primero = None
            self.ultimo = None

        return True

    def navegar(self, id_publicacion):
        nodo = self.buscar_publicacion(id_publicacion)

        if nodo is None:
            return None

        return {
            "actual": nodo.publicacion,
            "anterior": (
                nodo.anterior.publicacion
                if nodo.anterior else None
            ),
            "siguiente": (
                nodo.siguiente.publicacion
                if nodo.siguiente else None
            ),
        }

    def listar_paginado(self, limite=20, antes_de=None):
        if limite < 1:
            raise ValueError("El límite debe ser mayor que cero.")

        publicaciones = self.recorrer_atras()

        if antes_de is not None:
            publicaciones = [
                publicacion
                for publicacion in publicaciones
                if publicacion.id < antes_de
            ]

        return publicaciones[:limite]

    def obtener_tamano(self):
        return self.tamano
