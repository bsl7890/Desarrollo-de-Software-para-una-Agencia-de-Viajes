from conexion import Conexion


class PaqueteRepository:
    def guardar(self, paquete):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                sql_paquete = """
                INSERT INTO paquetes_turisticos (nombre, fecha_inicio, fecha_fin, descuento)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql_paquete, (
                    paquete.get_nombre(),
                    paquete.get_fecha_inicio(),
                    paquete.get_fecha_fin(),
                    paquete.get_descuento()
                ))
                id_generado = cursor.lastrowid

                sql_asociacion = """
                INSERT IGNORE INTO paquete_destino (id_paquete, id_destino)
                VALUES (%s, %s)
                """
                for destino in paquete.get_destinos():
                    cursor.execute(sql_asociacion, (
                        id_generado,
                        destino.get_id_destino()
                    ))
            conexion.commit()
            print("✓ Paquete turístico registrado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al guardar paquete turístico: {e}")
            return False
        finally:
            conexion.close()

    def asociar_destino(self, paquete_destino):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                sql = """
                INSERT IGNORE INTO paquete_destino (id_paquete, id_destino)
                VALUES (%s, %s)
                """
                cursor.execute(sql, (
                    paquete_destino.get_id_paquete(),
                    paquete_destino.get_id_destino()
                ))
            conexion.commit()
            print("✓ Destino asociado al paquete con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al asociar destino al paquete: {e}")
            return False
        finally:
            conexion.close()

    def listar(self):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT p.*, GROUP_CONCAT(d.nombre SEPARATOR ', ') AS destinos_nombres
                FROM paquetes_turisticos p
                LEFT JOIN paquete_destino pd ON p.id_paquete = pd.id_paquete
                LEFT JOIN destinos d ON pd.id_destino = d.id_destino
                GROUP BY p.id_paquete
                """
                cursor.execute(sql)
                return cursor.fetchall()
        except Exception as e:
            print(f"✕ Error al listar paquetes turísticos: {e}")
            return []
        finally:
            conexion.close()

    def obtener_por_id(self, id_paquete):
        conexion = Conexion.conectar()
        if not conexion:
            return None

        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM paquetes_turisticos WHERE id_paquete = %s",
                    (id_paquete,)
                )
                return cursor.fetchone()
        except Exception as e:
            print(f"✕ Error al buscar paquete turístico: {e}")
            return None
        finally:
            conexion.close()

    def actualizar(self, paquete):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_paquete FROM paquetes_turisticos WHERE id_paquete = %s",
                    (paquete.get_id_paquete(),)
                )
                if not cursor.fetchone():
                    print(f"⚠ No existe ningún paquete con el ID: {paquete.get_id_paquete()}")
                    return False

                sql = """
                UPDATE paquetes_turisticos
                SET nombre = %s, fecha_inicio = %s, fecha_fin = %s, descuento = %s
                WHERE id_paquete = %s
                """
                cursor.execute(sql, (
                    paquete.get_nombre(),
                    paquete.get_fecha_inicio(),
                    paquete.get_fecha_fin(),
                    paquete.get_descuento(),
                    paquete.get_id_paquete()
                ))
            conexion.commit()
            print("✓ Paquete turístico actualizado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al actualizar paquete turístico: {e}")
            return False
        finally:
            conexion.close()

    def eliminar(self, id_paquete):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM paquetes_turisticos WHERE id_paquete = %s",
                    (id_paquete,)
                )
                if cursor.rowcount == 0:
                    print(f"⚠ No existe ningún paquete con el ID: {id_paquete}")
                    return False
            conexion.commit()
            print("✓ Paquete turístico eliminado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al eliminar paquete turístico: {e}")
            return False
        finally:
            conexion.close()