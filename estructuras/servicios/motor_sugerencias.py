from estructuras.grafo import Grafo
class MotorSugerencias:
    #motor que se encarga de realizar las sugerencias de amistad utilizando el grafo con un recorrido BFS
    def __init__(self, grafo:Grafo, estudiantes:dict):
        self.grafo = grafo
        #diccionario  que almacena los objetos Estudiantes indexado por carnet
        self.estudiantes = estudiantes

    #Funcion para revisar si el estudiante candidato comparte al menos una masteria inscrita con el estudiante origen
    def coicidencia_materias(self, candidatos_materia:list, origen_materia:list)->bool:
        #Con esta funcion se revisa si dos estudiantes comparte al menos una materia 
        for materia in candidatos_materia:
            if materia in origen_materia:
                return True
        return False
    def obtenerCoicidencia(self, origen_id: str)->list:
        #Se ejecuta el algoritmo BFS desde un nodo de origen para descubrir amigos de amigos y filtrados por afinidad academica

        #Si el estudiante no existe en el grafo devuuel lista vacia
        if origen_id not in self.estudiantes or origen_id not in self.grafo.adyasencia:
            return []
        self.estudiantes_origen = self.estudiantes[origen_id] 
        visitados = {origen_id} #set  para registrar los nodos ya visitados

        cola = [(origen_id, 0)] #Cola FIFO para el recorrido BFS 
        sugerencias = [] #Lista en la cual se va almacenando las sugerencias

        amigos_directos = self.grafo.obtener_vecinos(origen_id) #Obtiene los amigos directos de nivel 1 para poder exluirlos de las sugerencias

        #Blucle principal mientras existan nodos pro procesar en la cola FIFO
        while cola:
            actual_id, nivel = cola.pop(0) #Se extrae en elemento frontal en la cola FIFO

            vecinos = self.grafo.obtener_vecinos(actual_id) #Se obtiene los vecinos directos del nodo actual  desde la lista de adyasencia

            for vecino_id in vecinos:
                if vecino_id not in visitados: #Se procesa solo si el nodo no ha sido visitado previamente
                    visitados.add(vecino_id)

                    if vecino_id != origen_id and vecino_id not in amigos_directos: #Se descarta al origen y amigos directos
                        candidato = self.estudiantes.get(vecino_id)

                        if candidato:
                            #Se evaluan los filtros secundarios de afinidad academica
                            misma_carrera = candidato.get("carrera") == self.estudiantes_origen.get("carrera")
                            materia_comun = self.coicidencia_materias(candidato.get("materias",[]), self.estudiantes_origen.get("materias",[]))

                            if misma_carrera or materia_comun: #Si cumple con compartir carrera o misma materia se aprocesa como sugerencia
                                motivos=[]
                                if misma_carrera:
                                    motivos.append("Misma carrera")
                                if materia_comun:
                                    motivos.append("Materias en comun")
                                #Se agrega a la lista de sugerencias final
                                sugerencias.append({
                                    "carnet":  vecino_id,
                                    "nombre": candidato.get("nombre"),
                                    "carrera": candidato.get("carrera"),
                                    "motivo": "-".join(motivos)
                                })
                    cola.append((vecino_id, nivel + 1)) #Se encola al vecino incrementando el nivel para continuar explorando
        return sugerencias

if __name__ == "__main__":
    print("--- INICIANDO PRUEBAS DEL MOTOR DE SUGERENCIAS (BFS) ---")
    
    # Simular la tabla hash de estudiantes (HashMap)
    base_estudiantes = {
        "GM251189": {"codigo": "GM251189", "nombre": "Joel Granados", "carrera": "Ingenieria", "materias": ["PED", "MDBA"]},
        "A1251265": {"codigo": "A1251265", "nombre": "Ana Lopez", "carrera": "Ingenieria", "materias": ["PED"]},
        "DP250157": {"codigo": "DP250157", "nombre": "David Perez", "carrera": "Ingenieria", "materias": ["PED", "POO"]},
        "LG2562":   {"codigo": "LG2562", "nombre": "Laura Gomez", "carrera": "Ingenieria", "materias": ["MDBA"]},
        "MT2520":   {"codigo": "MT2520", "nombre": "Miguel Torres", "carrera": "Licenciatura", "materias": ["FISICA"]} # No cumple afinidad ni nivel esperado si está aislado
    }

    # Configurar el Grafo de Amistades
    grafo = Grafo()
    grafo.agregar_arista("GM251189", "A1251265")  # Joel es amigo de Ana (Nivel 1)
    grafo.agregar_arista("A1251265", "DP250157")  # Ana es amiga de David (Nivel 2 para Joel)
    grafo.agregar_arista("A1251265", "LG2562")    # Ana es amiga de Laura (Nivel 2 para Joel)

    # Inicializar el motor de sugerencias
    motor = MotorSugerencias(grafo, base_estudiantes)

    # Obtener y mostrar sugerencias para Joel
    sugerencias = motor.obtenerCoicidencia("GM251189")
    print(f"Sugerencias para Joel Granados (GM251189):")
    for s in sugerencias:
        print(f"  - {s['nombre']} ({s['carnet']}) | Carrera: {s['carrera']} | Motivo: {s['motivo']}")
        


        
