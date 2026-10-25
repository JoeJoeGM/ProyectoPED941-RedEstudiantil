from src.red_social import RedSocial


def mostrar_menu():
    print("\n========== RED ESTUDIANTIL ==========")
    print("1. Registrar estudiante")
    print("2. Buscar estudiante por carnet")
    print("3. Listar estudiantes")
    print("4. Editar estudiante")
    print("5. Consultar cantidad de estudiantes")
    print("6. Registrar amistad")
    print("7. Consultar amigos")
    print("8. Obtener sugerencias de amistad")
    print("9. Salir")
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

def registrar_amistad(red: RedSocial):
    print("\n--- REGISTRAR AMISTAD ---")

    carnet1 = input("Carnet del primer estudiante: ").strip()
    carnet2 = input("Carnet del segundo estudiante: ").strip()

    if red.registrar_amistad(carnet1, carnet2):
        print("Amistad registrada correctamente.")
    else:
        print(
            "No se pudo registrar la amistad. "
            "Verifica que ambos estudiantes existan, "
            "que los carnets sean diferentes "
            "y que no sean ya amigos."
        )

def consultar_amigos(red: RedSocial):
    print("\n--- CONSULTAR AMIGOS ---")

    carnet = input("Carnet del estudiante: ").strip()

    if red.buscar_estudiante(carnet) is None:
        print("No se encontró ningún estudiante con ese carnet.")
        return

    amigos = red.obtener_amigos(carnet)

    if not amigos:
        print("Este estudiante todavía no tiene amigos registrados.")
        return

    print("\nLista de amigos:")

    for amigo in amigos:
        print(amigo)

def mostrar_sugerencias(red: RedSocial):
    print("\n--- SUGERENCIAS DE AMISTAD ---")

    carnet = input("Carnet del estudiante: ").strip()

    if red.buscar_estudiante(carnet) is None:
        print("No se encontró ningún estudiante con ese carnet.")
        return

    sugerencias = red.obtener_sugerencias(carnet)

    if not sugerencias:
        print("No hay sugerencias de amistad disponibles.")
        return

    print("\nEstudiantes sugeridos:")

    for estudiante in sugerencias:
        print(
            f"Carnet: {estudiante['carnet']} | "
            f"Nombre: {estudiante['nombre']} | "
            f"Carrera: {estudiante['carrera']} | "
            f"Grados de separación: "
            f"{estudiante['grados_separacion']}"
        )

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
            registrar_amistad(red) 

        elif opcion == "7": 
            consultar_amigos(red) 

        elif opcion == "8": 
            mostrar_sugerencias(red) 

        elif opcion == "9": 
            print("Gracias por utilizar Red Estudiantil.") 
            break

        else: 
            print("Opción no válida. Intenta nuevamente.")
            
if __name__ == "__main__":
    main()
