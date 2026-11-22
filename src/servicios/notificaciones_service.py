class NotificacionesService:
    def __init__(self, gestor_solicitudes):
        self.gestor = gestor_solicitudes

    def consultar_notificaciones(self, carnet):
        return self.gestor.consultar_notificaciones(carnet)

    def cantidad_notificaciones(self, carnet):
        return self.gestor.cantidad_notificaciones(carnet)

    def procesar_siguiente_notificacion(self, carnet):
        return self.gestor.procesar_siguiente_notificacion(carnet)

    def procesar_notificaciones(self, carnet):
        return self.gestor.procesar_notificaciones(carnet)
