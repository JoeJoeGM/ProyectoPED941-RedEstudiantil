from estructuras.tabla_hash import TablaHashEstudiantes
from estructuras.grafo import Grafo
from estructuras.servicios.motor_sugerencias import MotorSugerencias

def main():
    print("==================================================")
    print("********RED SOCIAL ESTUDIANTIL UDB****************")
    print("==================================================")
    
    tabla_estudiantes = TablaHashEstudiantes()
    grafo_amistad = Grafo()
    
    # Registrar perfiles (usar .registrar, no .insertar)
    tabla_estudiantes.registrar("GM251189", {"codigo": "GM251189", "nombre": "Joel Granados", "carrera": "Ingenieria", "materias": ["PED", "MDBA"]})
    tabla_estudiantes.registrar("A1251265", {"codigo": "A1251265", "nombre": "Ana Lopez", "carrera": "Ingenieria", "materias": ["PED"]})
    tabla_estudiantes.registrar("DP250157", {"codigo": "DP250157", "nombre": "David Perez", "carrera": "Ingenieria", "materias": ["PED", "POO"]})
    tabla_estudiantes.registrar("LG2562",   {"codigo": "LG2562", "nombre": "Laura Gomez", "carrera": "Ingenieria", "materias": ["MDBA"]})
    
    # Registrar amistades
    grafo_amistad.agregar_arista("GM251189", "A1251265")
    grafo_amistad.agregar_arista("A1251265", "DP250157")
    grafo_amistad.agregar_arista("A1251265", "LG2562")
    
    print("\n[ok] Estudiantes y red de amistad inicializados correctamente.")
    
    print("\n--- PERFILES REGISTRADOS EN LA TABLA HASH ---")
    for est in tabla_estudiantes.listar_todos():
        print(f"Carnet: {est['codigo']} | Nombre: {est['nombre']} | Carrera: {est['carrera']}")
        
    print("\n--- EJECUTANDO MOTOR DE SUGERENCIAS (BFS) ---")
    motor = MotorSugerencias(grafo_amistad, tabla_estudiantes.tabla)
    
    origen_id = "GM251189"
    # Usar obtenerCoicidencia (nombre real del método)
    sugerencias = motor.obtenerCoicidencia(origen_id)
    
    estudiante_actual = tabla_estudiantes.buscar(origen_id)
    print(f"Sugerencias generadas para: {estudiante_actual['nombre']} ({origen_id})")
    
    if sugerencias:
        for s in sugerencias:
            print(f" -> Sugerido: [{s['carnet']}] {s['nombre']} | Motivo: {s['motivo']}")
    else:
        print(" No hay sugerencias disponibles por el momento.")
        
    print("\n==================================================")
    print("Flujo principal ejecutado con éxito")
    print("==================================================")

if __name__ == "__main__":
    main()