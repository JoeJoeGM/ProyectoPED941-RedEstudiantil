from src.red_social import RedSocial


def mostrar_menu():
    print("\n========== RED ESTUDIANTIL ==========")
    print("1. Registrar estudiante")
    print("2. Buscar estudiante por carnet")
    print("3. Listar estudiantes")
    print("4. Editar estudiante")
    print("5. Consultar cantidad de estudiantes")
    print("6. Salir")
    print("=====================================")


def registrar(red: RedSocial):
    print("\n--- REGISTRAR ESTUDIANTE ---")

    carnet = input("Carnet: ").strip()
    nombre = input("Nombre: ").strip()
    carrera = input("Carrera: ").strip()

    resultado = red.registrar_estudiante(
        carnet,
        nombre,
        carrera
    )

    if resultado:
        print("Estudiante registrado correctamente.")
    else:
        print(
            "No se pudo registrar. "
            "Verifica que los datos estén completos "
            "y que el carnet no esté repetido."
        )


def buscar(red: RedSocial):
    print("\n--- BUSCAR ESTUDIANTE ---")

    carnet = input("Ingresa el carnet: ").strip()
    estudiante = red.buscar_estudiante(carnet)

    if estudiante is None:
        print("No se encontró ningún estudiante con ese carnet.")
    else:
        print("\nEstudiante encontrado:")
        print(estudiante)


def listar(red: RedSocial):
    print("\n--- LISTA DE ESTUDIANTES ---")

    estudiantes = red.listar_estudiantes()

    if not estudiantes:
        print("Todavía no hay estudiantes registrados.")
        return

    for estudiante in estudiantes:
        print(estudiante)

    print(f"\nTotal de estudiantes: {len(estudiantes)}")


def editar(red: RedSocial):
    print("\n--- EDITAR ESTUDIANTE ---")

    carnet = input("Carnet del estudiante: ").strip()

    estudiante = red.buscar_estudiante(carnet)

    if estudiante is None:
        print("No se encontró ningún estudiante con ese carnet.")
        return

    print("\nDatos actuales:")
    print(estudiante)

    nombre = input("Nuevo nombre: ").strip()
    carrera = input("Nueva carrera: ").strip()

    resultado = red.editar_estudiante(
        carnet,
        nombre,
        carrera
    )

    if resultado:
        print("Estudiante actualizado correctamente.")
    else:
        print("No se pudieron actualizar los datos.")


def mostrar_cantidad(red: RedSocial):
    cantidad = red.cantidad_estudiantes()

    print(f"\nEstudiantes registrados: {cantidad}")


def main():
    red = RedSocial()

    while True:
        mostrar_menu()

        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            registrar(red)

        elif opcion == "2":
            buscar(red)

        elif opcion == "3":
            listar(red)

        elif opcion == "4":
            editar(red)

        elif opcion == "5":
            mostrar_cantidad(red)

        elif opcion == "6":
            print("Gracias por utilizar Red Estudiantil.")
            break

        else:
            print("Opción no válida. Intenta nuevamente.")


if __name__ == "__main__":
    main()
