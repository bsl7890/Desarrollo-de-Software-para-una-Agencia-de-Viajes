import pymysql

class Conexion:
    @staticmethod
    def conectar():
        try:
            return pymysql.connect(
                host="localhost",
                user="root",
                password="",  # Contraseña por defecto en XAMPP
                database="agencia_viaje_db",
                cursorclass=pymysql.cursors.DictCursor
            )
        except pymysql.MySQLError as e:
            print(f"Error de conexión a la base de datos MariaDB: {e}")
            return None