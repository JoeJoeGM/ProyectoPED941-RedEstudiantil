
from src.estructuras.lista_doble import ListaDoblementeEnlazada


class PublicacionesService:
    def __init__(self, red, lista=None):
        self.red = red
        self.lista = (
            lista if lista is not None
            else ListaDoblementeEnlazada()
        )

    def crear(self, carnet, contenido, grupo_id=None):
        estudiante = self.red.buscar_estudiante(carnet)

        if estudiante is None:
            raise ValueError("El estudiante no está registrado.")

        if not contenido or not contenido.strip():
            raise ValueError("El contenido no puede estar vacío.")

        return self.lista.crear_publicacion(
            carnet,
            contenido,
            grupo_id,
        )

    def listar(self, limite=20, antes_de=None, grupo_id=None):
        return self.lista.listar_paginado(
            limite,
            antes_de,
            grupo_id,
        )

    def recientes(self, cantidad=3, grupo_id=None):
        return self.lista.consultar_recientes(
            cantidad,
            grupo_id,
        )

    def buscar(self, texto, grupo_id=None):
        if not texto or not texto.strip():
            raise ValueError("Debes escribir algo para buscar.")

        return self.lista.buscar_por_texto(
            texto,
            grupo_id,
        )

    def navegar(self, id_publicacion, grupo_id=None):
        resultado = self.lista.navegar(
            id_publicacion,
            grupo_id,
        )

        if resultado is None:
            raise ValueError("La publicación no existe.")

        return resultado

    def eliminar(self, id_publicacion, carnet):
        nodo = self.lista.buscar_publicacion(id_publicacion)

        if nodo is None:
            raise ValueError("La publicación no existe.")

        if nodo.publicacion.carnet != carnet:
            raise PermissionError(
                "No puedes eliminar publicaciones de otros estudiantes."
            )

        self.lista.eliminar_publicacion(id_publicacion)

        return True

    def convertir(self, publicacion):
        estudiante = self.red.buscar_estudiante(publicacion.carnet)

        nombre = estudiante.nombre if estudiante else "Estudiante"
        carrera = estudiante.carrera if estudiante else ""

        return publicacion.to_dict(
            autor_nombre=nombre,
            autor_carrera=carrera,
        )

    def convertir_lista(self, publicaciones):
        return [
            self.convertir(publicacion)
            for publicacion in publicaciones
        ]
