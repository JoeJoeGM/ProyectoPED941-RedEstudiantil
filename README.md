Proyecto PED941 - Red Estudiantil

Proyecto académico de Programación con Estructuras de Datos. Consiste en el desarrollo de una red social estudiantil mediante la implementación de módulos y estructuras de datos.

1 Descripción del proyecto

Red Estudiantil permite gestionar la información básica de los estudiantes mediante una aplicación de consola desarrollada en Python. También permite administrar relaciones de amistad y generar sugerencias de nuevos contactos mediante el análisis de las conexiones existentes.

2 Funcionalidades implementadas

El módulo de estudiantes permite:

Registrar estudiantes con carnet, nombre y carrera.
Validar que los campos obligatorios no estén vacíos.
Evitar el registro de carnets duplicados.
Buscar estudiantes mediante su carnet.
Listar los estudiantes registrados.
Editar el nombre y la carrera de un estudiante.
Consultar la cantidad de estudiantes registrados.
Registrar relaciones de amistad entre estudiantes existentes.
Consultar los amigos de un estudiante.
Obtener sugerencias de amistad mediante el algoritmo BFS.
Calcular los grados de separación entre estudiantes conectados.
Enviar solicitudes de amistad.
Consultar las solicitudes de amistad pendientes.
Aceptar solicitudes de amistad.
Rechazar solicitudes de amistad.
Procesar notificaciones.

3 Tecnologías utilizadas

Python 3.

Visual Studio Code como entorno de desarrollo.
Git para el control de versiones.
GitHub para alojar el repositorio del proyecto.

4 Arquitectura del proyecto

La aplicación está organizada en módulos para separar las responsabilidades.

ProyectoPED941-RedEstudiantil/
├── docs/
│ └── arquitectura.md
├── src/
│ ├── estructuras/
│ │ ├── tabla_hash.py
│ │ └── grafo.py
│ ├── modelos/
│ │ └── estudiante.py
│ ├── servicios/
│ │ ├── init.py
│ │ └── motor_sugerencias.py
│ ├── main.py
│ └── red_social.py
├── tests/
│ └── test_estudiantes.py
├── .gitignore
└── README.md

Descripción de los componentes

src/main.py: presenta el menú de consola, recibe las opciones del usuario y permite acceder a las funcionalidades del sistema.
src/red_social.py: coordina las operaciones de registro, búsqueda, listado, edición y conteo de estudiantes, además de integrar las funcionalidades de amistades y sugerencias.
src/modelos/estudiante.py: define el modelo de estudiante y sus datos básicos, así como los métodos para actualizar y consultar su información.
src/estructuras/tabla_hash.py: administra los estudiantes mediante una tabla hash implementada con un diccionario de Python. Permite registrar, buscar, listar, editar y contar estudiantes, así como comprobar la existencia de carnets.
src/estructuras/grafo.py: representa las relaciones de amistad entre estudiantes y permite consultar sus conexiones y calcular distancias mediante BFS.
src/servicios/init.py: permite organizar el directorio de servicios como un paquete de Python.
src/servicios/motor_sugerencias.py: genera sugerencias de amistad utilizando las conexiones del grafo y las distancias entre estudiantes.
tests/test_estudiantes.py: contiene las pruebas del módulo de estudiantes.
docs/arquitectura.md: documenta la arquitectura y las decisiones técnicas del proyecto.

5 Requisitos

Python 3 instalado.

Git, si se desea clonar el repositorio.
Un editor de código, como Visual Studio Code.
El módulo utiliza las bibliotecas estándar de Python y no requiere dependencias externas adicionales según la implementación actual.

6 Ejecución del proyecto

Desde la carpeta principal del repositorio, ejecutar:

python -m src.main

Se mostrará un menú con las siguientes opciones:

Registrar estudiante.
Buscar estudiante por carnet.
Listar estudiantes.
Editar estudiante.
Consultar cantidad de estudiantes.
Registrar amistad.
Consultar amigos.
Obtener sugerencias de amistad.
Enviar solicitud de amistad.
Ver solicitudes pendientes.
Aceptar solicitud de amistad.
Rechazar solicitud de amistad.
Procesar notificaciones.
Salir.

7 Ejecución de las pruebas

Desde la carpeta principal del repositorio, ejecutar:

python -m tests.test_estudiantes

Las pruebas del módulo de estudiantes verifican el registro, la validación de carnets duplicados, la búsqueda, el listado, la edición, el rechazo de estudiantes inexistentes, la validación de datos vacíos, la integración con la clase RedSocial y el conteo de estudiantes.

Se ejecutaron nueve pruebas del módulo de estudiantes, todas con resultados satisfactorios. También se realizaron pruebas manuales para comprobar el registro de amistades, la consulta de amigos y la generación de sugerencias con grados de separación.

Las funcionalidades de solicitudes de amistad y notificaciones deben probarse por separado para confirmar su funcionamiento.

8 Responsable del módulo de estudiantes

El Integrante 1 tiene a su cargo la arquitectura inicial, el modelo de estudiante, la tabla hash de estudiantes, la clase principal RedSocial, la documentación del proyecto y la gestión de integraciones mediante ramas.

También participa en la integración de los módulos de grafo y motor de sugerencias desarrollados por los demás integrantes, verificando su comunicación con la estructura central del sistema.

Durante el proceso de integración se realizaron correcciones en los módulos y se comprobó el funcionamiento conjunto de las estructuras involucradas.

La integración con los módulos de los demás integrantes debe respetar los contratos y las responsabilidades acordados por el equipo.

9 Control de versiones e integración

El proyecto utiliza Git para controlar los cambios y GitHub para alojar el repositorio y facilitar la colaboración.

Se trabajó con ramas para desarrollar e integrar modificaciones de manera organizada. Los cambios de integración se publicaron en la rama integracion-tabla-hash. El commit 33ad9b5 incluye correcciones en la tabla hash, el grafo, el motor de sugerencias, la estructura del proyecto y el menú principal.

Posteriormente, se abrió una solicitud de incorporación de cambios (Pull Request) hacia la rama main de GitHub. La incorporación definitiva depende de que dicha solicitud se haya fusionado.