class TablaHashEstudiantes:
    #Tabla Hash para el almacenamiento y busqueda de perfiles de estudiantes utilizando carnet como clave
    def __init__(self):
        self.tabla = {}

    def registrar(self, carnet:str, estudiante_datos:dict)->bool:
        #se registra un estudiante en la tabla hash retornando false si el estudiante ya existe para evitar duplicados
        if carnet in self.tabla:
            return False #si el carnet ya esta registrado devuelve false
        self.tabla[carnet]=estudiante_datos
        return True

    def buscar(self, carnet:str)->dict:
        #Funcion para buscar y retornar los datos del estudiante por medio de su carnet, retorna None si no existe
        return self.tabla.get(carnet, None)

    def listar_todos(self)->list:
        #se retorna el listado completo de estudiantes
        return list(self.tabla.values())

    def existe(self,carnet:str)->bool:
        #Se verifica si el estudiante existe mediante su carnet
        return carnet in self.tabla


    #Pruebas

if __name__=="__main__":
    print("Pruebas de hash estudiantes")
    hash_estudiantes = TablaHashEstudiantes()


    res1 = hash_estudiantes.registrar("GM251189",{"codigo": "GM251189", "nombre": "Joel","carrera": "Ingenieria"})
    print(f"Registro exitoso del carnet: {res1}")

    print("Prueba listado de todos los estudiantes registrados")
    todos = hash_estudiantes.listar_todos()
    for est in todos:
        print(f"Carnet: {est['codigo']} | Nombre: {est['nombre']} | Carrera: {est['carrera']}")
    