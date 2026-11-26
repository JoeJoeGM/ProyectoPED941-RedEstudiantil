# Proyecto PED941 — Red Estudiantil

Red social estudiantil simplificada. El proyecto implementa las estructuras de datos vistas en clase (tabla hash, grafo, colas FIFO y lista doblemente enlazada) dentro de un sistema con **API REST (FastAPI)** e **interfaz web** (HTML, CSS y JavaScript).


---

## 1. Funcionalidades implementadas

- **Estudiantes y perfiles**: registro con carnet único, búsqueda por carnet y por texto, listado, edición de datos y conteo. El perfil incluye nombre, carrera, correo institucional, ciclo y materias inscritas.
- **Autenticación**: registro e inicio de sesión con contraseñas protegidas mediante PBKDF2-HMAC-SHA256 y tokens de sesión administrados por la API.
- **Amistades y sugerencias**: registro de relaciones bidireccionales en un grafo no dirigido y motor de recomendaciones por **BFS** que sugiere amigos de amigos (exactamente 2 grados de separación) con afinidad académica (misma carrera o materias en común).
- **Solicitudes y notificaciones**: colas FIFO independientes por estudiante, con validación de carnets, prevención de auto-solicitudes, duplicados y solicitudes cruzadas. Al aceptar se crea la amistad en el grafo; al rechazar se notifica al emisor.
- **Publicaciones**: muro general y por grupo, creación, consulta paginada, publicaciones recientes, búsqueda por texto (sin tildes ni distinción de mayúsculas), navegación entre publicaciones vecinas y eliminación con verificación de autoría.
- **Grupos de trabajo**: creación (el creador es el primer miembro), incorporación de integrantes, reglas de permisos (solo el creador retira a otros; cualquier miembro puede salir), publicación exclusiva para miembros y transferencia del liderazgo al miembro más antiguo cuando el creador abandona el grupo.
- **Interfaz web**: inicio de sesión, perfil, directorio, muro, sugerencias, solicitudes, notificaciones y grupos.

---

## 2. Tecnologías utilizadas

- Python 3.10 o superior
- FastAPI y Uvicorn (API REST)
- pytest y httpx (pruebas automatizadas)
- HTML, CSS y JavaScript (frontend)
- Git y GitHub (control de versiones)

---

## 3. Arquitectura del proyecto

```
ProyectoPED941-RedEstudiantil/
├── docs/
│   └── arquitectura.md
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/                       # api.js, app.js y páginas (muro, perfil, grupos, etc.)
├── src/
│   ├── api/
│   │   ├── main.py               # create_app(): registra routers y monta el frontend
│   │   ├── deps.py               # dependencias de autenticación y acceso a RedSocial
│   │   ├── security.py           # hash PBKDF2 y generación de tokens
│   │   ├── routers/              # auth, estudiantes, publicaciones, sugerencias,
│   │   │                         # grupos, solicitudes, notificaciones
│   │   └── schemas/              # modelos Pydantic de entrada/salida
│   ├── estructuras/
│   │   ├── tabla_hash.py         # TablaHashEstudiantes (dict indexado por carnet)
│   │   ├── grafo.py              # Grafo con listas de adyacencia y BFS
│   │   ├── cola.py               # Cola FIFO enlazada (O(1) encolar/desencolar)
│   │   └── lista_doble.py        # ListaDoblementeEnlazada de publicaciones
│   ├── modelos/                  # Estudiante, Publicacion, Solicitud, Notificacion, Grupo
│   ├── servicios/                # GestorSolicitudes, NotificacionesService,
│   │                             # PublicacionesService, GruposService, MotorSugerencias
│   ├── main.py                   # menú de consola (funcionalidades básicas)
│   ├── red_social.py             # clase controladora que integra todos los módulos
│   └── seed.py                   # datos de demostración cargados al iniciar la API
├── tests/                        # 91 pruebas automatizadas
├── requirements.txt
├── pytest.ini
└── README.md
```

### Estructuras de datos principales

| Estructura | Uso en el sistema | Complejidad relevante |
|---|---|---|
| `TablaHashEstudiantes` | Directorio de perfiles indexado por carnet | O(1) promedio para registrar, buscar y editar |
| `Grafo` (listas de adyacencia) | Relaciones de amistad y recorrido BFS | O(V + E) en el BFS; espacio O(V + E) |
| `Cola` enlazada | Solicitudes y notificaciones FIFO | O(1) encolar y desencolar |
| `ListaDoblementeEnlazada` | Muro de publicaciones | O(1) inserción al final; O(p) recorridos y búsqueda |
| Conjunto auxiliar | Detección de solicitudes duplicadas/cruzadas | O(1) promedio |

El BFS del motor de sugerencias utiliza `collections.deque` como cola FIFO; las colas de solicitudes y notificaciones usan la clase `Cola` enlazada implementada en el proyecto.

---

## 4. Requisitos

- Python 3.10 o superior
- Git (opcional, para clonar el repositorio)

Las dependencias están listadas en `requirements.txt`.

---

## 5. Instalación y ejecución

Desde la carpeta raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Sistema web (versión final)

```bash
uvicorn src.api.main:app --reload
```

Abrir en el navegador: **http://127.0.0.1:8000**

- Documentación interactiva de la API: http://127.0.0.1:8000/docs
- Estado del servicio: http://127.0.0.1:8000/api/health

Al iniciar se cargan automáticamente 9 estudiantes de demostración y sus amistades (`src/seed.py`). La contraseña inicial para todos es **`123456`**. Algunos carnets disponibles:

| Carnet | Estudiante |
|---|---|
| `GM251189` | Joel Ernesto Granados Mejía |
| `QR250309` | Karla Guadalupe Quintanilla Ramírez |
| `PR242129` | Josué Elías Portillo Rivas |
| `HM253055` | Alexis Ernesto Hernández Monge |
| `A1251265` | Ana López |
| `DP250157` | David Pérez |
| `LG2562` | Laura Gómez |
| `MT2520` | Miguel Torres |
| `AM250001` | Andrés Montano |

### Menú de consola

```bash
python -m src.main
```

Ofrece registro, búsqueda, listado y edición de estudiantes, registro y consulta de amistades, y obtención de sugerencias. La consola no carga los datos de demostración: el Grafo y la tabla hash comienzan vacíos.

---

## 6. Pruebas

```bash
pytest -q
```

Ejecuta las **91 pruebas** de estudiantes, solicitudes, publicaciones, sugerencias/BFS, grupos y autenticación de la API.

También pueden ejecutarse directamente los módulos de pruebas iniciales:

```bash
python -m tests.test_estudiantes
python -m tests.test_sugerencias
```

---

## 7. Endpoints principales

Todas las rutas tienen el prefijo `/api`. Las operaciones requieren el encabezado `Authorization: Bearer <token>`, salvo `/api/auth/login` y `/api/auth/registro`.

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/auth/login` | Iniciar sesión y obtener token |
| POST | `/api/auth/registro` | Registrar estudiante y obtener token |
| POST | `/api/auth/logout` | Cerrar sesión |
| GET | `/api/auth/me` | Perfil del usuario autenticado |
| GET | `/api/estudiantes` | Listar estudiantes |
| GET | `/api/estudiantes/{carnet}` | Buscar estudiante por carnet |
| PATCH | `/api/estudiantes/{carnet}` | Editar perfil |
| GET | `/api/estudiantes/{carnet}/amigos` | Amigos directos |
| GET | `/api/estudiantes/{carnet}/sugerencias` | Sugerencias BFS a 2 grados |
| POST/GET | `/api/publicaciones` | Crear y listar publicaciones |
| GET | `/api/publicaciones/recientes` | Últimas publicaciones |
| GET | `/api/publicaciones/buscar?q=` | Buscar por texto |
| GET | `/api/publicaciones/{id}/vecinos` | Publicación anterior y siguiente |
| DELETE | `/api/publicaciones/{id}` | Eliminar publicación propia |
| POST | `/api/solicitudes` | Enviar solicitud de amistad |
| GET | `/api/solicitudes/pendientes` | Solicitudes recibidas |
| POST | `/api/solicitudes/aceptar` | Aceptar solicitud |
| POST | `/api/solicitudes/rechazar` | Rechazar solicitud |
| GET | `/api/notificaciones` | Consultar notificaciones |
| POST | `/api/notificaciones/procesar` | Atender notificaciones en orden FIFO |
| GET/POST | `/api/grupos` | Listar y crear grupos |
| GET | `/api/grupos/{id}` | Detalle del grupo |
| POST/DELETE | `/api/grupos/{id}/miembros` | Agregar y retirar integrantes |
| GET/POST | `/api/grupos/{id}/publicaciones` | Publicaciones del grupo |

---

## 8. Limitaciones

- La información se mantiene en memoria: se pierde al reiniciar el servidor. No se utiliza una base de datos persistente.
- Los tokens de sesión se almacenan en memoria y no tienen expiración automática.
- El motor de sugerencias considera únicamente candidatos a dos grados de separación y no pondera otros factores (frecuencia de interacción, grupos compartidos, etc.).

---

## 9. Integrantes

| Integrante | Carnet |
|---|---|
| Joel Ernesto Granados Mejía | GM251189 |
| Karla Guadalupe Quintanilla Ramírez | QR250309 |
| Josué Elías Portillo Rivas | PR242129 |
| Alexis Ernesto Hernández Monge | HM253055 |

**Docente:** Carmen Celia Morales — Programación con Estructuras de Datos, Universidad Don Bosco.
