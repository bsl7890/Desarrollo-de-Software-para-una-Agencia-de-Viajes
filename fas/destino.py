class Destino:
    def __init__(self, id_destino, nombre, ciudad_pais, precio_base, cupos_disponibles):
        self.__id_destino = id_destino
        self.__nombre = nombre
        self.__ciudad_pais = ciudad_pais
        self.__precio_base = precio_base
        self.__cupos_disponibles = cupos_disponibles

    def get_id_destino(self):
        return self.__id_destino

    def get_nombre(self):
        return self.__nombre

    def get_ciudad_pais(self):
        return self.__ciudad_pais

    def get_precio_base(self):
        return self.__precio_base

    def get_cupos_disponibles(self):
        return self.__cupos_disponibles

    def set_precio_base(self, nuevo_precio):
        if nuevo_precio >= 0:
            self.__precio_base = nuevo_precio

    def set_cupos_disponibles(self, nuevos_cupos):
        if nuevos_cupos >= 0:
            self.__cupos_disponibles = nuevos_cupos

    def tiene_cupos(self, cantidad):
        return cantidad > 0 and self.__cupos_disponibles >= cantidad

    def mostrar_datos(self):
        return (
            f"ID: {self.__id_destino} | Destino: {self.__nombre} | "
            f"Ubicación: {self.__ciudad_pais} | Precio Base: ${self.__precio_base:,.0f} | "
            f"Cupos: {self.__cupos_disponibles}"
        )