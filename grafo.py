from collections import deque


class Grafo:
    """Grafo de amistades entre estudiantes mediante listas de adyacencia."""

    def __init__(self):
        self.adyacencia = {}

    def agregar_nodo(self, estudiante_id: str) -> None:
        if estudiante_id not in self.adyacencia:
            self.adyacencia[estudiante_id] = []

    def agregar_arista(self, id1: str, id2: str) -> bool:
        if id1 == id2:
            return False

        self.agregar_nodo(id1)
        self.agregar_nodo(id2)

        if id2 in self.adyacencia[id1]:
            return False

        self.adyacencia[id1].append(id2)
        self.adyacencia[id2].append(id1)
        return True

    def obtener_vecinos(self, estudiante_id: str) -> list:
        """Amigos directos. Devuelve una copia: modificarla no altera el grafo."""
        return list(self.adyacencia.get(estudiante_id, []))

    def amigos(self, id1: str, id2: str) -> bool:
        return id2 in self.adyacencia.get(id1, [])

    def son_amigos(self, id1: str, id2: str) -> bool:
        """Alias de amigos(); es el nombre que usa el informe."""
        return self.amigos(id1, id2)

    def distancias_bfs(self, origen_id: str) -> dict:
        """Grados de separación desde origen_id hacia todo nodo alcanzable."""
        if origen_id not in self.adyacencia:
            return {}

        visitados = {origen_id}
        cola = deque([(origen_id, 0)])
        distancias = {}

        while cola:
            id_actual, nivel = cola.popleft()
            distancias[id_actual] = nivel

            for vecino_id in self.adyacencia[id_actual]:
                if vecino_id not in visitados:
                    visitados.add(vecino_id)
                    cola.append((vecino_id, nivel + 1))

        return distancias
