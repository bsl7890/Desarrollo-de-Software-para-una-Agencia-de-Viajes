import hashlib
import os
import uuid
from datetime import datetime

from clima_chile import ClimaChileService
from destino import Destino
from destino_repository import DestinoRepository
from paquete_destino import PaqueteDestino
from paquete_repository import PaqueteRepository
from paquete_turistico import PaqueteTuristico
from reserva import Reserva
from reserva_repository import ReservaRepository
from usuario import Usuario
from usuario_repository import UsuarioRepository


# ==========================================
# REPOSITORIOS Y SESIÓN ACTIVA
# ==========================================
usuario_repo = UsuarioRepository()
destino_repo = DestinoRepository()
paquete_repo = PaqueteRepository()
reserva_repo = ReservaRepository()

usuario_activo = None


# ==========================================
# FUNCIONES AUXILIARES Y VALIDACIONES
# ==========================================
def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


def pausar(mensaje="\nPresione Enter para continuar..."):
    input(mensaje)


def tiene_permiso(roles_permitidos):
    rol_actual = usuario_activo.get_rol().lower()
    if rol_actual in [r.lower() for r in roles_permitidos]:
        return True
    print("\n[!] ACCESO DENEGADO [!]")
    print(f"Su rol actual ({usuario_activo.get_rol()}) no tiene permisos para esta acción.")
    pausar()
    return False


def leer_texto(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto == "0" or texto.upper() == "CANCELAR":
            return None
        if texto:
            return texto
        print("⚠ Error: Este campo no puede estar vacío.")


def leer_nombre(mensaje="Nombre: "):
    while True:
        nombre = input(mensaje).strip()
        if nombre == "0" or nombre.upper() == "CANCELAR":
            return None
        if nombre and any(c.isalpha() for c in nombre):
            return nombre
        print("⚠ Error: El nombre debe contener caracteres válidos.")


def leer_correo():
    while True:
        correo = input("Correo electrónico: ").strip()
        if correo == "0" or correo.upper() == "CANCELAR":
            return None
        if "@" in correo and "." in correo and len(correo) > 5:
            return correo
        print("⚠ Error: Correo inválido (ej: correo@ejemplo.cl).")


def leer_telefono():
    while True:
        telefono = input("Teléfono (ej: +56912345678): ").strip()
        if telefono == "0" or telefono.upper() == "CANCELAR":
            return None
        digitos = "".join(c for c in telefono if c.isdigit())
        if telefono and all(c.isdigit() or c in "+- ()" for c in telefono) and 8 <= len(digitos) <= 12:
            return telefono
        print("⚠ Error: Teléfono inválido. Ingrese entre 8 y 12 dígitos.")


def leer_fecha(mensaje="Fecha (AAAA-MM-DD): "):
    while True:
        fecha_str = input(mensaje).strip()
        if fecha_str == "0" or fecha_str.upper() == "CANCELAR":
            return None
        try:
            datetime.strptime(fecha_str, "%Y-%m-%d")
            return fecha_str
        except ValueError:
            print("⚠ Error: Formato inválido. Use AAAA-MM-DD.")


def leer_precio(mensaje="Precio base (CLP): "):
    while True:
        entrada = input(mensaje).strip()
        if entrada == "0" or entrada.upper() == "CANCELAR":
            return None
        try:
            valor = float(entrada)
            if valor >= 0:
                return valor
            print("⚠ Error: El precio no puede ser negativo.")
        except ValueError:
            print("⚠ Error: Ingrese un número válido.")


def leer_entero_positivo(mensaje):
    while True:
        entrada = input(mensaje).strip()
        if entrada == "0" or entrada.upper() == "CANCELAR":
            return None
        try:
            numero = int(entrada)
            if numero > 0:
                return numero
            print("⚠ Error: Debe ser un número mayor a 0.")
        except ValueError:
            print("⚠ Error: Ingrese un número entero válido.")


def leer_descuento():
    while True:
        entrada = input("Descuento (%) [0-100]: ").strip()
        if entrada == "0":
            return 0.0
        if entrada.upper() == "CANCELAR":
            return None
        try:
            desc = float(entrada)
            if 0.0 <= desc <= 100.0:
                return desc
            print("⚠ Error: El descuento debe estar entre 0 y 100.")
        except ValueError:
            print("⚠ Error: Ingrese un porcentaje válido.")


def validar_rut_chileno(rut):
    rut_limpio = rut.replace(".", "").strip().upper()
    if "-" not in rut_limpio:
        return False
    partes = rut_limpio.split("-")
    if len(partes) != 2:
        return False
    cuerpo, dv = partes[0], partes[1]
    if not cuerpo.isdigit() or not (7 <= len(cuerpo) <= 8):
        return False
    if len(dv) != 1 or not (dv.isdigit() or dv == "K"):
        return False

    suma = 0
    multiplicador = 2
    for digito in reversed(cuerpo):
        suma += int(digito) * multiplicador
        multiplicador += 1
        if multiplicador > 7:
            multiplicador = 2
    resto = suma % 11
    resultado = 11 - resto
    dv_esperado = "0" if resultado == 11 else "K" if resultado == 10 else str(resultado)
    return dv == dv_esperado


def leer_rut():
    while True:
        rut = input("RUT (ej: 12345678-9) ['0' para cancelar]: ").strip().upper()
        if rut == "0" or rut == "CANCELAR":
            return None
        if validar_rut_chileno(rut):
            return rut
        print("⚠ Error: RUT inválido. Verifique formato y dígito verificador.")


def seleccionar_codigo_chile():
    codigos = ClimaChileService.obtener_codigos()
    lista_codigos = list(codigos.items())

    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|        SELECCIONE DESTINO DE CHILE (BOOSTR API)           |")
        print("|-----------------------------------------------------------|")
        for idx, (codigo, lugar) in enumerate(lista_codigos, 1):
            print(f" {idx:2d}. {lugar} ({codigo})")
        print("  0. Cancelar / Volver")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione el número del destino: ").strip())
            if opcion == 0:
                return None
            if 1 <= opcion <= len(lista_codigos):
                codigo_elegido, _ = lista_codigos[opcion - 1]
                info = ClimaChileService.obtener_clima(codigo_elegido)
                print(
                    f"\n✓ {info['ciudad_pais']} | Clima: {info['estado']} | "
                    f"Temp: {info['temperatura']} | Humedad: {info['humedad']}"
                )
                pausar()
                return info
            print("⚠ Opción fuera de rango.")
            pausar()
        except ValueError:
            print("⚠ Ingrese un número válido.")
            pausar()


def mostrar_lista_destinos():
    destinos = destino_repo.listar()
    if not destinos:
        print("⚠ No hay destinos registrados.")
        return []
    for d in destinos:
        print(
            f"  ID: {d['id_destino']} | {d['nombre']} ({d['ciudad_pais']}) | "
            f"Precio: ${d['precio_base']:,.0f} | Cupos: {d['cupos_disponibles']}"
        )
    return destinos


def mostrar_lista_paquetes():
    paquetes = paquete_repo.listar()
    if not paquetes:
        print("⚠ No hay paquetes registrados.")
        return []
    for p in paquetes:
        print(
            f"  ID: {p['id_paquete']} | {p['nombre']} | "
            f"{p['fecha_inicio']} al {p['fecha_fin']} | "
            f"Desc: {p['descuento']}% | Destinos: {p['destinos_nombres'] or 'Sin destinos'}"
        )
    return paquetes


# ==========================================
# AUTENTICACIÓN Y SESIÓN
# ==========================================
def iniciar_sesion():
    global usuario_activo
    print("\n--- INICIAR SESIÓN ---")
    nombre_usuario = leer_texto("Nombre de usuario ['0' cancelar]: ")
    if not nombre_usuario:
        return False

    password = leer_texto("Contraseña ['0' cancelar]: ")
    if not password:
        return False

    usr = usuario_repo.obtener_por_nombre(nombre_usuario)
    if usr and usr.verificar_password(password):
        usuario_activo = usr
        print(f"✓ Bienvenido/a, {usr.get_nombre()} ({usr.get_rol()}).")
        return True

    print("✕ Credenciales incorrectas.")
    return False


def registrar_cuenta():
    global usuario_activo
    print("\n--- REGISTRAR NUEVA CUENTA ---")

    rut = leer_rut()
    if not rut:
        return False

    nombre = leer_nombre("Nombre completo ['0' cancelar]: ")
    if not nombre:
        return False

    correo = leer_correo()
    if not correo:
        return False

    telefono = leer_telefono()
    if not telefono:
        return False

    while True:
        nombre_usuario = leer_texto("Nombre de usuario ['0' cancelar]: ")
        if not nombre_usuario:
            return False
        if usuario_repo.obtener_por_nombre(nombre_usuario):
            print("⚠ Ese nombre de usuario ya existe. Intente con otro.")
        else:
            break

    password = leer_texto("Contraseña ['0' cancelar]: ")
    if not password:
        return False

    rol = input("Rol (cliente / admin) [cliente]: ").strip().lower() or "cliente"
    if rol not in ["cliente", "admin"]:
        rol = "cliente"

    password_hash = Usuario.encriptar_password(password)
    id_usuario = f"USR-{str(uuid.uuid4())[:6]}"
    nuevo_usr = Usuario(
        rut=rut,
        nombre=nombre,
        correo=correo,
        telefono=telefono,
        id_usuario=id_usuario,
        nombre_usuario=nombre_usuario,
        password_hash=password_hash,
        rol=rol,
    )

    if usuario_repo.guardar(nuevo_usr):
        usuario_activo = nuevo_usr
        print(f"✓ Cuenta creada e inicio de sesión automático como '{nombre_usuario}'.")
        return True

    print("✕ No se pudo registrar el usuario.")
    return False


# ==========================================
# FLUJO COMPARTIDO DE RESERVA
# ==========================================
def flujo_crear_reserva():
    print("\n--- RESERVAR PAQUETE TURÍSTICO ---")
    paquetes_bd = mostrar_lista_paquetes()
    if not paquetes_bd:
        pausar()
        return

    id_paq = leer_entero_positivo("\nID del paquete que deseas reservar ['0' cancelar]: ")
    if not id_paq:
        return

    paq_data = next((p for p in paquetes_bd if p["id_paquete"] == id_paq), None)
    if not paq_data:
        print("⚠ Paquete no encontrado.")
        pausar()
        return

    cantidad = leer_entero_positivo("Cantidad de personas: ")
    if not cantidad:
        return

    confirmar = input("¿Confirmar reserva y descontar cupos ahora? (s/n): ").strip().lower() == "s"

    paquete_obj = PaqueteTuristico(
        id_paquete=paq_data["id_paquete"],
        nombre=paq_data["nombre"],
        fecha_inicio=paq_data["fecha_inicio"],
        fecha_fin=paq_data["fecha_fin"],
        descuento=paq_data["descuento"],
    )

    nombres_destinos = [
        nombre.strip()
        for nombre in (paq_data.get("destinos_nombres") or "").split(",")
        if nombre.strip()
    ]
    for d in destino_repo.listar():
        if d["nombre"] in nombres_destinos:
            paquete_obj.agregar_destino(
                Destino(
                    id_destino=d["id_destino"],
                    nombre=d["nombre"],
                    ciudad_pais=d["ciudad_pais"],
                    precio_base=d["precio_base"],
                    cupos_disponibles=d["cupos_disponibles"],
                )
            )

    reserva = Reserva(
        id_reserva=None,
        cantidad_personas=cantidad,
        persona=usuario_activo,
        paquete=paquete_obj,
        fecha_reserva=datetime.now(),
        estado="PENDIENTE",
    )

    if confirmar:
        if not reserva.confirmar_reserva():
            print("✕ No hay cupos suficientes en los destinos del paquete.")
            pausar()
            return
        for destino_actualizado in paquete_obj.get_destinos():
            destino_repo.actualizar(destino_actualizado)
    else:
        reserva.calcular_monto()

    reserva_repo.guardar(reserva)
    pausar()

def flujo_listar_reservas():
    print("\n--- RESERVAS ---")
    if usuario_activo.get_rol().lower() == "admin":
        reservas = reserva_repo.listar_todas()
    else:
        reservas = reserva_repo.listar_por_persona(usuario_activo.get_rut())

    if not reservas:
        print("⚠ No hay reservas registradas.")
    for r in reservas:
        print(
            f"  ID: {r['id_reserva']} | Cliente: {r['nombre_persona']} ({r['rut_persona']}) | "
            f"Paquete: {r['nombre_paquete']} | Personas: {r['cantidad_personas']} | "
            f"Total: ${r['monto_total']:,.0f} | Estado: {r['estado']}"
        )
    pausar()


# ==========================================
# SUBMENÚS DE ADMINISTRACIÓN
# ==========================================
def menu_destinos():
    if not tiene_permiso(["admin"]):
        return

    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|              MENÚ GESTIÓN DE DESTINOS (ADMIN)           |")
        print("|-----------------------------------------------------------|")
        print("| 1. Crear Destino (seleccionando ciudad de Chile)        |")
        print("| 2. Listar Destinos                                      |")
        print("| 3. Actualizar Destino                                   |")
        print("| 4. Eliminar Destino                                     |")
        print("| 5. Volver al Menú Principal                             |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            info_chile = seleccionar_codigo_chile()
            if not info_chile:
                continue

            limpiar_pantalla()
            print("--- NUEVO DESTINO ---")
            nombre = input(f"Nombre del destino [{info_chile['lugar']}]: ").strip() or info_chile["lugar"]
            precio_base = leer_precio("Precio base por persona (CLP): ")
            if precio_base is None:
                continue

            cupos = leer_entero_positivo("Cupos disponibles: ")
            if cupos is None:
                continue

            nuevo_destino = Destino(
                id_destino=None,
                nombre=nombre,
                ciudad_pais=info_chile["ciudad_pais"],
                precio_base=precio_base,
                cupos_disponibles=cupos,
            )
            destino_repo.guardar(nuevo_destino)
            pausar()

        elif opcion == 2:
            print("\n--- DESTINOS REGISTRADOS ---")
            mostrar_lista_destinos()
            pausar()

        elif opcion == 3:
            print("\n--- ACTUALIZAR DESTINO ---")
            if not mostrar_lista_destinos():
                pausar()
                continue

            id_dest = leer_entero_positivo("\nID del destino a actualizar ['0' cancelar]: ")
            if not id_dest:
                continue

            actual = destino_repo.obtener_por_id(id_dest)
            if not actual:
                print("⚠ Destino no encontrado.")
                pausar()
                continue

            nombre = leer_nombre("Nuevo nombre ['0' cancelar]: ")
            if not nombre:
                continue

            ciudad_pais = leer_texto("Ciudad y país ['0' cancelar]: ")
            if not ciudad_pais:
                continue

            precio_base = leer_precio("Nuevo precio base (CLP): ")
            if precio_base is None:
                continue

            cupos = leer_entero_positivo("Nuevos cupos disponibles: ")
            if cupos is None:
                continue

            dest_editado = Destino(
                id_destino=id_dest,
                nombre=nombre,
                ciudad_pais=ciudad_pais,
                precio_base=precio_base,
                cupos_disponibles=cupos,
            )
            destino_repo.actualizar(dest_editado)
            pausar()

        elif opcion == 4:
            print("\n--- ELIMINAR DESTINO ---")
            if not mostrar_lista_destinos():
                pausar()
                continue

            id_dest = leer_entero_positivo("\nID del destino a eliminar ['0' cancelar]: ")
            if not id_dest:
                continue
            destino_repo.eliminar(id_dest)
            pausar()

        elif opcion == 5:
            break


def menu_paquetes():
    if not tiene_permiso(["admin"]):
        return

    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|         MENÚ GESTIÓN DE PAQUETES (ADMIN)                |")
        print("|-----------------------------------------------------------|")
        print("| 1. Crear Paquete Turístico                               |")
        print("| 2. Listar Paquetes Turísticos                             |")
        print("| 3. Asociar Destino a Paquete Existente                  |")
        print("| 4. Eliminar Paquete Turístico                            |")
        print("| 5. Volver al Menú Principal                             |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            destinos_bd = destino_repo.listar()
            if not destinos_bd:
                print("\n⚠ Primero debes registrar al menos un destino.")
                pausar()
                continue

            print("\n--- CREAR PAQUETE TURÍSTICO ---")
            nombre = leer_texto("Nombre del paquete ['0' cancelar]: ")
            if not nombre:
                continue

            fecha_inicio = leer_fecha("Fecha de inicio (AAAA-MM-DD): ")
            if not fecha_inicio:
                continue

            fecha_fin = leer_fecha("Fecha de fin (AAAA-MM-DD): ")
            if not fecha_fin:
                continue

            descuento = leer_descuento()
            if descuento is None:
                continue

            paquete = PaqueteTuristico(
                id_paquete=None,
                nombre=nombre,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                descuento=descuento,
            )

            print("\nDestinos disponibles:")
            mostrar_lista_destinos()

            ids_texto = input("\nIDs de destino separados por coma (ej: 1,2): ").strip()
            ids_elegidos = [int(x.strip()) for x in ids_texto.split(",") if x.strip().isdigit()]

            for d in destinos_bd:
                if d["id_destino"] in ids_elegidos:
                    paquete.agregar_destino(
                        Destino(
                            id_destino=d["id_destino"],
                            nombre=d["nombre"],
                            ciudad_pais=d["ciudad_pais"],
                            precio_base=d["precio_base"],
                            cupos_disponibles=d["cupos_disponibles"],
                        )
                    )

            if not paquete.get_destinos():
                print("⚠ No se seleccionó ningún destino válido.")
                pausar()
                continue

            print(f"Total por persona (con {descuento}% desc.): ${paquete.calcular_costo_total():,.0f}")
            paquete_repo.guardar(paquete)
            pausar()

        elif opcion == 2:
            print("\n--- PAQUETES TURÍSTICOS ---")
            mostrar_lista_paquetes()
            pausar()

        elif opcion == 3:
            print("\n--- ASOCIAR DESTINO A PAQUETE ---")
            print("\n[Paquetes disponibles]")
            paquetes = mostrar_lista_paquetes()
            if not paquetes:
                pausar()
                continue

            print("\n[Destinos disponibles]")
            destinos = mostrar_lista_destinos()
            if not destinos:
                pausar()
                continue

            id_paq = leer_entero_positivo("\nID del paquete ['0' cancelar]: ")
            if not id_paq:
                continue
            id_dest = leer_entero_positivo("ID del destino ['0' cancelar]: ")
            if not id_dest:
                continue

            paquete_repo.asociar_destino(PaqueteDestino(id_paq, id_dest))
            pausar()

        elif opcion == 4:
            print("\n--- ELIMINAR PAQUETE TURÍSTICO ---")
            if not mostrar_lista_paquetes():
                pausar()
                continue

            id_paq = leer_entero_positivo("\nID del paquete a eliminar ['0' cancelar]: ")
            if not id_paq:
                continue
            paquete_repo.eliminar(id_paq)
            pausar()

        elif opcion == 5:
            break


def leer_estado_reserva():
    estados_validos = ["PENDIENTE", "CONFIRMADA", "CANCELADA"]
    while True:
        entrada = input("Nuevo estado (PENDIENTE / CONFIRMADA / CANCELADA) ['0' cancelar]: ").strip().upper()
        if entrada == "0" or entrada == "CANCELAR":
            return None
        if entrada in estados_validos:
            return entrada
        print("⚠ Error: Estado inválido. Solo se permite PENDIENTE, CONFIRMADA o CANCELADA.")


def menu_reservas_admin():
    if not tiene_permiso(["admin"]):
        return

    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|              MENÚ GESTIÓN DE RESERVAS (ADMIN)           |")
        print("|-----------------------------------------------------------|")
        print("| 1. Listar Todas las Reservas                            |")
        print("| 2. Cambiar Estado de Reserva                            |")
        print("| 3. Volver al Menú Principal                             |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            flujo_listar_reservas()
        elif opcion == 2:
            print("\n--- CAMBIAR ESTADO DE RESERVA ---")
            reservas = reserva_repo.listar_todas()
            if not reservas:
                print("⚠ No hay reservas registradas.")
                pausar()
                continue
            for r in reservas:
                print(
                    f"  ID: {r['id_reserva']} | Cliente: {r['nombre_persona']} | "
                    f"Paquete: {r['nombre_paquete']} | Estado: {r['estado']}"
                )

            id_res = leer_entero_positivo("\nID de la reserva ['0' cancelar]: ")
            if not id_res:
                continue

            nuevo_estado = leer_estado_reserva()
            if not nuevo_estado:
                continue

            reserva_repo.actualizar_estado(id_res, nuevo_estado)
            pausar()
        elif opcion == 3:
            break


def menu_clima():
    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|          CONSULTA DE CLIMA EN CHILE (BOOSTR)              |")
        print("|-----------------------------------------------------------|")
        print("| 1. Seleccionar ciudad de Chile y ver clima actual       |")
        print("| 2. Volver al Menú Principal                             |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            seleccionar_codigo_chile()
        elif opcion == 2:
            break


# ==========================================
# MENÚ PRINCIPAL POR ROL Y AUTENTICACIÓN
# ==========================================
def menu_principal_admin():
    global usuario_activo
    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print(f"  VIAJES AVENTURA [ADMIN] - {usuario_activo.get_nombre_usuario()}")
        print("|-----------------------------------------------------------|")
        print("| 1. Gestionar Destinos                                     |")
        print("| 2. Gestionar Paquetes Turísticos                          |")
        print("| 3. Gestionar Reservas                                     |")
        print("| 4. Consultar Clima por Ciudad de Chile                    |")
        print("| 5. Cerrar Sesión                                          |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            menu_destinos()
        elif opcion == 2:
            menu_paquetes()
        elif opcion == 3:
            menu_reservas_admin()
        elif opcion == 4:
            menu_clima()
        elif opcion == 5:
            usuario_activo = None
            print("\n✓ Sesión cerrada.")
            pausar()
            break


def menu_principal_cliente():
    global usuario_activo
    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print(f"  VIAJES AVENTURA [CLIENTE] - {usuario_activo.get_nombre_usuario()}")
        print("|-----------------------------------------------------------|")
        print("| 1. Ver Paquetes Turísticos Disponibles                    |")
        print("| 2. Reservar un Paquete                                    |")
        print("| 3. Ver Mis Reservas                                       |")
        print("| 4. Consultar Clima por Ciudad de Chile                    |")
        print("| 5. Cerrar Sesión                                          |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            print("\n--- PAQUETES TURÍSTICOS DISPONIBLES ---")
            mostrar_lista_paquetes()
            pausar()
        elif opcion == 2:
            flujo_crear_reserva()
        elif opcion == 3:
            flujo_listar_reservas()
        elif opcion == 4:
            menu_clima()
        elif opcion == 5:
            usuario_activo = None
            print("\n✓ Sesión cerrada.")
            pausar()
            break


def entrar_segun_rol():
    if usuario_activo.get_rol().lower() == "admin":
        menu_principal_admin()
    else:
        menu_principal_cliente()


def menu_autenticacion():
    while True:
        limpiar_pantalla()
        print("|-----------------------------------------------------------|")
        print("|         VIAJES AVENTURA - ACCESO AL SISTEMA               |")
        print("|-----------------------------------------------------------|")
        print("| 1. Iniciar Sesión                                         |")
        print("| 2. Registrar Nueva Cuenta                                 |")
        print("| 3. Salir                                                  |")
        print("|-----------------------------------------------------------|")

        try:
            opcion = int(input("Seleccione una opción: ").strip())
        except ValueError:
            continue

        if opcion == 1:
            if iniciar_sesion():
                pausar("\nPresione Enter para ingresar al sistema...")
                entrar_segun_rol()
            else:
                pausar("\nPresione Enter para volver a intentar...")
        elif opcion == 2:
            if registrar_cuenta():
                pausar("\nPresione Enter para ingresar al sistema...")
                entrar_segun_rol()
            else:
                pausar("\nPresione Enter para volver a intentar...")
        elif opcion == 3:
            print("\nSaliendo de Viajes Aventura...")
            break


if __name__ == "__main__":
    menu_autenticacion()