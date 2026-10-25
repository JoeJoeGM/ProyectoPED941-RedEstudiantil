class Grafo:
    def __init__(self):
        self.adyasencia ={} #Se inicializa una lista de adyasencia, con clave estudiantes_id y los valores son los carnet de sus amigos directos

    def agregar_nodo(self, estudiante_id: str) -> None:
        #se registra un nuevo estudiante en la lista de adyasencia evitando duplicados
        if estudiante_id not in self.adyasencia:
            self.adyasencia[estudiante_id] = []

    def agregar_arista(self, id1:str, id2:str)->bool:
        #Se crea un relacion de amistad de forma bidireccional entre dos estudiantes sin que esto se encuentre duplicados
        if id1 == id2:
            return False #si es el mismo estudiante retorna False, el estudiante no puede ser amigo de si mismo
        #nos aseguramos que ambo nodos si existan en el grafo garantizando que ambos Ids tengan lista de adyasencia
        self.agregar_nodo(id1)
        self.agregar_nodo(id2)

        #evitamos relaciones duplicadas
        if id2 in self.adyasencia[id1]:
            return False

        #se agregan a ambas lista de adyansencias la amistad bidireccional entre id1 y id2 

        self.adyasencia[id1].append(id2)
        self.adyasencia[id2].append(id1)
        return True

    #Se retorna la lista de los carnets de amigos directos de un estudiante, si el estudiante no existe devuelve una lista vacia

    def obtener_vecinos(self, estudiantes_id:str)->list:
        return self.adyasencia.get(estudiantes_id, [])
    #se verifica di dos estudiantes son amigos directos    
    def amigos(self,id1:str,id2:str)->bool:
        return id2 in self.adyasencia.get(id1,[])
    #
    def distancias_bfs(self, origen_id:str)->dict:

        if origen_id not in self.adyasencia: #Se valida que el nodo existe
            return{}

        visitados = {origen_id} #Son los conjuntos de nodos que ya sido visitados para evitar ciclos y reprocesamiento
        cola = [(origen_id, 0)] #Cola FIFO, el nivel 0 es el mismo origen
        distancias ={}


        while cola: #Mientras existan nodos por explorar se recorre nivel por nivel 
            id_actual, nivel = cola.pop(0) #Desencola el primer elemento garantizando el orden
            distancias[id_actual]=nivel #Se registra la distancia minima encontrada, de esta forma se garantiza el camino mas corto

            for vecino_id in self.obtener_vecinos(id_actual):
                if vecino_id not in visitados: #Solo se encola los no visitados 
                    visitados.add(vecino_id)
                    cola.append((vecino_id, nivel +1)) #se agrega a la cola con distancia mas 1

        return distancias


#pruebas

if __name__ == "__main__":
    grafo = Grafo()

    # 1. Prueba de Agregar Amistad (CP-08)
    res1 = grafo.agregar_arista("GM251189", "A1251265")  # Joel <-> Ana
    res2 = grafo.agregar_arista("A1251265", "DP250157")  # Ana <-> David
    res3 = grafo.agregar_arista("A1251265", "LG2562")    # Ana <-> Laura
    print(f"Amistades creadas con éxito: {res1 and res2 and res3}")

    # 2. Prueba de Evitar Amistad Duplicada (CP-09)
    res_duplicado = grafo.agregar_arista("GM251189", "A1251265")
    print(f"Intento de duplicar amistad rechazado correctamente: {not res_duplicado}")

    # 3. Consulta de Vecinos Directos
    vecinos_joel = grafo.obtener_vecinos("GM251189")
    print(f"Amigos directos de Joel (GM251189): {vecinos_joel}")

    # 4. Verificación de BFS y niveles
    distancias = grafo.distancias_bfs("GM251189")
    print(f"Distancias BFS desde Joel: {distancias}")
    # Salida esperada: {'GM251189': 0, 'A1251265': 1, 'DP250157': 2, 'LG2562': 2}