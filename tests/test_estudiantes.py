from src.modelos.estudiante import Estudiante
from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.red_social import RedSocial


def probar_registro():
    tabla = TablaHashEstudiantes()

    estudiante = Estudiante(
        "GM251189",
        "Joel",
        "Ingenieria"
    )

    resultado = tabla.registrar(estudiante)

    assert resultado is True
    print("PRUEBA 1: Registro correcto")


def probar_carnet_duplicado():
    tabla = TablaHashEstudiantes()

    estudiante1 = Estudiante(
        "GM251189",
        "Joel",
        "Ingenieria"
    )

    estudiante2 = Estudiante(
        "GM251189",
        "Carlos",
        "Sistemas"
    )

    tabla.registrar(estudiante1)

    resultado = tabla.registrar(estudiante2)

    assert resultado is False
    assert tabla.cantidad() == 1

    print("PRUEBA 2: Rechazo de carnets duplicados correcto")


def probar_busqueda():
    tabla = TablaHashEstudiantes()

    estudiante = Estudiante(
        "GM251189",
        "Joel",
        "Ingenieria"
    )

    tabla.registrar(estudiante)

    encontrado = tabla.buscar("GM251189")

    assert encontrado is not None
    assert encontrado.nombre == "Joel"

    print("PRUEBA 3: Búsqueda correcta")


def probar_listado():
    tabla = TablaHashEstudiantes()

    tabla.registrar(
        Estudiante("GM251189", "Joel", "Ingenieria")
    )

    tabla.registrar(
        Estudiante("GM251190", "Maria", "Sistemas")
    )

    estudiantes = tabla.listar_todos()

    assert len(estudiantes) == 2

    print("PRUEBA 4: Listado correcto")


def probar_edicion():
    tabla = TablaHashEstudiantes()

    tabla.registrar(
        Estudiante("GM251189", "Joel", "Ingenieria")
    )

    resultado = tabla.editar(
        "GM251189",
        "Joel Hernandez",
        "Desarrollo de Software"
    )

    estudiante = tabla.buscar("GM251189")

    assert resultado is True
    assert estudiante.nombre == "Joel Hernandez"
    assert estudiante.carrera == "Desarrollo de Software"
    assert estudiante.carnet == "GM251189"

    print("PRUEBA 5: Edición correcta")


def probar_edicion_de_inexistente():
    tabla = TablaHashEstudiantes()

    resultado = tabla.editar(
        "NOEXISTE",
        "Nombre",
        "Carrera"
    )

    assert resultado is False

    print("PRUEBA 6: Rechazo de edición de estudiante inexistente")


def probar_red_social():
    red = RedSocial()

    resultado = red.registrar_estudiante(
        "GM251191",
        "Ana",
        "Sistemas"
    )

    assert resultado is True

    estudiante = red.buscar_estudiante("GM251191")

    assert estudiante is not None
    assert estudiante.nombre == "Ana"

    print("PRUEBA 7: Integración de RedSocial correcta")


def probar_datos_vacios():
    red = RedSocial()

    resultado = red.registrar_estudiante(
        "",
        "Ana",
        "Sistemas"
    )

    assert resultado is False

    print("PRUEBA 8: Rechazo de datos vacíos correcto")


def probar_cantidad():
    red = RedSocial()

    red.registrar_estudiante(
        "GM251192",
        "Luis",
        "Sistemas"
    )

    red.registrar_estudiante(
        "GM251193",
        "Maria",
        "Ingenieria"
    )

    assert red.cantidad_estudiantes() == 2

    print("PRUEBA 9: Conteo de estudiantes correcto")


def main():
    probar_registro()
    probar_carnet_duplicado()
    probar_busqueda()
    probar_listado()
    probar_edicion()
    probar_edicion_de_inexistente()
    probar_red_social()
    probar_datos_vacios()
    probar_cantidad()

    print("\nTodas las pruebas finalizaron correctamente.")


if __name__ == "__main__":
    main()
