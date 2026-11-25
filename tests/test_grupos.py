"""
Pruebas del servicio de grupos de trabajo (módulo I3).

Se ejecutan con pytest (-q) o directamente:
    python -m tests.test_grupos
"""
from datetime import datetime

from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.modelos.estudiante import Estudiante
from src.servicios.grupos_service import (
    Conflicto,
    DatosInvalidos,
    GruposService,
    NoEncontrado,
    PermisoDenegado,
)

JOEL, KARLA, JOSUE, ALEXIS, ANA = (
    "GM251189", "QR250309", "PR242129", "HM253055", "A1251265"
)


class PublicacionFalsa:
    """Objeto como el Publicacion de I2: el JSON lo arma convertir()."""

    def __init__(self, id_publicacion, carnet, contenido, grupo_id):
        self.id = id_publicacion
        self.carnet = carnet
        self.contenido = contenido
        self.grupo_id = grupo_id
        self.fecha = datetime.now().isoformat(timespec="seconds")

    def to_dict(self, autor_nombre, autor_carrera=""):
        return {
            "id": self.id, "carnet": self.carnet,
            "autor_nombre": autor_nombre, "autor_carrera": autor_carrera,
            "contenido": self.contenido, "fecha": self.fecha,
            "grupo_id": self.grupo_id,
        }


class PublicacionesFalsas:
    """Doble del PublicacionesService de I2: crear() y listar() devuelven
    objetos, y convertir()/convertir_lista() arman el JSON. Con
    soporta_grupos=False imita la versión actual, que todavía no los admite."""

    def __init__(self, estudiantes, soporta_grupos=True):
        self._estudiantes = estudiantes
        self._soporta_grupos = soporta_grupos
        self.items = []
        if not soporta_grupos:
            # Misma firma que hoy: listar(limite, antes_de), sin grupo_id.
            self.listar = self._listar_sin_grupos

    def crear(self, carnet, contenido, grupo_id=None):
        if not contenido or not contenido.strip():
            raise ValueError("El contenido no puede estar vacío.")

        if grupo_id is not None and not self._soporta_grupos:
            raise ValueError(
                "Las publicaciones en grupos todavía no están disponibles."
            )

        publicacion = PublicacionFalsa(
            len(self.items) + 1, carnet, contenido.strip(), grupo_id
        )
        self.items.insert(0, publicacion)      # más reciente primero
        return publicacion

    def listar(self, limite=20, antes_de=None, grupo_id=None):
        items = [p for p in self.items if p.grupo_id == grupo_id]
        return {"items": items[:limite], "siguiente_cursor": None}

    def _listar_sin_grupos(self, limite=20, antes_de=None):
        return {"items": self.items[:limite], "siguiente_cursor": None}

    def convertir(self, publicacion):
        autor = self._estudiantes.buscar(publicacion.carnet)
        return publicacion.to_dict(autor.nombre, autor.carrera)

    def convertir_lista(self, publicaciones):
        return [self.convertir(p) for p in publicaciones]


def armar(con_publicaciones=True, soporta_grupos=True):
    tabla = TablaHashEstudiantes()

    for carnet, nombre in [
        (JOEL, "Joel Granados"), (KARLA, "Karla Quintanilla"),
        (JOSUE, "Josué Portillo"), (ALEXIS, "Alexis Hernández"),
        (ANA, "Ana López"),
    ]:
        tabla.registrar(Estudiante(carnet, nombre, "Ingeniería"))

    publicaciones = (
        PublicacionesFalsas(tabla, soporta_grupos) if con_publicaciones else None
    )
    return GruposService(tabla, publicaciones), publicaciones


def esperar(error, funcion, *args):
    try:
        funcion(*args)
    except error:
        return

    raise AssertionError(f"Se esperaba {error.__name__}")


def carnets_de(grupo):
    return [m["carnet"] for m in grupo["miembros"]]


# ----------------------------------------------------------------------
# Crear y consultar
# ----------------------------------------------------------------------
def test_crear_grupo_deja_al_creador_como_miembro():
    servicio, _ = armar()
    grupo = servicio.crear(JOEL, "Estructuras de Datos - Equipo 3", "Etapa 3.")

    assert grupo["id"] == 1
    assert grupo["nombre"] == "Estructuras de Datos - Equipo 3"
    assert grupo["descripcion"] == "Etapa 3."
    assert grupo["creador"] == JOEL
    assert grupo["miembros"] == [{"carnet": JOEL, "nombre": "Joel Granados"}]
    assert grupo["total_miembros"] == 1
    datetime.fromisoformat(grupo["fecha"])       # fecha ISO 8601


def test_formato_del_grupo_segun_el_contrato():
    servicio, _ = armar()
    grupo = servicio.crear(JOEL, "G")

    assert set(grupo) == {
        "id", "nombre", "descripcion", "creador",
        "miembros", "total_miembros", "fecha"
    }
    assert grupo["descripcion"] == ""            # opcional


def test_ids_consecutivos_y_listado():
    servicio, _ = armar()
    servicio.crear(JOEL, "Uno")
    servicio.crear(KARLA, "Dos")

    assert [g["id"] for g in servicio.listar()] == [1, 2]
    assert [g["nombre"] for g in servicio.listar()] == ["Uno", "Dos"]


def test_nombre_se_limpia_de_espacios_repetidos():
    servicio, _ = armar()

    assert servicio.crear(JOEL, "  Mi    grupo  ")["nombre"] == "Mi grupo"


def test_crear_con_datos_invalidos():
    servicio, _ = armar()

    esperar(DatosInvalidos, servicio.crear, JOEL, "")
    esperar(DatosInvalidos, servicio.crear, JOEL, "    ")
    esperar(DatosInvalidos, servicio.crear, JOEL, None)
    esperar(DatosInvalidos, servicio.crear, JOEL, "x" * 81)
    esperar(DatosInvalidos, servicio.crear, JOEL, "Ok", "y" * 301)
    esperar(NoEncontrado, servicio.crear, "NO_EXISTE", "Ok")
    assert servicio.listar() == []               # no quedó nada a medias


def test_obtener_grupo_inexistente():
    servicio, _ = armar()

    esperar(NoEncontrado, servicio.obtener, 99)
    esperar(NoEncontrado, servicio.detalle, 99)
    esperar(NoEncontrado, servicio.listar_publicaciones, 99)
    assert servicio.existe(99) is False


# ----------------------------------------------------------------------
# Miembros
# ----------------------------------------------------------------------
def test_cualquiera_puede_unirse_a_si_mismo():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    grupo = servicio.agregar_miembro(1, ANA, ANA)

    assert carnets_de(grupo) == [JOEL, ANA]
    assert grupo["total_miembros"] == 2


def test_unirse_dos_veces_es_conflicto():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    esperar(Conflicto, servicio.agregar_miembro, 1, JOEL, JOEL)   # el creador
    servicio.agregar_miembro(1, ANA, ANA)
    esperar(Conflicto, servicio.agregar_miembro, 1, ANA, ANA)
    assert carnets_de(servicio.obtener(1)) == [JOEL, ANA]


def test_un_miembro_puede_agregar_a_otro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.agregar_miembro(1, KARLA, KARLA)

    # Karla (que no es la creadora) agrega a Josué.
    grupo = servicio.agregar_miembro(1, KARLA, JOSUE)

    assert carnets_de(grupo) == [JOEL, KARLA, JOSUE]


def test_un_no_miembro_no_puede_agregar_a_otro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    esperar(PermisoDenegado, servicio.agregar_miembro, 1, ANA, JOSUE)
    assert carnets_de(servicio.obtener(1)) == [JOEL]


def test_agregar_miembro_con_datos_invalidos():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    esperar(DatosInvalidos, servicio.agregar_miembro, 1, JOEL, "")
    esperar(DatosInvalidos, servicio.agregar_miembro, 1, JOEL, None)
    esperar(NoEncontrado, servicio.agregar_miembro, 1, JOEL, "NO_EXISTE")
    esperar(NoEncontrado, servicio.agregar_miembro, 99, JOEL, ANA)


def test_cualquiera_puede_salir_del_grupo():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.agregar_miembro(1, ANA, ANA)

    servicio.quitar_miembro(1, ANA, ANA)

    assert carnets_de(servicio.obtener(1)) == [JOEL]
    esperar(NoEncontrado, servicio.quitar_miembro, 1, ANA, ANA)   # ya no está


def test_el_creador_puede_quitar_a_otro_miembro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.agregar_miembro(1, KARLA, KARLA)

    servicio.quitar_miembro(1, JOEL, KARLA)

    assert carnets_de(servicio.obtener(1)) == [JOEL]


def test_un_miembro_comun_no_puede_quitar_a_otro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.agregar_miembro(1, KARLA, KARLA)
    servicio.agregar_miembro(1, JOSUE, JOSUE)

    esperar(PermisoDenegado, servicio.quitar_miembro, 1, KARLA, JOSUE)
    esperar(PermisoDenegado, servicio.quitar_miembro, 1, KARLA, JOEL)  # ni al creador
    esperar(PermisoDenegado, servicio.quitar_miembro, 1, ANA, JOSUE)   # ni un extraño
    assert carnets_de(servicio.obtener(1)) == [JOEL, KARLA, JOSUE]


def test_quitar_a_quien_no_es_miembro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    esperar(NoEncontrado, servicio.quitar_miembro, 1, JOEL, ANA)
    esperar(NoEncontrado, servicio.quitar_miembro, 99, JOEL, JOEL)


def test_si_el_creador_sale_el_cargo_pasa_al_miembro_mas_antiguo():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.agregar_miembro(1, KARLA, KARLA)
    servicio.agregar_miembro(1, JOSUE, JOSUE)

    servicio.quitar_miembro(1, JOEL, JOEL)
    grupo = servicio.obtener(1)

    assert grupo["creador"] == KARLA
    assert carnets_de(grupo) == [KARLA, JOSUE]

    # La nueva creadora ya tiene los permisos del cargo.
    servicio.quitar_miembro(1, KARLA, JOSUE)
    assert carnets_de(servicio.obtener(1)) == [KARLA]


def test_si_sale_el_ultimo_miembro_el_grupo_se_elimina():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    servicio.quitar_miembro(1, JOEL, JOEL)

    assert servicio.existe(1) is False
    assert servicio.listar() == []
    esperar(NoEncontrado, servicio.obtener, 1)


def test_es_miembro():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    assert servicio.es_miembro(1, JOEL) is True
    assert servicio.es_miembro(1, ANA) is False
    assert servicio.es_miembro(1, " " + JOEL + " ") is True
    assert servicio.es_miembro(99, JOEL) is False
    assert servicio.es_miembro(1, None) is False


# ----------------------------------------------------------------------
# Publicaciones del grupo
# ----------------------------------------------------------------------
def test_un_miembro_publica_en_el_grupo():
    servicio, publicaciones = armar()
    servicio.crear(JOEL, "G")

    publicacion = servicio.publicar(1, JOEL, "Reunión hoy 6pm.")

    assert publicacion["contenido"] == "Reunión hoy 6pm."
    assert publicacion["grupo_id"] == 1
    assert publicacion["carnet"] == JOEL
    assert servicio.listar_publicaciones(1) == [publicacion]


def test_publicar_sin_ser_miembro_es_403():
    servicio, publicaciones = armar()
    servicio.crear(JOEL, "G")

    esperar(PermisoDenegado, servicio.publicar, 1, ANA, "Hola")
    assert publicaciones.items == []            # no se llegó a crear nada


def test_publicar_en_grupo_inexistente_es_404():
    servicio, _ = armar()

    esperar(NoEncontrado, servicio.publicar, 99, JOEL, "Hola")


def test_publicar_contenido_vacio_lo_rechaza_el_servicio_de_publicaciones():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    esperar(ValueError, servicio.publicar, 1, JOEL, "   ")


def test_publicaciones_del_grupo_no_se_mezclan_con_otros():
    servicio, publicaciones = armar()
    servicio.crear(JOEL, "Uno")
    servicio.crear(KARLA, "Dos")

    servicio.publicar(1, JOEL, "del uno")
    servicio.publicar(2, KARLA, "del dos")
    publicaciones.crear(ANA, "del muro global")     # sin grupo

    assert [p["contenido"] for p in servicio.listar_publicaciones(1)] == ["del uno"]
    assert [p["contenido"] for p in servicio.listar_publicaciones(2)] == ["del dos"]


def test_listar_publicaciones_respeta_limite_y_orden():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    for numero in range(1, 6):
        servicio.publicar(1, JOEL, f"mensaje {numero}")

    recientes = servicio.listar_publicaciones(1, 3)

    assert [p["contenido"] for p in recientes] == [
        "mensaje 5", "mensaje 4", "mensaje 3"
    ]


def test_detalle_incluye_las_publicaciones():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")
    servicio.publicar(1, JOEL, "Hola equipo")

    detalle = servicio.detalle(1)

    assert detalle["id"] == 1 and detalle["total_miembros"] == 1
    assert [p["contenido"] for p in detalle["publicaciones"]] == ["Hola equipo"]


def test_publicar_devuelve_json_con_el_autor():
    servicio, _ = armar()
    servicio.crear(JOEL, "G")

    publicacion = servicio.publicar(1, JOEL, "Hola")

    assert isinstance(publicacion, dict)           # no un objeto Publicacion
    assert publicacion["autor_nombre"] == "Joel Granados"
    assert publicacion["grupo_id"] == 1


def test_si_publicaciones_aun_no_soporta_grupos_el_detalle_no_se_rompe():
    """Versión actual de I2: crear() rechaza grupo_id y listar() no filtra."""
    servicio, publicaciones = armar(soporta_grupos=False)
    servicio.crear(JOEL, "G")
    publicaciones.crear(ANA, "del muro global")

    detalle = servicio.detalle(1)

    assert detalle["publicaciones"] == []          # sin mezclar el muro global
    assert servicio.listar_publicaciones(1) == []
    esperar(ValueError, servicio.publicar, 1, JOEL, "Hola")   # 400 en la API


def test_sin_servicio_de_publicaciones():
    servicio, _ = armar(con_publicaciones=False)
    servicio.crear(JOEL, "G")

    assert servicio.detalle(1)["publicaciones"] == []
    assert servicio.listar_publicaciones(1) == []
    try:
        servicio.publicar(1, JOEL, "Hola")
    except RuntimeError:
        return
    raise AssertionError("Se esperaba RuntimeError")


# ----------------------------------------------------------------------
def main():
    pruebas = [
        (nombre, funcion) for nombre, funcion in sorted(globals().items())
        if nombre.startswith("test_") and callable(funcion)
    ]

    for nombre, funcion in pruebas:
        funcion()
        print(f"OK  {nombre}")

    print(f"\n{len(pruebas)} pruebas finalizaron correctamente.")


if __name__ == "__main__":
    main()
