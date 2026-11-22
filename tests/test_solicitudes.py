from src.estructuras.cola import Cola
from src.modelos.solicitud import EstadoSolicitud
from src.modelos.notificacion import TipoNotificacion
from src.red_social import RedSocial
from src.servicios.gestor_solicitudes import Resultado


def crear_red():
    red = RedSocial()

    red.registrar_estudiante("GM251189", "Joel", "Ingenieria")
    red.registrar_estudiante("A1251265", "Ana", "Sistemas")
    red.registrar_estudiante("DP250157", "David", "Sistemas")
    red.registrar_estudiante("LG2562", "Laura", "Ingenieria")

    return red


# ----------------------------------------------------------------------
# Cola<T>
# ----------------------------------------------------------------------
def probar_cola_orden_fifo():
    cola = Cola()

    cola.encolar("primero")
    cola.encolar("segundo")
    cola.encolar("tercero")

    assert cola.tamano() == 3
    assert cola.ver_frente() == "primero"
    assert cola.a_lista() == ["primero", "segundo", "tercero"]

    assert cola.desencolar() == "primero"
    assert cola.desencolar() == "segundo"
    assert cola.desencolar() == "tercero"

    print("PRUEBA 1: La cola respeta el orden FIFO")


def probar_cola_vacia():
    cola = Cola()

    assert cola.esta_vacia() is True
    assert cola.tamano() == 0
    assert cola.desencolar() is None
    assert cola.ver_frente() is None
    assert cola.a_lista() == []

    # Se vaci­a despues de usarla y sigue funcionando.
    cola.encolar(1)
    assert cola.desencolar() == 1
    assert cola.esta_vacia() is True
    assert cola.desencolar() is None

    cola.encolar(2)
    assert cola.ver_frente() == 2
    assert cola.tamano() == 1

    print("PRUEBA 2: Cola vaci­a manejada correctamente")


# ----------------------------------------------------------------------
# Enviar solicitud
# ----------------------------------------------------------------------
def probar_enviar_solicitud():
    red = crear_red()

    resultado = red.enviar_solicitud("GM251189", "A1251265")

    assert resultado is Resultado.OK

    pendientes = red.consultar_solicitudes_pendientes("A1251265")

    assert len(pendientes) == 1
    assert pendientes[0].emisor == "GM251189"
    assert pendientes[0].receptor == "A1251265"
    assert pendientes[0].estado is EstadoSolicitud.PENDIENTE

    # El emisor no tiene nada pendiente y todavi­a no son amigos.
    assert red.consultar_solicitudes_pendientes("GM251189") == []
    assert red.grafo.amigos("GM251189", "A1251265") is False

    # El receptor recibe una notificacion.
    assert red.cantidad_notificaciones("A1251265") == 1

    print("PRUEBA 3: Envi­o de solicitud correcto")


def probar_solicitud_a_uno_mismo():
    red = crear_red()

    resultado = red.enviar_solicitud("GM251189", "GM251189")

    assert resultado is Resultado.AUTO_SOLICITUD
    assert red.consultar_solicitudes_pendientes("GM251189") == []
    assert red.cantidad_notificaciones("GM251189") == 0

    print("PRUEBA 4: Rechazo de solicitud a uno mismo correcto")


def probar_solicitud_duplicada():
    red = crear_red()

    assert red.enviar_solicitud("GM251189", "A1251265") is Resultado.OK

    resultado = red.enviar_solicitud("GM251189", "A1251265")

    assert resultado is Resultado.SOLICITUD_DUPLICADA
    assert len(red.consultar_solicitudes_pendientes("A1251265")) == 1
    assert red.cantidad_notificaciones("A1251265") == 1

    print("PRUEBA 5: Rechazo de solicitud duplicada correcto")


def probar_solicitud_inversa_pendiente():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")

    resultado = red.enviar_solicitud("A1251265", "GM251189")

    assert resultado is Resultado.SOLICITUD_INVERSA_PENDIENTE
    assert red.consultar_solicitudes_pendientes("GM251189") == []

    print("PRUEBA 6: Rechazo de solicitud inversa pendiente correcto")


def probar_solicitud_con_estudiante_inexistente():
    red = crear_red()

    assert (
        red.enviar_solicitud("GM251189", "NOEXISTE")
        is Resultado.ESTUDIANTE_INEXISTENTE
    )
    assert (
        red.enviar_solicitud("NOEXISTE", "GM251189")
        is Resultado.ESTUDIANTE_INEXISTENTE
    )
    assert red.consultar_solicitudes_pendientes("GM251189") == []

    print("PRUEBA 7: Rechazo de estudiantes inexistentes correcto")


def probar_solicitud_con_datos_vacios():
    red = crear_red()

    assert red.enviar_solicitud("", "A1251265") is Resultado.DATOS_INVALIDOS
    assert red.enviar_solicitud("GM251189", "") is Resultado.DATOS_INVALIDOS
    assert red.enviar_solicitud("   ", "   ") is Resultado.DATOS_INVALIDOS

    # Los espacios alrededor del carnet se ignoran.
    assert red.enviar_solicitud("  GM251189 ", " A1251265  ") is Resultado.OK

    print("PRUEBA 8: Validacion de datos vaci­os correcta")


# ----------------------------------------------------------------------
# Aceptar y rechazar
# ----------------------------------------------------------------------
def probar_aceptar_solicitud():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")

    resultado = red.aceptar_solicitud("A1251265", "GM251189")

    assert resultado is Resultado.OK

    # Integracion con el grafo: amistad bidireccional.
    assert red.grafo.amigos("GM251189", "A1251265") is True
    assert red.grafo.amigos("A1251265", "GM251189") is True
    assert red.grafo.obtener_vecinos("GM251189") == ["A1251265"]
    assert red.grafo.obtener_vecinos("A1251265") == ["GM251189"]

    # Ya no queda pendiente.
    assert red.consultar_solicitudes_pendientes("A1251265") == []

    # El emisor recibe la notificacion de aceptacion.
    notificaciones = red.procesar_notificaciones("GM251189")

    assert len(notificaciones) == 1
    assert notificaciones[0].tipo is TipoNotificacion.SOLICITUD_ACEPTADA
    assert "Ana" in notificaciones[0].mensaje

    print("PRUEBA 9: Aceptacion de solicitud y amistad en el grafo correctas")


def probar_rechazar_solicitud():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")

    resultado = red.rechazar_solicitud("A1251265", "GM251189")

    assert resultado is Resultado.OK

    # No se crea amistad en el grafo.
    assert red.grafo.amigos("GM251189", "A1251265") is False
    assert red.grafo.obtener_vecinos("GM251189") == []
    assert red.grafo.obtener_vecinos("A1251265") == []

    # Ya no queda pendiente.
    assert red.consultar_solicitudes_pendientes("A1251265") == []

    # El emisor recibe la notificacion de rechazo.
    notificaciones = red.procesar_notificaciones("GM251189")

    assert len(notificaciones) == 1
    assert notificaciones[0].tipo is TipoNotificacion.SOLICITUD_RECHAZADA

    print("PRUEBA 10: Rechazo de solicitud correcto")


def probar_reenviar_despues_de_rechazo():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")
    red.rechazar_solicitud("A1251265", "GM251189")

    assert red.enviar_solicitud("GM251189", "A1251265") is Resultado.OK
    assert len(red.consultar_solicitudes_pendientes("A1251265")) == 1

    print("PRUEBA 11: Se puede reenviar una solicitud rechazada")


def probar_aceptar_o_rechazar_sin_solicitud():
    red = crear_red()

    assert (
        red.aceptar_solicitud("A1251265", "GM251189")
        is Resultado.SOLICITUD_NO_ENCONTRADA
    )
    assert (
        red.rechazar_solicitud("A1251265", "GM251189")
        is Resultado.SOLICITUD_NO_ENCONTRADA
    )
    assert red.aceptar_solicitud("A1251265") is Resultado.SOLICITUD_NO_ENCONTRADA
    assert (
        red.aceptar_solicitud("NOEXISTE", "GM251189")
        is Resultado.ESTUDIANTE_INEXISTENTE
    )
    assert red.aceptar_solicitud("", "GM251189") is Resultado.DATOS_INVALIDOS
    assert red.aceptar_solicitud("A1251265", "  ") is Resultado.DATOS_INVALIDOS

    # Resolver dos veces la misma solicitud: la segunda ya no existe.
    red.enviar_solicitud("GM251189", "A1251265")

    assert red.aceptar_solicitud("A1251265", "GM251189") is Resultado.OK
    assert (
        red.aceptar_solicitud("A1251265", "GM251189")
        is Resultado.SOLICITUD_NO_ENCONTRADA
    )
    assert (
        red.rechazar_solicitud("A1251265", "GM251189")
        is Resultado.SOLICITUD_NO_ENCONTRADA
    )

    print("PRUEBA 12: Aceptar o rechazar sin solicitud pendiente correcto")


def probar_solicitud_entre_amigos():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")
    red.aceptar_solicitud("A1251265", "GM251189")

    assert (
        red.enviar_solicitud("GM251189", "A1251265")
        is Resultado.YA_SON_AMIGOS
    )
    assert (
        red.enviar_solicitud("A1251265", "GM251189")
        is Resultado.YA_SON_AMIGOS
    )

    print("PRUEBA 13: Rechazo de solicitud entre amigos correcto")


# ----------------------------------------------------------------------
# Orden FIFO
# ----------------------------------------------------------------------
def probar_orden_fifo_solicitudes():
    red = crear_red()

    red.enviar_solicitud("GM251189", "LG2562")
    red.enviar_solicitud("A1251265", "LG2562")
    red.enviar_solicitud("DP250157", "LG2562")

    emisores = [
        s.emisor for s in red.consultar_solicitudes_pendientes("LG2562")
    ]

    assert emisores == ["GM251189", "A1251265", "DP250157"]

    # Sin indicar emisor se atiende la mas antigua.
    assert red.aceptar_solicitud("LG2562") is Resultado.OK
    assert red.grafo.amigos("LG2562", "GM251189") is True

    assert red.rechazar_solicitud("LG2562") is Resultado.OK
    assert red.grafo.amigos("LG2562", "A1251265") is False

    pendientes = red.consultar_solicitudes_pendientes("LG2562")

    assert [s.emisor for s in pendientes] == ["DP250157"]

    print("PRUEBA 14: Solicitudes atendidas en orden FIFO")


def probar_extraer_del_medio_conserva_orden():
    red = crear_red()

    red.enviar_solicitud("GM251189", "LG2562")
    red.enviar_solicitud("A1251265", "LG2562")
    red.enviar_solicitud("DP250157", "LG2562")

    # Se resuelve la del medio; las demas conservan su orden.
    assert red.aceptar_solicitud("LG2562", "A1251265") is Resultado.OK

    emisores = [
        s.emisor for s in red.consultar_solicitudes_pendientes("LG2562")
    ]

    assert emisores == ["GM251189", "DP250157"]

    # Y se puede seguir encolando al final sin problemas.
    red.registrar_estudiante("NUEVO01", "Nuevo", "Sistemas")
    red.enviar_solicitud("NUEVO01", "LG2562")

    emisores = [
        s.emisor for s in red.consultar_solicitudes_pendientes("LG2562")
    ]

    assert emisores == ["GM251189", "DP250157", "NUEVO01"]

    print("PRUEBA 15: Extraer del medio conserva el orden FIFO")


def probar_orden_de_procesamiento_de_notificaciones():
    red = crear_red()

    # Tres solicitudes hacia Laura, en este orden.
    red.enviar_solicitud("GM251189", "LG2562")
    red.enviar_solicitud("A1251265", "LG2562")
    red.enviar_solicitud("DP250157", "LG2562")

    assert red.cantidad_notificaciones("LG2562") == 3

    # Se procesan de una en una: sale primero la mas antigua.
    primera = red.solicitudes.procesar_siguiente_notificacion("LG2562")

    assert "Joel" in primera.mensaje
    assert red.cantidad_notificaciones("LG2562") == 2

    # El resto sale en orden de llegada.
    restantes = red.procesar_notificaciones("LG2562")

    assert len(restantes) == 2
    assert "Ana" in restantes[0].mensaje
    assert "David" in restantes[1].mensaje
    assert restantes[0].id < restantes[1].id

    assert red.cantidad_notificaciones("LG2562") == 0

    print("PRUEBA 16: Notificaciones procesadas en orden FIFO")


def probar_notificaciones_cola_vacia():
    red = crear_red()

    assert red.cantidad_notificaciones("GM251189") == 0
    assert red.procesar_notificaciones("GM251189") == []
    assert red.solicitudes.procesar_siguiente_notificacion("GM251189") is None
    assert red.solicitudes.consultar_notificaciones("GM251189") == []

    # Estudiante que no existe: tampoco falla.
    assert red.procesar_notificaciones("NOEXISTE") == []

    # Despues de vaciarla, la cola sigue siendo utilizable.
    red.enviar_solicitud("A1251265", "GM251189")

    assert len(red.procesar_notificaciones("GM251189")) == 1
    assert red.procesar_notificaciones("GM251189") == []

    print("PRUEBA 17: Procesar notificaciones con cola vaci­a correcto")


def probar_notificaciones_independientes_por_estudiante():
    red = crear_red()

    red.enviar_solicitud("GM251189", "A1251265")
    red.enviar_solicitud("GM251189", "DP250157")

    assert red.cantidad_notificaciones("A1251265") == 1
    assert red.cantidad_notificaciones("DP250157") == 1
    assert red.cantidad_notificaciones("GM251189") == 0

    # Procesar las de Ana no afecta las de David.
    red.procesar_notificaciones("A1251265")

    assert red.cantidad_notificaciones("DP250157") == 1

    print("PRUEBA 18: Notificaciones independientes por estudiante")


# ----------------------------------------------------------------------
# Integracion con el grafo
# ----------------------------------------------------------------------
def probar_registro_crea_nodo_en_el_grafo():
    red = crear_red()

    for carnet in ["GM251189", "A1251265", "DP250157", "LG2562"]:
        assert carnet in red.grafo.adyasencia

    # Un registro rechazado (duplicado) no deja nada raro en el grafo.
    assert red.registrar_estudiante("GM251189", "Otro", "X") is False
    assert len(red.grafo.adyasencia) == 4

    print("PRUEBA 19: Registro crea el nodo en el grafo")


def probar_integracion_con_bfs():
    red = crear_red()

    # Joel - Ana, Ana - David, Ana - Laura (como el ejemplo del grafo).
    red.enviar_solicitud("GM251189", "A1251265")
    red.aceptar_solicitud("A1251265", "GM251189")

    red.enviar_solicitud("DP250157", "A1251265")
    red.aceptar_solicitud("A1251265", "DP250157")

    red.enviar_solicitud("LG2562", "A1251265")
    red.aceptar_solicitud("A1251265", "LG2562")

    distancias = red.grafo.distancias_bfs("GM251189")

    assert distancias == {
        "GM251189": 0,
        "A1251265": 1,
        "DP250157": 2,
        "LG2562": 2
    }

    amigos_ana = [e.carnet for e in red.obtener_amigos("A1251265")]

    assert sorted(amigos_ana) == ["DP250157", "GM251189", "LG2562"]

    print("PRUEBA 20: Amistades por solicitudes alimentan el BFS")


def probar_amistad_directa_bloquea_solicitud():
    red = crear_red()

    # registrar_amistad es la opcion directa del menu (sin solicitud).
    assert red.registrar_amistad("GM251189", "A1251265") is True

    assert (
        red.enviar_solicitud("GM251189", "A1251265")
        is Resultado.YA_SON_AMIGOS
    )
    assert (
        red.enviar_solicitud("A1251265", "GM251189")
        is Resultado.YA_SON_AMIGOS
    )
    assert red.consultar_solicitudes_pendientes("A1251265") == []

    print("PRUEBA 21: Amistad registrada directo bloquea nuevas solicitudes")


def probar_sugerencias_con_amistades_por_solicitudes():
    red = crear_red()

    # Joel - Ana, Ana - David, Ana - Laura (todas por solicitudes aceptadas).
    for otro in ["GM251189", "DP250157", "LG2562"]:
        assert red.enviar_solicitud(otro, "A1251265") is Resultado.OK
        assert red.aceptar_solicitud("A1251265", otro) is Resultado.OK

    # Un estudiante nuevo sin amigos no aparece en las sugerencias.
    red.registrar_estudiante("SOLO01", "Solo", "Sistemas")

    sugerencias = red.obtener_sugerencias("GM251189")

    assert [s["carnet"] for s in sugerencias] == ["DP250157", "LG2562"]
    assert all(s["grados_separacion"] == 2 for s in sugerencias)

    # Ana es amiga directa de todos: no tiene a quien sugerirle.
    assert red.obtener_sugerencias("A1251265") == []

    # Una solicitud rechazada no crea amistad ni cambia las sugerencias.
    red.enviar_solicitud("GM251189", "LG2562")
    red.rechazar_solicitud("LG2562", "GM251189")

    sugerencias = red.obtener_sugerencias("GM251189")

    assert [s["carnet"] for s in sugerencias] == ["DP250157", "LG2562"]

    # Un estudiante sin amigos no recibe sugerencias.
    assert red.obtener_sugerencias("SOLO01") == []

    print("PRUEBA 22: Sugerencias a partir de amistades por solicitudes")


def main():
    probar_cola_orden_fifo()
    probar_cola_vacia()
    probar_enviar_solicitud()
    probar_solicitud_a_uno_mismo()
    probar_solicitud_duplicada()
    probar_solicitud_inversa_pendiente()
    probar_solicitud_con_estudiante_inexistente()
    probar_solicitud_con_datos_vacios()
    probar_aceptar_solicitud()
    probar_rechazar_solicitud()
    probar_reenviar_despues_de_rechazo()
    probar_aceptar_o_rechazar_sin_solicitud()
    probar_solicitud_entre_amigos()
    probar_orden_fifo_solicitudes()
    probar_extraer_del_medio_conserva_orden()
    probar_orden_de_procesamiento_de_notificaciones()
    probar_notificaciones_cola_vacia()
    probar_notificaciones_independientes_por_estudiante()
    probar_registro_crea_nodo_en_el_grafo()
    probar_integracion_con_bfs()
    probar_amistad_directa_bloquea_solicitud()
    probar_sugerencias_con_amistades_por_solicitudes()

    print("\nTodas las pruebas finalizaron correctamente.")


if __name__ == "__main__":
    main()
