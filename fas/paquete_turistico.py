class PaqueteTuristico:
    def __init__(self, id_paquete, nombre, fecha_inicio, fecha_fin, descuento=0.0):
        self.__id_paquete = id_paquete
        self.__nombre = nombre
        self.__fecha_inicio = fecha_inicio
        self.__fecha_fin = fecha_fin
        self.__descuento = descuento
        self.__destinos = []

    def get_id_paquete(self):
        return self.__id_paquete

    def get_nombre(self):
        return self.__nombre

    def get_fecha_inicio(self):
        return self.__fecha_inicio

    def get_fecha_fin(self):
        return self.__fecha_fin

    def get_descuento(self):
        return self.__descuento

    def get_destinos(self):
        return list(self.__destinos)

    def set_descuento(self, descuento):
        if descuento >= 0:
            self.__descuento = descuento

    def agregar_destino(self, destino):
        if destino not in self.__destinos:
            self.__destinos.append(destino)

    def calcular_costo_total(self):
        subtotal = sum(destino.get_precio_base() for destino in self.__destinos)
        total = subtotal - (subtotal * (self.__descuento / 100.0))
        return max(total, 0.0)

    def esta_disponible(self, cantidad):
        if cantidad <= 0 or not self.__destinos:
            return False
        return all(destino.tiene_cupos(cantidad) for destino in self.__destinos)

    def mostrar_datos(self):
        return (
            f"ID: {self.__id_paquete} | Paquete: {self.__nombre} | "
            f"Fechas: {self.__fecha_inicio} al {self.__fecha_fin} | "
            f"Descuento: {self.__descuento}% | Destinos: {len(self.__destinos)} | "
            f"Total: ${self.calcular_costo_total():,.0f}"
        )