
import pytest

from src.red_social import RedSocial
from src.servicios.publicaciones_service import PublicacionesService


def preparar_red():
    red = RedSocial()

    red.registrar_estudiante(
        "QR250309",
        "Karla",
        "Ingenieria en Software",
    )

    red.registrar_estudiante(
        "GM251189",
        "Joel",
        "Ingenieria en Computacion",
    )

    return red


def test_crear_publicacion():
    red = preparar_red()
    servicio = PublicacionesService(red)

    publicacion = servicio.crear(
        "QR250309",
        "Mi primera publicación",
    )

    assert publicacion.id == 1
    assert publicacion.carnet == "QR250309"
    assert publicacion.contenido == "Mi primera publicación"
    assert publicacion.grupo_id is None


def test_listar_publicaciones():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear("QR250309", "Primera")
    servicio.crear("GM251189", "Segunda")

    publicaciones = servicio.listar()

    assert len(publicaciones) == 2
    assert publicaciones[0].contenido == "Segunda"
    assert publicaciones[1].contenido == "Primera"


def test_consultar_recientes():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear("QR250309", "Publicación 1")
    servicio.crear("QR250309", "Publicación 2")
    servicio.crear("GM251189", "Publicación 3")
    servicio.crear("GM251189", "Publicación 4")

    recientes = servicio.recientes(3)

    assert len(recientes) == 3
    assert recientes[0].contenido == "Publicación 4"
    assert recientes[1].contenido == "Publicación 3"
    assert recientes[2].contenido == "Publicación 2"


def test_navegacion():
    red = preparar_red()
    servicio = PublicacionesService(red)

    primera = servicio.crear("QR250309", "Primera")
    segunda = servicio.crear("GM251189", "Segunda")
    tercera = servicio.crear("QR250309", "Tercera")

    resultado = servicio.navegar(segunda.id)

    assert resultado["actual"].id == segunda.id
    assert resultado["anterior"].id == primera.id
    assert resultado["siguiente"].id == tercera.id


def test_eliminar_primera():
    red = preparar_red()
    servicio = PublicacionesService(red)

    primera = servicio.crear("QR250309", "Primera")
    servicio.crear("GM251189", "Segunda")

    assert servicio.eliminar(primera.id, "QR250309") is True
    assert len(servicio.listar()) == 1


def test_eliminar_ultima():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear("QR250309", "Primera")
    ultima = servicio.crear("GM251189", "Segunda")

    assert servicio.eliminar(ultima.id, "GM251189") is True
    assert len(servicio.listar()) == 1


def test_eliminar_publicacion_del_medio():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear("QR250309", "Primera")
    medio = servicio.crear("GM251189", "Segunda")
    servicio.crear("QR250309", "Tercera")

    assert servicio.eliminar(medio.id, "GM251189") is True

    publicaciones = servicio.listar()

    assert len(publicaciones) == 2
    assert all(p.id != medio.id for p in publicaciones)


def test_rechazar_contenido_vacio():
    red = preparar_red()
    servicio = PublicacionesService(red)

    with pytest.raises(ValueError):
        servicio.crear("QR250309", "   ")


def test_rechazar_estudiante_inexistente():
    red = preparar_red()
    servicio = PublicacionesService(red)

    with pytest.raises(ValueError):
        servicio.crear("NOEXISTE", "Contenido")


def test_rechazar_eliminacion_de_otro_usuario():
    red = preparar_red()
    servicio = PublicacionesService(red)

    publicacion = servicio.crear(
        "QR250309",
        "Publicación de Karla",
    )

    with pytest.raises(PermissionError):
        servicio.eliminar(
            publicacion.id,
            "GM251189",
        )

    assert len(servicio.listar()) == 1


def test_crear_publicacion_en_grupo():
    red = preparar_red()
    servicio = PublicacionesService(red)

    publicacion = servicio.crear(
        "QR250309",
        "Publicación de grupo",
        grupo_id=1,
    )

    assert publicacion.grupo_id == 1

    publicaciones_grupo = servicio.listar(grupo_id=1)

    assert len(publicaciones_grupo) == 1
    assert publicaciones_grupo[0].id == publicacion.id


def test_eliminar_todas_las_publicaciones():
    red = preparar_red()
    servicio = PublicacionesService(red)

    primera = servicio.crear("QR250309", "Primera")
    segunda = servicio.crear("GM251189", "Segunda")

    servicio.eliminar(primera.id, "QR250309")
    servicio.eliminar(segunda.id, "GM251189")

    assert servicio.lista.esta_vacia()
    assert servicio.lista.primero is None
    assert servicio.lista.ultimo is None
    assert servicio.lista.obtener_tamano() == 0


# PRUEBAS DE BUSQUEDA


def test_buscar_publicacion_por_texto():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear(
        "QR250309",
        "Estoy aprendiendo Programación",
    )
    servicio.crear(
        "GM251189",
        "Mi proyecto final",
    )

    resultados = servicio.buscar("Programación")

    assert len(resultados) == 1
    assert resultados[0].contenido == "Estoy aprendiendo Programación"


def test_buscar_ignora_mayusculas_y_tildes():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear(
        "QR250309",
        "Estoy aprendiendo Programación",
    )

    resultados = servicio.buscar("PROGRAMACION")

    assert len(resultados) == 1
    assert resultados[0].contenido == "Estoy aprendiendo Programación"


def test_buscar_sin_resultados():
    red = preparar_red()
    servicio = PublicacionesService(red)

    servicio.crear(
        "QR250309",
        "Mi primera publicación",
    )

    resultados = servicio.buscar("Matemáticas")

    assert resultados == []


def test_rechazar_busqueda_vacia():
    red = preparar_red()
    servicio = PublicacionesService(red)

    with pytest.raises(ValueError):
        servicio.buscar("")


def test_rechazar_busqueda_con_espacios():
    red = preparar_red()
    servicio = PublicacionesService(red)

    with pytest.raises(ValueError):
        servicio.buscar("   ")
