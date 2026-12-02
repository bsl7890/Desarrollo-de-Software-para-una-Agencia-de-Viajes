from conexion import Conexion
from usuario import Usuario


class UsuarioRepository:
    def guardar(self, usuario):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                sql_persona = """
                INSERT INTO personas (rut, nombre, correo, telefono)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    nombre = VALUES(nombre),
                    correo = VALUES(correo),
                    telefono = VALUES(telefono)
                """
                cursor.execute(sql_persona, (
                    usuario.get_rut(),
                    usuario.get_nombre(),
                    usuario.get_correo(),
                    usuario.get_telefono()
                ))

                sql_usuario = """
                INSERT INTO usuarios (rut, nombre_usuario, password_hash, rol)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql_usuario, (
                    usuario.get_rut(),
                    usuario.get_nombre_usuario(),
                    usuario.get_password_hash(),
                    usuario.get_rol()
                ))
            conexion.commit()
            print("✓ Usuario registrado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al guardar usuario: {e}")
            return False
        finally:
            conexion.close()

    def obtener_por_nombre(self, nombre_usuario):
        conexion = Conexion.conectar()
        if not conexion:
            return None

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT u.id_usuario, u.nombre_usuario, u.password_hash, u.rol,
                       p.rut, p.nombre, p.correo, p.telefono
                FROM usuarios u
                INNER JOIN personas p ON u.rut = p.rut
                WHERE u.nombre_usuario = %s
                """
                cursor.execute(sql, (nombre_usuario,))
                fila = cursor.fetchone()
                if not fila:
                    return None

                return Usuario(
                    rut=fila["rut"],
                    nombre=fila["nombre"],
                    correo=fila["correo"],
                    telefono=fila["telefono"],
                    id_usuario=fila["id_usuario"],
                    nombre_usuario=fila["nombre_usuario"],
                    password_hash=fila["password_hash"],
                    rol=fila["rol"]
                )
        except Exception as e:
            print(f"✕ Error al buscar usuario: {e}")
            return None
        finally:
            conexion.close()

    def listar(self):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT u.id_usuario, u.nombre_usuario, u.password_hash, u.rol,
                       p.rut, p.nombre, p.correo, p.telefono
                FROM usuarios u
                INNER JOIN personas p ON u.rut = p.rut
                ORDER BY u.id_usuario ASC
                """
                cursor.execute(sql)
                filas = cursor.fetchall()

                usuarios = []
                for fila in filas:
                    usuarios.append(
                        Usuario(
                            rut=fila["rut"],
                            nombre=fila["nombre"],
                            correo=fila["correo"],
                            telefono=fila["telefono"],
                            id_usuario=fila["id_usuario"],
                            nombre_usuario=fila["nombre_usuario"],
                            password_hash=fila["password_hash"],
                            rol=fila["rol"]
                        )
                    )
                return usuarios
        except Exception as e:
            print(f"✕ Error al listar usuarios: {e}")
            return []
        finally:
            conexion.close()