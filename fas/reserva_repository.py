from conexion import Conexion


class ReservaRepository:
    def guardar(self, reserva):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                id_paquete = reserva.get_paquete().get_id_paquete()
                cantidad = reserva.get_cantidad_personas()
                rut_persona = reserva.get_persona().get_rut()

                if reserva.get_estado() == "CONFIRMADA":
                    sql_destinos = """
                    SELECT d.id_destino, d.cupos_disponibles
                    FROM destinos d
                    INNER JOIN paquete_destino pd ON d.id_destino = pd.id_destino
                    WHERE pd.id_paquete = %s
                    FOR UPDATE
                    """
                    cursor.execute(sql_destinos, (id_paquete,))
                    destinos = cursor.fetchall()

                    for dest in destinos:
                        if dest["cupos_disponibles"] < cantidad:
                            print(
                                f"⚠ Cupos insuficientes en el destino ID {dest['id_destino']}."
                            )
                            conexion.rollback()
                            return False

                    sql_descontar = """
                    UPDATE destinos d
                    INNER JOIN paquete_destino pd ON d.id_destino = pd.id_destino
                    SET d.cupos_disponibles = d.cupos_disponibles - %s
                    WHERE pd.id_paquete = %s
                    """
                    cursor.execute(sql_descontar, (cantidad, id_paquete))

                sql_insert = """
                INSERT INTO reservas (
                    fecha_reserva,
                    cantidad_personas,
                    monto_total,
                    estado,
                    rut_persona,
                    id_paquete
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql_insert, (
                    reserva.get_fecha_reserva(),
                    cantidad,
                    reserva.get_monto_total(),
                    reserva.get_estado(),
                    rut_persona,
                    id_paquete
                ))
            conexion.commit()
            print("✓ Reserva registrada con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al guardar reserva: {e}")
            return False
        finally:
            conexion.close()

    def listar_por_persona(self, rut_persona):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT r.*, p.nombre AS nombre_persona, pt.nombre AS nombre_paquete
                FROM reservas r
                INNER JOIN personas p ON r.rut_persona = p.rut
                INNER JOIN paquetes_turisticos pt ON r.id_paquete = pt.id_paquete
                WHERE r.rut_persona = %s
                ORDER BY r.fecha_reserva DESC
                """
                cursor.execute(sql, (rut_persona,))
                return cursor.fetchall()
        except Exception as e:
            print(f"✕ Error al listar reservas por persona: {e}")
            return []
        finally:
            conexion.close()

    def listar_por_usuario(self, id_usuario):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT r.*, p.nombre AS nombre_persona, pt.nombre AS nombre_paquete
                FROM reservas r
                INNER JOIN personas p ON r.rut_persona = p.rut
                INNER JOIN usuarios u ON p.rut = u.rut
                INNER JOIN paquetes_turisticos pt ON r.id_paquete = pt.id_paquete
                WHERE u.id_usuario = %s
                ORDER BY r.fecha_reserva DESC
                """
                cursor.execute(sql, (id_usuario,))
                return cursor.fetchall()
        except Exception as e:
            print(f"✕ Error al listar reservas por usuario: {e}")
            return []
        finally:
            conexion.close()

    def listar_todas(self):
        conexion = Conexion.conectar()
        if not conexion:
            return []

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT r.*, p.nombre AS nombre_persona, pt.nombre AS nombre_paquete
                FROM reservas r
                INNER JOIN personas p ON r.rut_persona = p.rut
                INNER JOIN paquetes_turisticos pt ON r.id_paquete = pt.id_paquete
                ORDER BY r.fecha_reserva DESC
                """
                cursor.execute(sql)
                return cursor.fetchall()
        except Exception as e:
            print(f"✕ Error al listar reservas: {e}")
            return []
        finally:
            conexion.close()

    def obtener_por_id(self, id_reserva):
        conexion = Conexion.conectar()
        if not conexion:
            return None

        try:
            with conexion.cursor() as cursor:
                sql = """
                SELECT r.*, p.nombre AS nombre_persona, pt.nombre AS nombre_paquete
                FROM reservas r
                INNER JOIN personas p ON r.rut_persona = p.rut
                INNER JOIN paquetes_turisticos pt ON r.id_paquete = pt.id_paquete
                WHERE r.id_reserva = %s
                """
                cursor.execute(sql, (id_reserva,))
                return cursor.fetchone()
        except Exception as e:
            print(f"✕ Error al buscar reserva: {e}")
            return None
        finally:
            conexion.close()

    def actualizar_estado(self, id_reserva, nuevo_estado):
        conexion = Conexion.conectar()
        if not conexion:
            return False

        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE reservas SET estado = %s WHERE id_reserva = %s",
                    (nuevo_estado, id_reserva)
                )
                if cursor.rowcount == 0:
                    print(f"⚠ No existe ninguna reserva con el ID: {id_reserva}")
                    return False
            conexion.commit()
            print("✓ Estado de reserva actualizado con éxito.")
            return True
        except Exception as e:
            conexion.rollback()
            print(f"✕ Error al actualizar estado de reserva: {e}")
            return False
        finally:
            conexion.close()