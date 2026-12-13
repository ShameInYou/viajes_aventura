"""Vista de menú para usuarios con rol Cliente."""

from __future__ import annotations

from typing import Optional

import pymysql

from src.dao.paquete_dao import PaqueteTuristicoDAO
from src.dao.reserva_dao import ReservaDAO
from src.models.usuario import Usuario


class MenuCliente:
    """Interfaz de consola para clientes de Viajes Aventura.

    Permite explorar paquetes disponibles, efectuar reservas transaccionales
    y revisar el historial personal de reservas.
    """

    def __init__(
        self,
        usuario_cliente: Usuario,
        paquete_dao: Optional[PaqueteTuristicoDAO] = None,
        reserva_dao: Optional[ReservaDAO] = None,
    ) -> None:
        """Inicializa el menú de cliente con sus DAOs desacoplados."""
        self._usuario: Usuario = usuario_cliente
        self._paquete_dao: PaqueteTuristicoDAO = paquete_dao or PaqueteTuristicoDAO()
        self._reserva_dao: ReservaDAO = reserva_dao or ReservaDAO()

    def mostrar(self) -> None:
        """Despliega el menú principal de cliente en consola."""
        while True:
            print(f"\n=== BIENVENIDO, {self._usuario.nombre.upper()} ===")
            print("1. Ver paquetes turísticos disponibles")
            print("2. Reservar un paquete")
            print("3. Ver mi historial de reservas")
            print("0. Cerrar sesión")

            opcion = input("Selecciona una opción: ").strip()
            try:
                if opcion == "1":
                    self.ver_paquetes_disponibles()
                elif opcion == "2":
                    self.realizar_reserva()
                elif opcion == "3":
                    self.ver_historial_reservas()
                elif opcion == "0":
                    print("Sesión cerrada correctamente.")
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

    def ver_paquetes_disponibles(self) -> None:
        """Lista los paquetes vigentes con cupos disponibles."""
        paquetes = self._paquete_dao.listar_disponibles()
        if not paquetes:
            print("\nNo hay paquetes turísticos disponibles en este momento.")
            return

        print("\nID | Paquete | Fechas | Cupos | Precio por Persona")
        print("-" * 80)
        for p in paquetes:
            print(
                f"{p.id} | {p.nombre} | {p.fecha_inicio} a {p.fecha_fin} | "
                f"{p.cupos_disponibles} | ${p.costo_total:,.2f}"
            )
            if p.destinos:
                nombres = ", ".join(d.nombre for d in p.destinos)
                print(f"    Destinos incluidos: {nombres}")

    def realizar_reserva(self) -> None:
        """Ejecuta el flujo de reserva transaccional para el cliente autenticado."""
        if self._usuario.id is None:
            raise ValueError("El usuario autenticado no tiene un ID válido.")

        self.ver_paquetes_disponibles()
        print("\n--- Realizar Reserva ---")
        paquete_id_str = input("Ingresa el ID del paquete a reservar: ").strip()
        personas_str = input("Cantidad de personas: ").strip()

        if not paquete_id_str.isdigit() or int(paquete_id_str) <= 0:
            raise ValueError("El ID del paquete debe ser un entero positivo.")
        if not personas_str.isdigit() or int(personas_str) <= 0:
            raise ValueError("La cantidad de personas debe ser mayor que cero.")

        paquete_id = int(paquete_id_str)
        personas = int(personas_str)

        reserva = self._reserva_dao.crear_reserva_transaccional(
            usuario_id=self._usuario.id,
            paquete_id=paquete_id,
            cantidad_personas=personas,
        )
        print(
            f"\n[OK] Reserva #{reserva.id} CONFIRMADA | "
            f"Personas: {reserva.cantidad_personas} | "
            f"Monto total: ${reserva.monto_total:,.2f}"
        )

    def ver_historial_reservas(self) -> None:
        """Muestra las reservas previas del cliente autenticado."""
        if self._usuario.id is None:
            raise ValueError("El usuario autenticado no tiene un ID válido.")

        reservas = self._reserva_dao.listar_por_usuario(self._usuario.id)
        if not reservas:
            print("\nAún no tienes reservas registradas.")
            return

        print("\nID | Paquete ID | Personas | Monto Total | Estado | Fecha")
        print("-" * 75)
        for r in reservas:
            print(
                f"{r.id} | {r.paquete_id} | {r.cantidad_personas} | "
                f"${r.monto_total:,.2f} | {r.estado} | {r.fecha_reserva}"
            )
