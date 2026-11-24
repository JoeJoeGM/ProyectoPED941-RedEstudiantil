from src.api.security import hash_password

PASSWORD_INICIAL = "123456"

ESTUDIANTES = [
    (
        "GM251189",
        "Joel Ernesto Granados Mejía",
        "Ingeniería en Computación",
        "Ciclo 5",
        ["PED", "MDBA"],
        "joel.granados@udb.edu.sv",
    ),
    (
        "QR250309",
        "Karla Guadalupe Quintanilla Ramírez",
        "Ingeniería en Software",
        "Ciclo 5",
        ["PED", "BD"],
        "kquintanilla@udb.edu.sv",
    ),
    (
        "PR242129",
        "Josué Elías Portillo Rivas",
        "Ingeniería en Computación",
        "Ciclo 5",
        ["PED", "POO"],
        "josue.portillo@udb.edu.sv",
    ),
    (
        "HM253055",
        "Alexis Ernesto Hernández Monge",
        "Ingeniería en Software",
        "Ciclo 5",
        ["MDBA", "POO"],
        "alexis.hernandez@udb.edu.sv",
    ),
    (
        "A1251265",
        "Ana López",
        "Ingeniería en Computación",
        "Ciclo 5",
        ["PED"],
        "ana.lopez@udb.edu.sv",
    ),
    (
        "DP250157",
        "David Pérez",
        "Ingeniería en Computación",
        "Ciclo 4",
        ["PED", "POO"],
        "david.perez@udb.edu.sv",
    ),
    (
        "LG2562",
        "Laura Gómez",
        "Ingeniería en Software",
        "Ciclo 3",
        ["MDBA", "FISICA"],
        "laura.gomez@udb.edu.sv",
    ),
    (
        "MT2520",
        "Miguel Torres",
        "Licenciatura en Administración",
        "Ciclo 2",
        ["MAT"],
        "miguel.torres@udb.edu.sv",
    ),
    (
        "AM250001",
        "Andrés Montano",
        "Ingeniería en Computación",
        "Ciclo 5",
        ["PED", "MDBA"],
        "andres.montano@udb.edu.sv",
    ),
]

AMISTADES = [
    ("GM251189", "A1251265"),
    ("A1251265", "DP250157"),
    ("A1251265", "LG2562"),
    ("A1251265", "AM250001"),
    ("GM251189", "PR242129"),
    ("PR242129", "QR250309"),
    ("QR250309", "HM253055"),
]


def cargar_datos(red) -> None:
    """Carga los datos de demostración si la red está vacía.

    Por ahora cubre estudiantes y amistades. Las solicitudes,
    notificaciones, publicaciones y grupos se agregan cuando sus
    servicios estén disponibles.
    """
    if red.cantidad_estudiantes() > 0:
        return

    for carnet, nombre, carrera, ciclo, materias, correo in ESTUDIANTES:
        red.registrar_estudiante(
            carnet,
            nombre,
            carrera,
            correo=correo,
            ciclo=ciclo,
            materias=materias,
            password_hash=hash_password(PASSWORD_INICIAL),
        )

    for carnet1, carnet2 in AMISTADES:
        red.registrar_amistad(carnet1, carnet2)
