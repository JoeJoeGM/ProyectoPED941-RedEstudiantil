from estructuras.grafo import Grafo
class MotorSugerencias:
    #motor que se encarga de realizar las sugerencias de amistad utilizando el grafo con un recorrido BFS
    def __init__(self, grafo:Grafo, estudiantes:dict):
        self.grafo = grafo
        #diccionario  que almacena los objetos Estudiantes indexado por carnet
        self.estudiantes = estudiantes

    def coicidencia_materias(self, candidatos_materia:list, origen_materia:list)->bool:
        #Con esta funcion se revisa si dos estudiantes comparte al menos una materia 
        for materia in candidatos_materia:
            if materia in origen_materia:
                return True
        return False
    def obtenerCoicidencia(self, origen_id: str)->list:
    
        if origen_id not in self.estudiantes or origen_id not in self.grafo.adyasencia:
            return []
        self.estudiantes_origen = self.estudiantes[origen_id]
        visitados = {origen_id}

        cola = [(origen_id, 0)]
        sugerencias = []

        amigos_directos = self.grafo.obtener_vecinos(origen_id)

        while cola:
            actual_id, nivel = cola.pop(0)

            vecinos = self.grafo.obtener_vecinos(actual_id)

            for vecino_id in vecinos:
                if vecino_id not in visitados:
                    visitados.add(vecino_id)

                    if vecino_id != origen_id and vecino_id not in amigos_directos:
                        candidato = self.estudiantes.get(vecino_id)

                        if candidato:

                            misma_carrera = candidato.get("carrera") == self.estudiantes_origen.get("carrera")
                            materia_comun = self.coicidencia_materias(candidato.get("materias",[]), self.estudiantes_origen.get("materias",[]))

                            if misma_carrera or materia_comun:
                                motivos=[]
                                if misma_carrera:
                                    motivos.append("Misma carrera")
                                if materia_comun:
                                    motivos.append("Materias en comun")

                                sugerencias.append({
                                    "carnet":  vecino_id,
                                    "nombre": candidato.get("nombre"),
                                    "carrera": candidato.get("carrera"),
                                    "motivo": "-".join(motivos)
                                })
                    cola.append((vecino_id, nivel + 1))
        return sugerencias

if __name__ == "__main__":
    print("--- INICIANDO PRUEBAS DEL MOTOR DE SUGERENCIAS (BFS) ---")
    
    # 1. Simular la tabla hash de estudiantes (HashMap)
    base_estudiantes = {
        "GM251189": {"codigo": "GM251189", "nombre": "Joel Granados", "carrera": "Ingenieria", "materias": ["PED", "MDBA"]},
        "A1251265": {"codigo": "A1251265", "nombre": "Ana Lopez", "carrera": "Ingenieria", "materias": ["PED"]},
        "DP250157": {"codigo": "DP250157", "nombre": "David Perez", "carrera": "Ingenieria", "materias": ["PED", "POO"]},
        "LG2562":   {"codigo": "LG2562", "nombre": "Laura Gomez", "carrera": "Ingenieria", "materias": ["MDBA"]},
        "MT2520":   {"codigo": "MT2520", "nombre": "Miguel Torres", "carrera": "Licenciatura", "materias": ["FISICA"]} # No cumple afinidad ni nivel esperado si está aislado
    }

    # 2. Configurar el Grafo de Amistades
    grafo = Grafo()
    grafo.agregar_arista("GM251189", "A1251265")  # Joel es amigo de Ana (Nivel 1)
    grafo.agregar_arista("A1251265", "DP250157")  # Ana es amiga de David (Nivel 2 para Joel)
    grafo.agregar_arista("A1251265", "LG2562")    # Ana es amiga de Laura (Nivel 2 para Joel)

    # 3. Inicializar el motor de sugerencias
    motor = MotorSugerencias(grafo, base_estudiantes)

    # 4. Obtener y mostrar sugerencias para Joel
    sugerencias = motor.obtenerCoicidencia("GM251189")
    print(f"Sugerencias para Joel Granados (GM251189):")
    for s in sugerencias:
        print(f"  - {s['nombre']} ({s['carnet']}) | Carrera: {s['carrera']} | Motivo: {s['motivo']}")
        


        
