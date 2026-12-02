class PaqueteDestino:
    def __init__(self, id_paquete, id_destino):
        self.__id_paquete = id_paquete
        self.__id_destino = id_destino

    def get_id_paquete(self):
        return self.__id_paquete

    def get_id_destino(self):
        return self.__id_destino

    def set_id_paquete(self, id_paquete):
        self.__id_paquete = id_paquete

    def set_id_destino(self, id_destino):
        self.__id_destino = id_destino

    def mostrar_datos(self):
        return f"Paquete ID: {self.__id_paquete} | Destino ID: {self.__id_destino}"