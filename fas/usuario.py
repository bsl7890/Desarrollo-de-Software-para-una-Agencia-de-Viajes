import bcrypt
from persona import Persona


class Usuario(Persona):
    def __init__(
        self,
        rut,
        nombre,
        correo,
        telefono,
        id_usuario,
        nombre_usuario,
        password_hash,
        rol
    ):
        super().__init__(rut, nombre, correo, telefono)
        self.__id_usuario = id_usuario
        self.__nombre_usuario = nombre_usuario
        self.__password_hash = password_hash
        self.__rol = rol

    def get_id_usuario(self):
        return self.__id_usuario

    def get_nombre_usuario(self):
        return self.__nombre_usuario

    def get_password_hash(self):
        return self.__password_hash

    def get_rol(self):
        return self.__rol

    def set_rol(self, nuevo_rol):
        self.__rol = nuevo_rol

    @staticmethod
    def encriptar_password(password_claro: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_claro.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    def verificar_password(self, password: str) -> bool:
        try:
            return bcrypt.checkpw(
                password.encode("utf-8"),
                self.__password_hash.encode("utf-8")
            )
        except Exception:
            return self.__password_hash == password

    def iniciar_sesion(self, password: str) -> bool:
        return self.verificar_password(password)

    def cerrar_sesion(self):
        print(f"Sesión cerrada para el usuario: {self.__nombre_usuario}")