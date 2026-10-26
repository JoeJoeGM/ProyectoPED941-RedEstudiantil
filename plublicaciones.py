
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Publicacion:
    id: int
    carnet: str
    contenido: str
    fecha: datetime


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

    def crear_publicacion(self, carnet, contenido):
        if not carnet.strip():
            raise ValueError("El carnet no puede estar vacío.")

        if not contenido.strip():
            raise ValueError("El contenido no puede estar vacío.")

        publicacion = Publicacion(
            id=self.siguiente_id,
            carnet=carnet.strip(),
            contenido=contenido.strip(),
            fecha=datetime.now()
        )

        nuevo_nodo = Nodo(publicacion)

        if self.esta_vacia():
            self.primero = nuevo_nodo
            self.ultimo = nuevo_nodo
        else:
            nuevo_nodo.anterior = self.ultimo
            self.ultimo.siguiente = nuevo_nodo
            self.ultimo = nuevo_nodo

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
        actual = self.primero

        if actual is None:
            print("No hay publicaciones registradas.")
            return

        while actual is not None:
            self.mostrar_publicacion(actual.publicacion)
            actual = actual.siguiente

    def recorrer_atras(self):
        actual = self.ultimo

        if actual is None:
            print("No hay publicaciones registradas.")
            return

        while actual is not None:
            self.mostrar_publicacion(actual.publicacion)
            actual = actual.anterior

    def consultar_recientes(self, cantidad=3):
        if cantidad <= 0:
            return []

        recientes = []
        actual = self.ultimo

        while actual is not None and len(recientes) < cantidad:
            recientes.append(actual.publicacion)
            actual = actual.anterior

        return recientes

    def buscar_publicacion(self, id_publicacion):
        actual = self.primero

        while actual is not None:
            if actual.publicacion.id == id_publicacion:
                return actual

            actual = actual.siguiente

        return None

    def eliminar_publicacion(self, id_publicacion):
        actual = self.buscar_publicacion(id_publicacion)

        if actual is None:
            print("La publicación no existe.")
            return False

        
        if actual.anterior is None:
            self.primero = actual.siguiente
        else:
            actual.anterior.siguiente = actual.siguiente

        if actual.siguiente is None:
            self.ultimo = actual.anterior
        else:
            actual.siguiente.anterior = actual.anterior

        self.tamano -= 1

        print("Publicación eliminada correctamente.")
        return True

    def mostrar_publicacion(self, publicacion):
        print(f"\nID: {publicacion.id}")
        print(f"Carnet: {publicacion.carnet}")
        print(f"Contenido: {publicacion.contenido}")
        print(
            "Fecha: "
            + publicacion.fecha.strftime("%d/%m/%Y %H:%M:%S")
        )

    def navegar(self, id_publicacion):
        actual = self.buscar_publicacion(id_publicacion)

        if actual is None:
            print("La publicación no existe.")
            return

        print("\n--- Publicación seleccionada ---")
        self.mostrar_publicacion(actual.publicacion)

        print("\n--- Publicación anterior ---")
        if actual.anterior is not None:
            self.mostrar_publicacion(actual.anterior.publicacion)
        else:
            print("No existe una publicación anterior.")

        print("\n--- Publicación siguiente ---")
        if actual.siguiente is not None:
            self.mostrar_publicacion(actual.siguiente.publicacion)
        else:
            print("No existe una publicación siguiente.")


def menu():
    lista = ListaDoblementeEnlazada()

    while True:
        print("\n===== MÓDULO DE PUBLICACIONES =====")
        print("1. Crear publicación")
        print("2. Consultar publicaciones")
        print("3. Recorrer hacia adelante")
        print("4. Recorrer hacia atrás")
        print("5. Consultar publicaciones recientes")
        print("6. Navegar entre publicaciones")
        print("7. Eliminar publicación")
        print("0. Salir")

        opcion = input("Selecciona una opción: ").strip()

        try:
            if opcion == "1":
                carnet = input("Carnet del estudiante: ")
                contenido = input("Contenido de la publicación: ")

                publicacion = lista.crear_publicacion(
                    carnet, contenido
                )

                print("\nPublicación creada correctamente.")
                lista.mostrar_publicacion(publicacion)

            elif opcion == "2":
                publicaciones = lista.consultar_publicaciones()

                if not publicaciones:
                    print("No hay publicaciones registradas.")
                else:
                    for publicacion in publicaciones:
                        lista.mostrar_publicacion(publicacion)

            elif opcion == "3":
                lista.recorrer_adelante()

            elif opcion == "4":
                lista.recorrer_atras()

            elif opcion == "5":
                recientes = lista.consultar_recientes()

                if not recientes:
                    print("No hay publicaciones registradas.")
                else:
                    for publicacion in recientes:
                        lista.mostrar_publicacion(publicacion)

            elif opcion == "6":
                id_publicacion = int(
                    input("ID de la publicación: ")
                )
                lista.navegar(id_publicacion)

            elif opcion == "7":
                id_publicacion = int(
                    input("ID de la publicación que deseas eliminar: ")
                )
                lista.eliminar_publicacion(id_publicacion)

            elif opcion == "0":
                print("Programa finalizado.")
                break

            else:
                print("Opción no válida.")

        except ValueError:
            print("Debes ingresar un ID numérico válido o datos correctos.")


if __name__ == "__main__":
    menu()
