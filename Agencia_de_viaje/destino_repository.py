from conexion import Conexion


class DestinoRepository:
    def guardar(self, destino):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                sql = """
                INSERT INTO destinos (nombre, ciudad_pais, precio_base, cupos_disponibles)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    destino.get_nombre(),
                    destino.get_ciudad_pais(),
                    destino.get_precio_base(),
                    destino.get_cupos_disponibles()
                ))
            conexion.commit()
            print("✓ Destino registrado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al guardar destino: {e}")
            return False
        finally:
            conexion.close()

    def listar(self):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT * FROM destinos")
                return cursor.fetchall()
        except Exception as e:
            print(f"✕ Error al listar destinos: {e}")
            return []
        finally:
            conexion.close()

    def obtener_por_id(self, id_destino):
        conexion = Conexion.conectar()
        if not conexion:
            return None

        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT * FROM destinos WHERE id_destino = %s", (id_destino,))
                return cursor.fetchone()
        except Exception as e:
            print(f"✕ Error al buscar destino: {e}")
            return None
        finally:
            conexion.close()

    def actualizar(self, destino):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_destino FROM destinos WHERE id_destino = %s",
                    (destino.get_id_destino(),)
                )
                if not cursor.fetchone():
                    print(f"⚠ No existe ningún destino con el ID: {destino.get_id_destino()}")
                    return False

                sql = """
                UPDATE destinos
                SET nombre = %s, ciudad_pais = %s, precio_base = %s, cupos_disponibles = %s
                WHERE id_destino = %s
                """
                cursor.execute(sql, (
                    destino.get_nombre(),
                    destino.get_ciudad_pais(),
                    destino.get_precio_base(),
                    destino.get_cupos_disponibles(),
                    destino.get_id_destino()
                ))
            conexion.commit()
            print("✓ Destino actualizado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al actualizar destino: {e}")
            return False
        finally:
            conexion.close()

    def eliminar(self, id_destino):
            conexion = Conexion.conectar()
            if not conexion:
                return False

            try:
                with conexion.cursor() as cursor:
                    cursor.execute("DELETE FROM destinos WHERE id_destino = %s", (id_destino,))
                    if cursor.rowcount == 0:
                        print(f"⚠ No existe ningún destino con el ID: {id_destino}")
                        return False

                    # Reordenar IDs correlativos desde 1 y ajustar AUTO_INCREMENT
                    cursor.execute("SET @contador := 0;")
                    cursor.execute(
                        "UPDATE destinos SET id_destino = (@contador := @contador + 1) ORDER BY id_destino;"
                    )
                    cursor.execute("ALTER TABLE destinos AUTO_INCREMENT = 1;")

                conexion.commit()
                print("✓ Destino eliminado con éxito.")
                return True
            except Exception as e:
                conexion.rollback()
                print(f"✕ Error al eliminar destino: {e}")
                return False
            finally:
                conexion.close()