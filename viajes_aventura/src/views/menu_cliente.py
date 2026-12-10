"""Vista de menú para usuarios con rol Cliente."""

from __future__ import annotations

from typing import Optional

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
        """Despliega el menú principal de cliente en consola.

        # TODO: [Integrante 3 / Módulo UI] Conectar flujo completo de consulta,
        # reserva y visualización de historial con manejo amigable de errores.
        """
        while True:
            print(f"\n=== BIENVENIDO, {self._usuario.nombre.upper()} ===")
            print("1. Ver paquetes turísticos disponibles")
            print("2. Reservar un paquete")
            print("3. Ver mi historial de reservas")
            print("0. Cerrar sesión")

            opcion = input("Selecciona una opción: ").strip()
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

    def ver_paquetes_disponibles(self) -> None:
        """Lista los paquetes vigentes con cupos disponibles.

        # TODO: [Integrante 3 / Módulo UI] Invocar
        # `self._paquete_dao.listar_disponibles()` y mostrar detalles/precios.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuCliente.ver_paquetes_disponibles()."
        )

    def realizar_reserva(self) -> None:
        """Ejecuta el flujo de reserva transaccional para el cliente autenticado.

        # TODO: [Integrante 3 / Módulo UI] Solicitar ID de paquete y cantidad de
        # personas (entero > 0), luego invocar
        # `self._reserva_dao.crear_reserva_transaccional(self._usuario.id, paquete_id, personas)`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuCliente.realizar_reserva()."
        )

    def ver_historial_reservas(self) -> None:
        """Muestra las reservas previas del cliente autenticado.

        # TODO: [Integrante 3 / Módulo UI] Invocar
        # `self._reserva_dao.listar_por_usuario(self._usuario.id)` y renderizarlas.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuCliente.ver_historial_reservas()."
        )
