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
        