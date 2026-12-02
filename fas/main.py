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


class ViajesAventuraApp:
    def __init__(self):
        self.usuario_repo = UsuarioRepository()
        self.destino_repo = DestinoRepository()
        self.paquete_repo = PaqueteRepository()
        self.reserva_repo = ReservaRepository()
        self.usuario_actual = None

    def seleccionar_destino_chile(self):
        codigos = ClimaChileService.obtener_codigos()
        print("\n--- DESTINOS DISPONIBLES EN CHILE ---")
        for codigo, lugar in codigos.items():
            print(f"  {codigo} -> {lugar}")

        while True:
            codigo = input("\nIngresa el código del destino (ej. SCQN, SCVM, SCTE): ").strip().upper()
            if codigo in codigos:
                info = ClimaChileService.obtener_clima(codigo)
                print(
                    f"✓ {info['ciudad_pais']} | Clima: {info['estado']} | "
                    f"Temp: {info['temperatura']} | Humedad: {info['humedad']}"
                )
                return info
            print("⚠ Código inválido. Revisa la lista e inténtalo de nuevo.")

    def registrar_usuario(self):
        print("\n--- REGISTRO DE USUARIO ---")
        rut = input("RUT: ").strip()
        nombre = input("Nombre completo: ").strip()
        correo = input("Correo: ").strip()
        telefono = input("Teléfono: ").strip()
        nombre_usuario = input("Nombre de usuario: ").strip()
        password = input("Contraseña: ").strip()
        rol = input("Rol (cliente / admin) [cliente]: ").strip().lower() or "cliente"

        nuevo_usuario = Usuario(
            rut=rut,
            nombre=nombre,
            correo=correo,
            telefono=telefono,
            id_usuario=None,
            nombre_usuario=nombre_usuario,
            password_hash="",
            rol=rol,
        )
        nuevo_usuario.set_password(password)
        self.usuario_repo.guardar(nuevo_usuario)

    def iniciar_sesion(self):
        print("\n--- INICIAR SESIÓN ---")
        nombre_usuario = input("Nombre de usuario: ").strip()
        password = input("Contraseña: ").strip()

        usuario = self.usuario_repo.obtener_por_nombre(nombre_usuario)
        if usuario and usuario.verificar_password(password):
            self.usuario_actual = usuario
            print(f"✓ Bienvenido/a, {usuario.get_nombre()} ({usuario.get_rol()}).")
        else:
            print("✕ Credenciales incorrectas.")

    def crear_destino(self):
        print("\n--- CREAR DESTINO ---")
        info_chile = self.seleccionar_destino_chile()
        nombre = input(f"Nombre del atractivo/destino [{info_chile['lugar']}]: ").strip() or info_chile["lugar"]
        ciudad_pais = info_chile["ciudad_pais"]
        precio_base = float(input("Precio base por persona: ").strip())
        cupos = int(input("Cupos disponibles: ").strip())

        destino = Destino(
            id_destino=None,
            nombre=nombre,
            ciudad_pais=ciudad_pais,
            precio_base=precio_base,
            cupos_disponibles=cupos,
        )
        self.destino_repo.guardar(destino)

    def listar_destinos_con_clima(self):
        print("\n--- DESTINOS REGISTRADOS ---")
        destinos = self.destino_repo.listar()
        if not destinos:
            print("No hay destinos registrados.")
            return

        codigos = ClimaChileService.obtener_codigos()
        for d in destinos:
            print(
                f"ID: {d['id_destino']} | {d['nombre']} ({d['ciudad_pais']}) | "
                f"Precio: ${d['precio_base']:,.0f} | Cupos: {d['cupos_disponibles']}"
            )

        consultar = input("\n¿Deseas consultar el clima de alguno de estos destinos? (s/n): ").strip().lower()
        if consultar == "s":
            for codigo, lugar in codigos.items():
                print(f"  {codigo} -> {lugar}")
            codigo = input("Código Boostr a consultar: ").strip().upper()
            clima = ClimaChileService.obtener_clima(codigo)
            if clima:
                print(
                    f"Clima en {clima['ciudad_pais']}: {clima['estado']} | "
                    f"Temp: {clima['temperatura']} | Humedad: {clima['humedad']}"
                )
            else:
                print("⚠ Código no encontrado.")

    def crear_paquete(self):
        print("\n--- CREAR PAQUETE TURÍSTICO ---")
        nombre = input("Nombre del paquete: ").strip()
        fecha_inicio = input("Fecha inicio (YYYY-MM-DD): ").strip()
        fecha_fin = input("Fecha fin (YYYY-MM-DD): ").strip()
        descuento = float(input("Descuento (%) [0]: ").strip() or "0")

        paquete = PaqueteTuristico(
            id_paquete=None,
            nombre=nombre,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            descuento=descuento,
        )

        destinos_bd = self.destino_repo.listar()
        if not destinos_bd:
            print("⚠ Primero debes registrar al menos un destino.")
            return

        print("\nDestinos disponibles:")
        for d in destinos_bd:
            print(
                f"  ID {d['id_destino']}: {d['nombre']} ({d['ciudad_pais']}) - "
                f"${d['precio_base']:,.0f} | Cupos: {d['cupos_disponibles']}"
            )

        ids_texto = input("Ingresa los IDs de destino separados por coma (ej. 1,2): ").strip()
        ids_seleccionados = [int(x.strip()) for x in ids_texto.split(",") if x.strip().isdigit()]

        for d in destinos_bd:
            if d["id_destino"] in ids_seleccionados:
                obj_destino = Destino(
                    id_destino=d["id_destino"],
                    nombre=d["nombre"],
                    ciudad_pais=d["ciudad_pais"],
                    precio_base=d["precio_base"],
                    cupos_disponibles=d["cupos_disponibles"],
                )
                paquete.agregar_destino(obj_destino)

        if not paquete.get_destinos():
            print("⚠ No se asoció ningún destino válido al paquete.")
            return

        print(f"Costo total estimado por persona: ${paquete.calcular_costo_total():,.0f}")
        self.paquete_repo.guardar(paquete)

    def listar_paquetes(self):
        print("\n--- PAQUETES TURÍSTICOS ---")
        paquetes = self.paquete_repo.listar()
        if not paquetes:
            print("No hay paquetes registrados.")
            return

        for p in paquetes:
            print(
                f"ID: {p['id_paquete']} | {p['nombre']} | "
                f"{p['fecha_inicio']} al {p['fecha_fin']} | "
                f"Desc: {p['descuento']}% | Destinos: {p['destinos_nombres'] or 'Sin destinos'}"
            )

    def crear_reserva(self):
        if not self.usuario_actual:
            print("⚠ Debes iniciar sesión antes de crear una reserva.")
            return

        paquetes_bd = self.paquete_repo.listar()
        if not paquetes_bd:
            print("⚠ No hay paquetes disponibles para reservar.")
            return

        print("\n--- CREAR RESERVA ---")
        for p in paquetes_bd:
            print(
                f"ID {p['id_paquete']}: {p['nombre']} ({p['fecha_inicio']} al {p['fecha_fin']}) | "
                f"Desc: {p['descuento']}% | Destinos: {p['destinos_nombres'] or 'N/A'}"
            )

        id_paquete = int(input("ID del paquete a reservar: ").strip())
        paquete_data = self.paquete_repo.obtener_por_id(id_paquete)
        if not paquete_data:
            print("⚠ Paquete no encontrado.")
            return

        cantidad = int(input("Cantidad de personas: ").strip())
        confirmar_ahora = input("¿Confirmar reserva y descontar cupos ahora? (s/n): ").strip().lower() == "s"

        paquete_obj = PaqueteTuristico(
            id_paquete=paquete_data["id_paquete"],
            nombre=paquete_data["nombre"],
            fecha_inicio=paquete_data["fecha_inicio"],
            fecha_fin=paquete_data["fecha_fin"],
            descuento=paquete_data["descuento"],
        )

        for d in self.paquete_repo.obtener_destinos_de_paquete(id_paquete):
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
            persona=self.usuario_actual,
            paquete=paquete_obj,
            fecha_reserva=datetime.now(),
            estado="PENDIENTE",
        )

        if confirmar_ahora:
            if not reserva.confirmar_reserva():
                print("✕ No hay cupos suficientes en los destinos del paquete.")
                return
        else:
            reserva.calcular_monto()

        self.reserva_repo.guardar(reserva)

    def listar_reservas(self):
        print("\n--- RESERVAS ---")
        if self.usuario_actual and self.usuario_actual.get_rol() != "admin":
            reservas = self.reserva_repo.listar_por_persona(self.usuario_actual.get_rut())
        else:
            reservas = self.reserva_repo.listar_todas()

        if not reservas:
            print("No hay reservas registradas.")
            return

        for r in reservas:
            print(
                f"ID: {r['id_reserva']} | Cliente: {r['nombre_persona']} ({r['rut_persona']}) | "
                f"Paquete: {r['nombre_paquete']} | Personas: {r['cantidad_personas']} | "
                f"Total: ${r['monto_total']:,.0f} | Estado: {r['estado']}"
            )

    def menu(self):
        while True:
            estado_sesion = (
                f"{self.usuario_actual.get_nombre_usuario()} [{self.usuario_actual.get_rol()}]"
                if self.usuario_actual
                else "Invitado (sin sesión)"
            )
            print("\n==========================================")
            print(f"   VIAJES AVENTURA | Sesión: {estado_sesion}")
            print("==========================================")
            print("1. Registrarse")
            print("2. Iniciar sesión")
            print("3. Crear destino (con clima Boostr)")
            print("4. Listar destinos y consultar clima")
            print("5. Crear paquete turístico")
            print("6. Listar paquetes turísticos")
            print("7. Crear reserva")
            print("8. Listar reservas")
            print("0. Salir")

            opcion = input("\nElige una opción: ").strip()
            try:
                if opcion == "1":
                    self.registrar_usuario()
                elif opcion == "2":
                    self.iniciar_sesion()
                elif opcion == "3":
                    self.crear_destino()
                elif opcion == "4":
                    self.listar_destinos_con_clima()
                elif opcion == "5":
                    self.crear_paquete()
                elif opcion == "6":
                    self.listar_paquetes()
                elif opcion == "7":
                    self.crear_reserva()
                elif opcion == "8":
                    self.listar_reservas()
                elif opcion == "0":
                    print("¡Hasta luego! Saliendo de Viajes Aventura.")
                    break
                else:
                    print("⚠ Opción no válida.")
            except ValueError as e:
                print(f"⚠ Entrada inválida: {e}")


if __name__ == "__main__":
    app = ViajesAventuraApp()
    app.menu()