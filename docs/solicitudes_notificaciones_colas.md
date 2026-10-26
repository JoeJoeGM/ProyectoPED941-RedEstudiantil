# Solicitudes, notificaciones y colas

Módulo de solicitudes de amistad y notificaciones de la Red Estudiantil.
Lenguaje: Python 3. Estructura propia utilizada: `Cola<T>` (FIFO).

## 1. Componentes

| Archivo | Responsabilidad |
|---|---|
| `src/estructuras/cola.py` | `Cola<T>` FIFO con nodos enlazados (encolar y desencolar en O(1)). |
| `src/modelos/solicitud.py` | `Solicitud` (id, emisor, receptor, estado, fecha) y `EstadoSolicitud` (PENDIENTE, ACEPTADA, RECHAZADA). |
| `src/modelos/notificacion.py` | `Notificacion` (id, destinatario, tipo, mensaje, fecha) y `TipoNotificacion`. |
| `src/servicios/gestor_solicitudes.py` | `GestorSolicitudes`: envío, consulta, aceptación y rechazo de solicitudes; procesamiento de notificaciones. |
| `src/red_social.py` | Fachada: expone las operaciones del gestor y crea el nodo del estudiante en el grafo al registrarlo. |
| `src/estructuras/grafo.py` | Grafo de amistades (módulo del compañero de GrafoBFS). Aquí se crea la arista al aceptar. |

## 2. Uso de FIFO

FIFO (primero en entrar, primero en salir) se aplica en dos lugares:

1. **Solicitudes pendientes.** Cada estudiante tiene su propia cola de
   solicitudes recibidas. Al consultarlas aparecen de la más antigua a la más
   reciente, y si se acepta o rechaza sin indicar emisor se atiende la que
   está al frente (la más antigua).
2. **Notificaciones.** Cada estudiante tiene su propia cola de notificaciones.
   Se procesan en el mismo orden en que ocurrieron los eventos.

Por qué una cola y no una lista o una pila: el orden de llegada es el criterio
de atención. Una pila (LIFO) atendería primero lo más reciente y dejaría
esperando indefinidamente lo más antiguo.

La cola guarda una referencia al **frente** (de donde se saca) y otra al
**final** (donde se agrega), por lo que `encolar` y `desencolar` son O(1). No
se usa `list.pop(0)`, que desplaza todos los elementos (O(n)).

## 3. Flujo de operaciones

```
enviar_solicitud(A, B)
   ├─ valida datos, auto-solicitud, existencia, amistad, duplicados
   ├─ encola Solicitud en la cola de pendientes de B
   └─ encola Notificacion SOLICITUD_RECIBIDA en la cola de B

aceptar_solicitud(B, A)
   ├─ saca la solicitud de A de la cola de pendientes de B
   ├─ marca la solicitud ACEPTADA
   ├─ grafo.agregar_arista(A, B)         ← amistad bidireccional
   └─ encola Notificacion SOLICITUD_ACEPTADA en la cola de A

rechazar_solicitud(B, A)
   ├─ saca la solicitud de A de la cola de pendientes de B
   ├─ marca la solicitud RECHAZADA       (no se crea amistad)
   └─ encola Notificacion SOLICITUD_RECHAZADA en la cola de A

procesar_notificaciones(X)
   └─ desencola todas las notificaciones de X, de la más antigua a la más nueva
```

## 4. Casos normales, casos borde y errores

Las operaciones devuelven un valor de `Resultado`; el valor del enum es el
mensaje que se muestra al usuario.

### Casos normales

| Caso | Resultado |
|---|---|
| Enviar solicitud entre dos estudiantes registrados y sin relación previa | `OK`; queda pendiente y el receptor recibe una notificación. |
| Aceptar una solicitud pendiente | `OK`; amistad en el grafo en ambos sentidos; el emisor recibe notificación. |
| Rechazar una solicitud pendiente | `OK`; no hay amistad; el emisor recibe notificación. |
| Procesar notificaciones | Se devuelven en orden FIFO y la cola queda vacía. |

### Casos borde

| Caso | Comportamiento |
|---|---|
| Cola vacía (`desencolar`, `ver_frente`) | Devuelven `None`; no lanzan excepción. |
| Procesar notificaciones sin ninguna | Devuelve lista vacía. Lo mismo para un carnet inexistente. |
| Aceptar/rechazar sin indicar emisor | Se atiende la solicitud más antigua. |
| Resolver una solicitud que está en medio de la cola | El resto conserva su orden FIFO. |
| Rechazar y volver a enviar | Permitido: una solicitud rechazada ya no está pendiente. |
| Espacios alrededor del carnet | Se ignoran (`strip`), igual que en el registro de estudiantes. |

### Errores

| Error | `Resultado` |
|---|---|
| Carnet vacío o solo espacios | `DATOS_INVALIDOS` |
| Solicitud a uno mismo | `AUTO_SOLICITUD` |
| Emisor o receptor no registrado | `ESTUDIANTE_INEXISTENTE` |
| Ya son amigos | `YA_SON_AMIGOS` |
| Ya existe una solicitud pendiente del mismo emisor al mismo receptor | `SOLICITUD_DUPLICADA` |
| El receptor ya le había enviado una solicitud al emisor | `SOLICITUD_INVERSA_PENDIENTE` |
| Aceptar o rechazar una solicitud que no existe (o ya se resolvió) | `SOLICITUD_NO_ENCONTRADA` |

## 5. Decisiones de diseño

- **Solicitud inversa.** Si B ya le envió una solicitud a A, A no puede enviar
  otra a B: debe aceptar la que tiene pendiente. Así no existen dos solicitudes
  cruzadas.
- **Duplicados en O(1).** Además de las colas se mantiene un conjunto
  `(emisor, receptor)` con las solicitudes pendientes. Se actualiza al enviar y
  al resolver, por lo que no hace falta recorrer la cola para detectar un
  duplicado.
- **Una cola por estudiante** (en un diccionario por carnet), en lugar de una
  cola global: consultar o atender lo de un estudiante no obliga a recorrer las
  solicitudes de los demás.
- **Resultados con `Resultado` en vez de `bool`.** El menú necesita explicar
  por qué falló una operación, y un `bool` no distingue entre "duplicada",
  "auto-solicitud" o "inexistente".

## 6. Dificultades encontradas

- **Sacar un elemento del medio de una cola.** Aceptar o rechazar la solicitud
  de un emisor concreto obliga a quitarla de en medio. Se resolvió desencolando
  todos los elementos una vez y volviendo a encolarlos salvo el buscado, con lo
  que el resto conserva su orden y la `Cola` sigue exponiendo solo operaciones
  FIFO. Cuesta O(n) en el tamaño de la cola de ese receptor (no es una
  operación frecuente y las colas son cortas).
- **Mantener sincronizados cola y conjunto de pendientes.** Si una solicitud sale
  de la cola sin salir del conjunto, el emisor quedaría bloqueado como
  "duplicado". Por eso toda salida de la cola pasa por un único método
  (`_tomar_pendiente`).
- **Integración con el grafo.** El grafo venía en un zip aparte con otra
  estructura de carpetas (`estructuras/` en la raíz) y su tabla hash guardaba
  diccionarios en vez de objetos `Estudiante`. Se tomó `grafo.py` tal cual y se
  ubicó en `src/estructuras/`, usando la tabla hash del proyecto base.
- **Nodo del estudiante en el grafo.** `agregar_arista` crea los nodos si faltan,
  pero un estudiante sin amigos no aparecía en el grafo. Ahora
  `RedSocial.registrar_estudiante` llama a `grafo.agregar_nodo`.
- **Cola vacía.** Se decidió devolver `None` en lugar de lanzar excepción, para
  mantener el estilo de `TablaHashEstudiantes.buscar` y evitar `try/except`
  en el menú.

## 7. Evidencia de pruebas

Ejecutar desde la raíz del proyecto:

```
python -m tests.test_solicitudes
python -m tests.test_estudiantes
```

La salida completa está en `docs/evidencia_pruebas.txt`.

| Evidencia requerida | Pruebas |
|---|---|
| Orden de procesamiento | 1, 14, 15, 16 |
| Cola vacía | 2, 17 |
| Solicitud duplicada | 5, 6 |
| Aceptación y rechazo | 9, 10, 11, 12 |
| Solicitud a uno mismo | 4 |
| Integración con el grafo / BFS | 9, 19, 20 |

## 8. Cómo ejecutar

Siempre desde la **raíz del proyecto** y con `-m` (los módulos importan
`src....`, por lo que `python src/main.py` no funciona):

```
python -m src.main                 # programa con menú
python -m tests.test_solicitudes   # pruebas de este módulo
python -m tests.test_estudiantes   # pruebas del módulo de estudiantes
```

Requiere Python 3.8 o superior y no usa librerías externas.
