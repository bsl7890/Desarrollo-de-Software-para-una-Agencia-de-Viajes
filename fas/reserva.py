from datetime import datetime


class Reserva:
    def __init__(
        self,
        id_reserva,
        cantidad_personas,
        persona,
        paquete,
        fecha_reserva=None,
        monto_total=None,
        estado="PENDIENTE"
    ):
        self.__id_reserva = id_reserva
        self.__fecha_reserva = fecha_reserva if fecha_reserva is not None else datetime.now()
        self.__cantidad_personas = cantidad_personas
        self.__persona = persona
        self.__paquete = paquete
        self.__estado = estado
        self.__monto_total = monto_total if monto_total is not None else self.calcular_monto()

    def get_id_reserva(self):
        return self.__id_reserva

    def get_fecha_reserva(self):
        return self.__fecha_reserva

    def get_cantidad_personas(self):
        return self.__cantidad_personas

    def get_monto_total(self):
        return self.__monto_total

    def get_estado(self):
        return self.__estado

    def get_persona(self):
        return self.__persona

    def get_paquete(self):
        return self.__paquete

    def set_estado(self, nuevo_estado):
        self.__estado = nuevo_estado

    def calcular_monto(self):
        if not self.__paquete or self.__cantidad_personas <= 0:
            self.__monto_total = 0.0
            return self.__monto_total
        self.__monto_total = self.__paquete.calcular_costo_total() * self.__cantidad_personas
        return self.__monto_total

    def confirmar_reserva(self):
        if not self.__paquete or not self.__paquete.esta_disponible(self.__cantidad_personas):
            return False

        for destino in self.__paquete.get_destinos():
            restantes = destino.get_cupos_disponibles() - self.__cantidad_personas
            destino.set_cupos_disponibles(restantes)

        self.calcular_monto()
        self.__estado = "CONFIRMADA"
        if self.__persona and hasattr(self.__persona, "agregar_reserva"):
            self.__persona.agregar_reserva(self)
        return True

    def mostrar_datos(self):
        nombre_persona = self.__persona.get_nombre() if self.__persona else "Sin persona"
        nombre_paquete = self.__paquete.get_nombre() if self.__paquete else "Sin paquete"
        return (
            f"ID Reserva: {self.__id_reserva} | Fecha: {self.__fecha_reserva} | "
            f"Cliente: {nombre_persona} | Paquete: {nombre_paquete} | "
            f"Personas: {self.__cantidad_personas} | Total: ${self.__monto_total:,.0f} | "
            f"Estado: {self.__estado}"
        )