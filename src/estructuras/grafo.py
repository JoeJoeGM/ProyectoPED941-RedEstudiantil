class Grafo:
    """Grafo de amistades entre estudiantes mediante listas de adyacencia."""

    def __init__(self):
        self.adyasencia = {}

    def agregar_nodo(self, estudiante_id: str) -> None:
        if estudiante_id not in self.adyasencia:
            self.adyasencia[estudiante_id] = []

    def agregar_arista(self, id1: str, id2: str) -> bool:
        if id1 == id2:
            return False

        self.agregar_nodo(id1)
        self.agregar_nodo(id2)

        if id2 in self.adyasencia[id1]:
            return False

        self.adyasencia[id1].append(id2)
        self.adyasencia[id2].append(id1)
        return True

    def obtener_vecinos(self, estudiante_id: str) -> list:
        return self.adyasencia.get(estudiante_id, [])

    def amigos(self, id1: str, id2: str) -> bool:
        return id2 in self.adyasencia.get(id1, [])

    def distancias_bfs(self, origen_id: str) -> dict:
        if origen_id not in self.adyasencia:
            return {}

        visitados = {origen_id}
        cola = [(origen_id, 0)]
        distancias = {}

        while cola:
            id_actual, nivel = cola.pop(0)
            distancias[id_actual] = nivel

            for vecino_id in self.obtener_vecinos(id_actual):
                if vecino_id not in visitados:
                    visitados.add(vecino_id)
                    cola.append((vecino_id, nivel + 1))

        return distancias
