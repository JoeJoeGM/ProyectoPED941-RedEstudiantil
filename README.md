Proyecto PED941 - Red Estudiantil

Proyecto académico de Programación con Estructuras de Datos. Consiste en el desarrollo de una red social estudiantil mediante la implementación de módulos y estructuras de datos.

1 Descripción del proyecto

Red Estudiantil permite gestionar la información básica de los estudiantes mediante una aplicación de consola desarrollada en Python.

2 Funcionalidades implementadas

El módulo de estudiantes permite:

* Registrar estudiantes con carnet, nombre y carrera.
* Validar que los campos obligatorios no estén vacíos.
* Evitar el registro de carnets duplicados.
* Buscar estudiantes mediante su carnet.
* Listar los estudiantes registrados.
* Editar el nombre y la carrera de un estudiante.
* Consultar la cantidad de estudiantes registrados.

3 Tecnologías utilizadas

* Python 3.
* Visual Studio Code como entorno de desarrollo.
* Git para el control de versiones.
* GitHub para alojar el repositorio del proyecto.

4 Arquitectura del proyecto

La aplicación está organizada en módulos para separar las responsabilidades.

ProyectoPED941-RedEstudiantil/
├── docs/
│   └── arquitectura.md
├── src/
│   ├── estructuras/
│   │   └── tabla_hash.py
│   ├── modelos/
│   │   └── estudiante.py
│   ├── main.py
│   └── red_social.py
├── tests/
│   └── test_estudiantes.py
├── .gitignore
└── README.md

Descripción de los componentes

* `src/main.py`: presenta el menú de consola y recibe las opciones del usuario.
* `src/red_social.py`: coordina las operaciones de registro, búsqueda, listado, edición y conteo de estudiantes.
* `src/modelos/estudiante.py`: define el modelo de estudiante y sus datos básicos.
* `src/estructuras/tabla_hash.py`: administra los estudiantes mediante una tabla hash implementada con un diccionario de Python.
* `tests/test_estudiantes.py`: contiene las pruebas del módulo de estudiantes.
* `docs/arquitectura.md`: documenta la arquitectura y las decisiones técnicas del proyecto.

5 Requisitos

* Python 3 instalado.
* Git, si se desea clonar el repositorio.
* Un editor de código, como Visual Studio Code.

El módulo de estudiantes utiliza las bibliotecas estándar de Python y no requiere dependencias externas adicionales según la implementación actual.

6 Ejecución del proyecto

Desde la carpeta principal del repositorio, ejecutar:

python -m src.main

Se mostrará un menú con las siguientes opciones:

1. Registrar estudiante.
2. Buscar estudiante por carnet.
3. Listar estudiantes.
4. Editar estudiante.
5. Consultar cantidad de estudiantes.
6. Salir.

7 Ejecución de las pruebas

Desde la carpeta principal del repositorio, ejecutar:

python -m tests.test_estudiantes


Las pruebas del módulo de estudiantes verifican el registro, la validación de carnets duplicados, la búsqueda, el listado, la edición, el rechazo de datos vacíos y el conteo de estudiantes.

8 Responsable del módulo de estudiantes

El Integrante 1 tiene a su cargo la arquitectura inicial, el modelo de estudiante, la tabla hash de estudiantes, la clase principal `RedSocial`, la documentación del proyecto y la gestión de integraciones mediante ramas.

La integración con los módulos de los demás integrantes debe respetar los contratos y las responsabilidades acordados por el equipo.
