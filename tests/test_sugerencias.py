"""
Pruebas del grafo, el BFS y el motor de sugerencias (módulo I3).

Se ejecutan con pytest (-q) o directamente:
    python -m tests.test_sugerencias
"""
from pathlib import Path

from src.estructuras.grafo import Grafo
from src.estructuras.tabla_hash import TablaHashEstudiantes
from src.modelos.estudiante import Estudiante
from src.servicios.motor_sugerencias import MotorSugerencias

# Datos de demostración de la sección 10 del plan.
ESTUDIANTES_SEED = [
    ("GM251189", "Joel Ernesto Granados Mejía", "Ingeniería en Computación", ["PED", "MDBA"]),
    ("QR250309", "Karla Guadalupe Quintanilla Ramírez", "Ingeniería en Software", ["PED", "BD"]),
    ("PR242129", "Josué Elías Portillo Rivas", "Ingeniería en Computación", ["PED", "POO"]),
    ("HM253055", "Alexis Ernesto Hernández Monge", "Ingeniería en Software", ["MDBA", "POO"]),
    ("A1251265", "Ana López", "Ingeniería en Computación", ["PED"]),
    ("DP250157", "David Pérez", "Ingeniería en Computación", ["PED", "POO"]),
    ("LG2562", "Laura Gómez", "Ingeniería en Software", ["MDBA", "FISICA"]),
    ("MT2520", "Miguel Torres", "Licenciatura en Administración", ["MAT"]),
    ("AM250001", "Andrés Montano", "Ingeniería en Computación", ["PED", "MDBA"]),
]
AMISTADES_SEED = [
    ("GM251189", "A1251265"), ("A1251265", "DP250157"),
    ("A1251265", "LG2562"), ("A1251265", "AM250001"),
    ("GM251189", "PR242129"), ("PR242129", "QR250309"),
    ("QR250309", "HM253055"),
]
# (de, para): QR, HM y DP le escribieron a Joel; Joel le escribió a Miguel.
PENDIENTES_SEED = {
    ("QR250309", "GM251189"), ("HM253055", "GM251189"),
    ("DP250157", "GM251189"), ("GM251189", "MT2520"),
}


def crear_estudiante(carnet, nombre, carrera, materias=None):
    estudiante = Estudiante(carnet, nombre, carrera)
    # Se asigna por atributo para funcionar con el modelo actual y con el
    # extendido (materias, correo, ciclo...).
    estudiante.materias = list(materias or [])
    return estudiante


def armar(estudiantes=ESTUDIANTES_SEED, amistades=AMISTADES_SEED):
    tabla = TablaHashEstudiantes()
    grafo = Grafo()

    for carnet, nombre, carrera, materias in estudiantes:
        tabla.registrar(crear_estudiante(carnet, nombre, carrera, materias))
        grafo.agregar_nodo(carnet)

    for a, b in amistades:
        grafo.agregar_arista(a, b)

    return tabla, grafo, MotorSugerencias(grafo, tabla)


def carnets(sugerencias):
    return [s["carnet"] for s in sugerencias]


# ----------------------------------------------------------------------
# Grafo y BFS
# ----------------------------------------------------------------------
def test_grafo_distancias_bfs():
    tabla, grafo, _ = armar()

    assert grafo.distancias_bfs("GM251189") == {
        "GM251189": 0,
        "A1251265": 1, "PR242129": 1,
        "DP250157": 2, "LG2562": 2, "AM250001": 2, "QR250309": 2,
        "HM253055": 3,
    }


def test_grafo_con_ciclos_no_se_cicla():
    grafo = Grafo()
    for a, b in [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")]:
        grafo.agregar_arista(a, b)

    assert grafo.distancias_bfs("A") == {"A": 0, "B": 1, "C": 1, "D": 2}


def test_grafo_nodos_aislados_y_origen_inexistente():
    grafo = Grafo()
    grafo.agregar_nodo("SOLO")

    assert grafo.distancias_bfs("SOLO") == {"SOLO": 0}
    assert grafo.distancias_bfs("NO_EXISTE") == {}


def test_grafo_aristas():
    grafo = Grafo()

    assert grafo.agregar_arista("A", "B") is True
    assert grafo.agregar_arista("A", "B") is False      # repetida
    assert grafo.agregar_arista("B", "A") is False      # misma amistad
    assert grafo.agregar_arista("A", "A") is False      # consigo mismo
    assert grafo.obtener_vecinos("A") == ["B"]
    assert grafo.obtener_vecinos("B") == ["A"]


def test_grafo_son_amigos_es_alias_de_amigos():
    grafo = Grafo()
    grafo.agregar_arista("A", "B")

    assert grafo.son_amigos("A", "B") is True
    assert grafo.son_amigos("B", "A") is True
    assert grafo.son_amigos("A", "C") is False
    assert grafo.son_amigos("A", "B") == grafo.amigos("A", "B")


def test_grafo_obtener_vecinos_devuelve_copia():
    grafo = Grafo()
    grafo.agregar_arista("A", "B")

    vecinos = grafo.obtener_vecinos("A")
    vecinos.append("INTRUSO")

    assert grafo.obtener_vecinos("A") == ["B"]
    assert grafo.obtener_vecinos("NO_EXISTE") == []


def test_atributo_adyacencia_bien_escrito():
    antiguo = "ady" + "asencia"   # el nombre mal escrito, partido a propósito
    grafo = Grafo()
    grafo.agregar_arista("A", "B")

    assert grafo.adyacencia == {"A": ["B"], "B": ["A"]}
    assert not hasattr(grafo, antiguo)

    raiz = Path(__file__).resolve().parents[1]
    restos = [
        str(ruta.relative_to(raiz))
        for carpeta in ("src", "tests")
        for ruta in (raiz / carpeta).rglob("*.py")
        if antiguo in ruta.read_text(encoding="utf-8")
    ]

    assert restos == [], f"Todavía usan el nombre antiguo: {restos}"


# ----------------------------------------------------------------------
# Motor de sugerencias
# ----------------------------------------------------------------------
def test_sugerencias_seed_para_joel():
    _, _, motor = armar()
    sugerencias = motor.obtener_sugerencias("GM251189")

    # Solo amigos de amigos (2 grados), con afinidad.
    assert set(carnets(sugerencias)) == {
        "DP250157", "AM250001", "QR250309", "LG2562"
    }
    assert all(s["grados_separacion"] == 2 for s in sugerencias)

    # Nunca: él mismo, amigos directos, sin conexión ni a 3 grados.
    for excluido in ("GM251189", "A1251265", "PR242129", "MT2520", "HM253055"):
        assert excluido not in carnets(sugerencias)


def test_sugerencias_motivo_y_materias_comunes():
    _, _, motor = armar()
    por_carnet = {s["carnet"]: s for s in motor.obtener_sugerencias("GM251189")}

    david = por_carnet["DP250157"]
    assert david["motivo"] == "Misma carrera y materias en común"
    assert david["materias_comunes"] == ["PED"]

    andres = por_carnet["AM250001"]
    assert andres["motivo"] == "Misma carrera y materias en común"
    assert andres["materias_comunes"] == ["PED", "MDBA"]

    karla = por_carnet["QR250309"]
    assert karla["motivo"] == "Materias en común"
    assert karla["materias_comunes"] == ["PED"]

    laura = por_carnet["LG2562"]
    assert laura["motivo"] == "Materias en común"
    assert laura["materias_comunes"] == ["MDBA"]


def test_sugerencias_formato_del_contrato():
    _, _, motor = armar()
    sugerencia = motor.obtener_sugerencias("GM251189")[0]

    assert set(sugerencia) == {
        "carnet", "nombre", "carrera",
        "grados_separacion", "motivo", "materias_comunes"
    }


def test_sugerencias_orden_por_afinidad_y_nombre():
    _, _, motor = armar()

    # Misma carrera primero (más materias en común antes), luego solo
    # materias en común; a igualdad, por nombre.
    assert carnets(motor.obtener_sugerencias("GM251189")) == [
        "AM250001", "DP250157", "QR250309", "LG2562"
    ]


def test_filtro_de_pendientes_en_cualquier_direccion():
    _, _, motor = armar()
    motor.establecer_filtro_pendientes(
        lambda a, b: (a, b) in PENDIENTES_SEED or (b, a) in PENDIENTES_SEED
    )

    # David y Karla ya le escribieron a Joel: no se les vuelve a sugerir.
    assert carnets(motor.obtener_sugerencias("GM251189")) == [
        "AM250001", "LG2562"
    ]


def test_filtro_de_pendientes_solo_enviadas_por_el_usuario():
    _, _, motor = armar()
    motor.establecer_filtro_pendientes(lambda a, b: (a, b) in PENDIENTES_SEED)

    # Joel solo le escribió a Miguel (que no es candidato): no cambia nada.
    assert len(motor.obtener_sugerencias("GM251189")) == 4


def test_filtro_de_pendientes_se_puede_quitar():
    _, _, motor = armar()
    motor.establecer_filtro_pendientes(lambda a, b: True)
    assert motor.obtener_sugerencias("GM251189") == []

    motor.establecer_filtro_pendientes(None)
    assert len(motor.obtener_sugerencias("GM251189")) == 4


def test_sin_afinidad_no_se_sugiere():
    estudiantes = [
        ("A", "Ana", "Medicina", ["ANAT"]),
        ("B", "Beto", "Medicina", ["ANAT"]),
        ("C", "Carlos", "Derecho", ["PENAL"]),     # 2 grados, sin nada en común
        ("D", "Diana", "Derecho", ["ANAT"]),       # 2 grados, materia en común
    ]
    _, _, motor = armar(estudiantes, [("A", "B"), ("B", "C"), ("B", "D")])

    assert carnets(motor.obtener_sugerencias("A")) == ["D"]


def test_empate_de_afinidad_se_ordena_por_nombre():
    # Mismo motivo y mismas materias en común: manda el nombre (sin tildes
    # ni mayúsculas), no el orden de registro ni el largo del nombre.
    estudiantes = [
        ("A", "Origen", "Una", ["X"]),
        ("B", "Puente", "Otra", []),
        ("C", "Zacarías Montenegro Ruiz", "Distinta", ["X"]),
        ("D", "Ana", "Distinta", ["X"]),
        ("E", "Álvaro", "Distinta", ["X"]),
        ("F", "mario", "Distinta", ["X"]),
    ]
    amistades = [("A", "B"), ("B", "C"), ("B", "D"), ("B", "E"), ("B", "F")]
    _, _, motor = armar(estudiantes, amistades)

    assert [s["nombre"] for s in motor.obtener_sugerencias("A")] == [
        "Álvaro", "Ana", "mario", "Zacarías Montenegro Ruiz"
    ]


def test_afinidad_ignora_tildes_mayusculas_y_espacios():
    estudiantes = [
        ("A", "Ana", "Ingeniería en Computación", ["Ped", " MDBA "]),
        ("B", "Beto", "Otra", []),
        ("C", "Carla", "INGENIERIA  EN COMPUTACION", ["ped"]),
    ]
    _, _, motor = armar(estudiantes, [("A", "B"), ("B", "C")])
    sugerencia = motor.obtener_sugerencias("A")[0]

    assert sugerencia["carnet"] == "C"
    assert sugerencia["motivo"] == "Misma carrera y materias en común"
    assert sugerencia["materias_comunes"] == ["Ped"]


def test_solo_se_sugiere_a_exactamente_dos_grados():
    estudiantes = [(c, c, "Misma", ["X"]) for c in "ABCD"]
    _, _, motor = armar(estudiantes, [("A", "B"), ("B", "C"), ("C", "D")])

    assert carnets(motor.obtener_sugerencias("A")) == ["C"]   # D está a 3


def test_estudiante_inexistente_o_sin_amigos_no_tiene_sugerencias():
    _, _, motor = armar()

    assert motor.obtener_sugerencias("NO_EXISTE") == []
    assert motor.obtener_sugerencias("MT2520") == []      # sin conexiones
    assert motor.obtener_sugerencias("  GM251189  ") != []  # ignora espacios


def test_limite_de_sugerencias():
    _, _, motor = armar()

    assert len(motor.obtener_sugerencias("GM251189", 2)) == 2
    assert len(motor.obtener_sugerencias("GM251189", 99)) == 4
    assert motor.obtener_sugerencias("GM251189", 0) == []
    assert carnets(motor.obtener_sugerencias("GM251189", 1)) == ["AM250001"]


def test_modelo_sin_materias_usa_solo_la_carrera():
    tabla = TablaHashEstudiantes()
    grafo = Grafo()
    for carnet, carrera in [("A", "X"), ("B", "Y"), ("C", "X")]:
        tabla.registrar(Estudiante(carnet, carnet, carrera))  # sin .materias
    grafo.agregar_arista("A", "B")
    grafo.agregar_arista("B", "C")

    sugerencia = MotorSugerencias(grafo, tabla).obtener_sugerencias("A")[0]

    assert sugerencia["carnet"] == "C"
    assert sugerencia["motivo"] == "Misma carrera"
    assert sugerencia["materias_comunes"] == []


def test_motor_acepta_la_fachada_en_lugar_de_la_tabla():
    """Mientras la fachada RedSocial se migra, el menú de consola sigue
    funcionando: MotorSugerencias(grafo, red_social)."""
    tabla, grafo, _ = armar()

    class FachadaFalsa:
        def buscar_estudiante(self, carnet):
            return tabla.buscar(carnet.strip())

    motor = MotorSugerencias(grafo, FachadaFalsa())

    assert len(motor.obtener_sugerencias("GM251189")) == 4


# ----------------------------------------------------------------------
# CP-08 a CP-12: portados de estructuras/pruebas/test_grafo_bfs.py (prototipo
# con diccionarios) al modelo final, con los mismos datos y comprobaciones.
# ----------------------------------------------------------------------
ESTUDIANTES_CP = [
    ("GM251189", "Joel Granados", "Ingenieria", ["PED"]),
    ("A1251265", "Ana Lopez", "Ingenieria", ["PED"]),
    ("DP250157", "David Perez", "Ingenieria", ["PED"]),
    ("AISLADO01", "Pedro Solo", "Derecho", ["DER"]),
]


def test_cp08_amistad_valida():
    _, grafo, _ = armar(ESTUDIANTES_CP, [])

    assert grafo.agregar_arista("GM251189", "A1251265") is True
    assert grafo.son_amigos("GM251189", "A1251265") is True
    assert grafo.son_amigos("A1251265", "GM251189") is True


def test_cp09_amistad_duplicada_no_se_duplica():
    _, grafo, _ = armar(ESTUDIANTES_CP, [])
    grafo.agregar_arista("GM251189", "A1251265")

    assert grafo.agregar_arista("GM251189", "A1251265") is False
    assert grafo.obtener_vecinos("GM251189") == ["A1251265"]
    assert grafo.obtener_vecinos("A1251265") == ["GM251189"]


def test_cp10_cp12_amigo_de_amigo_con_afinidad_academica():
    _, grafo, motor = armar(ESTUDIANTES_CP, [])
    grafo.agregar_arista("GM251189", "A1251265")
    grafo.agregar_arista("A1251265", "DP250157")     # Ana es amiga de David

    sugerencias = motor.obtener_sugerencias("GM251189")

    assert carnets(sugerencias) == ["DP250157"]
    assert sugerencias[0]["grados_separacion"] == 2
    assert sugerencias[0]["materias_comunes"] == ["PED"]


def test_cp11_nodo_aislado_no_tiene_sugerencias():
    _, grafo, motor = armar(ESTUDIANTES_CP, [])
    grafo.agregar_arista("GM251189", "A1251265")
    grafo.agregar_arista("A1251265", "DP250157")

    # AISLADO01 está registrado y tiene nodo, pero ninguna amistad.
    assert motor.obtener_sugerencias("AISLADO01") == []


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
