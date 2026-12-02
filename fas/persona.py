class Persona:
    def __init__(self, rut, nombre, correo, telefono):
        self.__rut = rut
        self.__nombre = nombre
        self.__correo = correo
        self.__telefono = telefono
        self.__reservas = []

    def get_rut(self):
        return self.__rut

    def get_nombre(self):
        return self.__nombre

    def get_correo(self):
        return self.__correo

    def get_telefono(self):
        return self.__telefono

    def set_telefono(self, telefono):
        self.__telefono = telefono

    def agregar_reserva(self, reserva):
        if reserva not in self.__reservas:
            self.__reservas.append(reserva)

    def obtener_reservas(self):
        return list(self.__reservas)

    def mostrar_datos(self):
        return (
            f"RUT: {self.__rut} | Nombre: {self.__nombre} | "
            f"Correo: {self.__correo} | Teléfono: {self.__telefono}"
        )