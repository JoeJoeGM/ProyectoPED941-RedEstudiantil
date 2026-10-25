from src.estructuras.grafo import Grafo
from src.red_social import RedSocial


class MotorSugerencias:
    """Genera sugerencias de amistad usando las conexiones del grafo."""

    def __init__(self, grafo: Grafo, red_social: RedSocial):
        self.grafo = grafo
        self.red_social = red_social

    def obtener_sugerencias(self, carnet: str) -> list:
        """Sugiere estudiantes que no son amigos directos del estudiante."""
        carnet = carnet.strip()

        estudiante_origen = self.red_social.buscar_estudiante(carnet)

        if estudiante_origen is None:
            return []

        distancias = self.grafo.distancias_bfs(carnet)
        amigos_directos = self.grafo.obtener_vecinos(carnet)
        sugerencias = []

        for carnet_candidato, distancia in distancias.items():
            if carnet_candidato == carnet:
                continue

            if carnet_candidato in amigos_directos:
                continue

            estudiante = self.red_social.buscar_estudiante(carnet_candidato)

            if estudiante is None:
                continue

            sugerencias.append({
                "carnet": estudiante.carnet,
                "nombre": estudiante.nombre,
                "carrera": estudiante.carrera,
                "grados_separacion": distancia
            })

        sugerencias.sort(
            key=lambda estudiante: estudiante["grados_separacion"]
        )

        return sugerencias
