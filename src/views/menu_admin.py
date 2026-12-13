"""Vista de menú para usuarios con rol Administrador."""

from __future__ import annotations

from typing import List, Optional

import pymysql

from src.dao.destino_dao import DestinoDAO
from src.dao.paquete_dao import PaqueteTuristicoDAO
from src.dao.reserva_dao import ReservaDAO
from src.models.destino import Destino
from src.models.paquete_turistico import PaqueteTuristico
from src.models.usuario import Usuario
from src.security.validador import Validador


class MenuAdmin:
    """Interfaz de consola exclusiva para administradores de la agencia.

    Permite gestionar destinos, armar paquetes turísticos y consultar todas
    las reservas sin contener sentencias SQL directas.
    """

    def __init__(
        self,
        usuario_admin: Usuario,
        destino_dao: Optional[DestinoDAO] = None,
        paquete_dao: Optional[PaqueteTuristicoDAO] = None,
        reserva_dao: Optional[ReservaDAO] = None,
    ) -> None:
        """Inicializa el menú administrador verificando autorización de rol."""
        if not usuario_admin.es_admin():
            raise PermissionError(
                "Acceso denegado: se requiere rol ADMIN para acceder a este menú."
            )
        self._usuario: Usuario = usuario_admin
        self._destino_dao: DestinoDAO = destino_dao or DestinoDAO()
        self._paquete_dao: PaqueteTuristicoDAO = paquete_dao or PaqueteTuristicoDAO()
        self._reserva_dao: ReservaDAO = reserva_dao or ReservaDAO()

    def mostrar(self) -> None:
        """Despliega las opciones administrativas en consola."""
        while True:
            print(f"\n=== PANEL ADMINISTRADOR ({self._usuario.nombre}) ===")
            print("1. Gestionar destinos (Crear / Actualizar / Desactivar / Listar)")
            print("2. Crear paquete turístico")
            print("3. Listar paquetes disponibles")
            print("4. Ver todas las reservas")
            print("0. Cerrar sesión")

            opcion = input("Selecciona una opción: ").strip()
            try:
                if opcion == "1":
                    self.gestionar_destinos()
                elif opcion == "2":
                    self.crear_paquete()
                elif opcion == "3":
                    self.listar_paquetes()
                elif opcion == "4":
                    self.ver_todas_reservas()
                elif opcion == "0":
                    print("Sesión de administrador cerrada.")
                    break
                else:
                    print("Opción inválida. Intenta nuevamente.")
            except (ValueError, ConnectionError, RuntimeError, pymysql.MySQLError) as error:
                if isinstance(error, pymysql.MySQLError):
                    print(
                        "[ERROR DE BASE DE DATOS] No se pudo completar la operación en MySQL."
                    )
                else:
                    print(f"[ERROR] {error}")

    def gestionar_destinos(self) -> None:
        """Submenú CRUD lógico de destinos usando `DestinoDAO`."""
        while True:
            print("\n--- GESTIÓN DE DESTINOS ---")
            print("1. Listar destinos activos")
            print("2. Crear nuevo destino")
            print("3. Actualizar destino")
            print("4. Desactivar destino")
            print("0. Volver al panel principal")

            opcion = input("Selecciona una opción: ").strip()
            try:
                if opcion == "1":
                    self._listar_destinos()
                elif opcion == "2":
                    self._crear_destino()
                elif opcion == "3":
                    self._actualizar_destino()
                elif opcion == "4":
                    self._desactivar_destino()
                elif opcion == "0":
                    break
                else:
                    print("Opción inválida.")
            except (ValueError, ConnectionError, RuntimeError, pymysql.MySQLError) as error:
                if isinstance(error, pymysql.MySQLError):
                    print(
                        "[ERROR DE BASE DE DATOS] No se pudo completar la operación en MySQL."
                    )
                else:
                    print(f"[ERROR] {error}")

    def _listar_destinos(self) -> List[Destino]:
        """Lista los destinos activos en formato tabla."""
        destinos = self._destino_dao.listar_activos()
        if not destinos:
            print("\nNo hay destinos activos registrados.")
            return []

        print("\nID | Nombre | Ubicación | Costo Base")
        print("-" * 65)
        for d in destinos:
            print(f"{d.id} | {d.nombre} | {d.ubicacion} | ${d.costo_base:,.2f}")
        return destinos

    def _crear_destino(self) -> None:
        """Solicita datos y crea un nuevo destino turístico."""
        print("\n--- Nuevo Destino ---")
        nombre = input("Nombre: ").strip()
        descripcion = input("Descripción: ").strip()
        ubicacion = input("Ubicación: ").strip()
        costo_str = input("Costo base: ").strip()

        destino = Destino(
            nombre=nombre,
            descripcion=descripcion,
            ubicacion=ubicacion,
            costo_base=costo_str,
        )
        creado = self._destino_dao.crear(destino)
        print(f"[OK] Destino '{creado.nombre}' creado con ID {creado.id}.")

    def _actualizar_destino(self) -> None:
        """Actualiza los datos de un destino existente."""
        if not self._listar_destinos():
            return

        destino_id = self._leer_entero_positivo("ID del destino a actualizar: ")
        destino = self._destino_dao.buscar_por_id(destino_id)
        if destino is None or not destino.activo:
            print("No se encontró un destino activo con ese ID.")
            return

        print("Deja el campo vacío para mantener el valor actual.")
        nuevo_nombre = input(f"Nombre [{destino.nombre}]: ").strip()
        nueva_desc = input(f"Descripción [{destino.descripcion}]: ").strip()
        nueva_ubic = input(f"Ubicación [{destino.ubicacion}]: ").strip()
        nuevo_costo = input(f"Costo base [{destino.costo_base}]: ").strip()

        if nuevo_nombre:
            destino.nombre = nuevo_nombre
        if nueva_desc:
            destino.descripcion = nueva_desc
        if nueva_ubic:
            destino.ubicacion = nueva_ubic
        if nuevo_costo:
            destino.costo_base = Validador.validar_monto_positivo(
                nuevo_costo, "costo_base"
            )

        if self._destino_dao.actualizar(destino):
            print(f"[OK] Destino ID {destino.id} actualizado correctamente.")
        else:
            print("No se realizaron cambios en el destino.")

    def _desactivar_destino(self) -> None:
        """Realiza la eliminación lógica (activo = FALSE) de un destino."""
        if not self._listar_destinos():
            return

        destino_id = self._leer_entero_positivo("ID del destino a desactivar: ")
        if self._destino_dao.desactivar(destino_id):
            print(f"[OK] Destino ID {destino_id} desactivado correctamente.")
        else:
            print("No se pudo desactivar (el ID no existe o ya estaba inactivo).")

    def crear_paquete(self) -> None:
        """Flujo guiado para crear un `PaqueteTuristico` con sus destinos."""
        destinos_activos = self._listar_destinos()
        if not destinos_activos:
            print("Debes crear al menos un destino antes de armar un paquete.")
            return

        print("\n--- Nuevo Paquete Turístico ---")
        nombre = input("Nombre del paquete: ").strip()
        fecha_inicio = input("Fecha inicio (YYYY-MM-DD): ").strip()
        fecha_fin = input("Fecha fin (YYYY-MM-DD): ").strip()
        cupos = self._leer_entero_positivo("Cupos disponibles: ")
        margen = (
            input("Margen de agencia en porcentaje (0 a 999.99, ej. 15): ").strip()
            or "0"
        )

        ids_raw = input(
            "Ingresa los IDs de destinos separados por coma (ej. 1,2): "
        ).strip()
        ids_seleccionados: List[int] = []
        for parte in ids_raw.split(","):
            parte_limpia = parte.strip()
            if not parte_limpia.isdigit():
                raise ValueError(f"ID de destino inválido: '{parte_limpia}'.")
            ids_seleccionados.append(int(parte_limpia))

        mapa_destinos = {d.id: d for d in destinos_activos}
        destinos_elegidos: List[Destino] = []
        for d_id in dict.fromkeys(ids_seleccionados):
            if d_id not in mapa_destinos:
                raise ValueError(f"El destino con ID {d_id} no está activo o no existe.")
            destinos_elegidos.append(mapa_destinos[d_id])

        if not destinos_elegidos:
            raise ValueError("Debes seleccionar al menos un destino.")

        paquete = PaqueteTuristico(
            nombre=nombre,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            cupos_disponibles=cupos,
            margen_agencia=margen,
            destinos=destinos_elegidos,
        )
        paquete.calcular_costo()
        creado = self._paquete_dao.crear(paquete)
        print(
            f"[OK] Paquete '{creado.nombre}' creado (ID {creado.id}) | "
            f"Costo total: ${creado.costo_total:,.2f}"
        )

    def listar_paquetes(self) -> None:
        """Muestra los paquetes disponibles consultando `PaqueteTuristicoDAO`."""
        paquetes = self._paquete_dao.listar_disponibles()
        if not paquetes:
            print("\nNo hay paquetes disponibles registrados.")
            return

        print("\nID | Paquete | Fechas | Cupos | Costo Total")
        print("-" * 80)
        for p in paquetes:
            print(
                f"{p.id} | {p.nombre} | {p.fecha_inicio} a {p.fecha_fin} | "
                f"{p.cupos_disponibles} | ${p.costo_total:,.2f}"
            )

    def ver_todas_reservas(self) -> None:
        """Muestra el listado global de reservas mediante `ReservaDAO.listar_todas()`."""
        reservas = self._reserva_dao.listar_todas()
        if not reservas:
            print("\nNo existen reservas registradas en el sistema.")
            return

        print("\nID | Usuario ID | Paquete ID | Personas | Monto Total | Estado | Fecha")
        print("-" * 85)
        for r in reservas:
            print(
                f"{r.id} | {r.usuario_id} | {r.paquete_id} | {r.cantidad_personas} | "
                f"${r.monto_total:,.2f} | {r.estado} | {r.fecha_reserva}"
            )

    @staticmethod
    def _leer_entero_positivo(mensaje: str) -> int:
        """Solicita y valida un número entero mayor que cero."""
        valor = input(mensaje).strip()
        if not valor.isdigit() or int(valor) <= 0:
            raise ValueError("Debes ingresar un número entero mayor que cero.")
        return int(valor)
