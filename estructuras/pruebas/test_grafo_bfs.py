from estructuras.grafo import Grafo
from estructuras.tabla_hash import TablaHashEstudiantes
from estructuras.servicios.motor_sugerencias import MotorSugerencias

def ejecutar_pruebas_integrante_3():
    print("EJECUTANDO MATRIZ DE PRUEBAS: GRAFO Y BFS")
    
    grafo = Grafo()
    tabla = TablaHashEstudiantes()
    
    #Se preparan los datos de pruebas
    tabla.registrar("GM251189", {"codigo": "GM251189", "nombre": "Joel Granados", "carrera": "Ingenieria", "materias": ["PED"]})
    tabla.registrar("A1251265", {"codigo": "A1251265", "nombre": "Ana Lopez", "carrera": "Ingenieria", "materias": ["PED"]})
    tabla.registrar("DP250157", {"codigo": "DP250157", "nombre": "David Perez", "carrera": "Ingenieria", "materias": ["PED"]})
    tabla.registrar("AISLADO01", {"codigo": "AISLADO01", "nombre": "Pedro Solo", "carrera": "Derecho", "materias": ["DER"]})

    # CP-08: Amistad válida
    res_cp8 = grafo.agregar_arista("GM251189", "A1251265")
    assert res_cp8 == True, "CP-08 Falló: No se pudo crear la amistad válida"
    print(" [ok] CP-08 Superado: Amistad válida creada correctamente.")

    # CP-09: Amistad duplicada (No se duplica)
    res_cp9 = grafo.agregar_arista("GM251189", "A1251265")
    assert res_cp9 == False, "CP-09 Falló: Permitió crear una amistad duplicada"
    print(" [ok] CP-09 Superado: Intento de amistad duplicada rechazado.")

    # Conectar el nivel 2 para probar BFS (Ana es amiga de David)
    grafo.agregar_arista("A1251265", "DP250157")

    # CP-10 y CP-12: Amigos de amigos y afinidad académica
    motor = MotorSugerencias(grafo, tabla.tabla)
    sugerencias = motor.obtenerCoicidencia("GM251189")
    
    encontro_david = any(s["carnet"] == "DP250157" for s in sugerencias)
    assert encontro_david == True, "CP-10/12 Falló: No sugirió al candidato correcto de nivel 2"
    print(" [ok] CP-10 y CP-12 Superados: BFS encontró al amigo de segundo nivel con afinidad académica.")

    # CP-11: Nodo aislado (Estudiante sin conexiones)
    sugerencias_aislado = motor.obtenerCoicidencia("AISLADO01")
    assert len(sugerencias_aislado) == 0, "CP-11 Falló: Un nodo aislado dio sugerencias inválidas"
    print(" [ok] CP-11 Superado: Nodo aislado retorna lista de sugerencias vacía.")

    print("\n¡Todas las pruebas de tu módulo (CP-08 al CP-12) pasaron exitosamente!")

if __name__ == "__main__":
    ejecutar_pruebas_integrante_3()