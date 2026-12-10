"""Vista de menú para usuarios con rol Administrador."""

from __future__ import annotations

from typing import Optional

from src.dao.destino_dao import DestinoDAO
from src.dao.paquete_dao import PaqueteTuristicoDAO
from src.dao.reserva_dao import ReservaDAO
from src.models.usuario import Usuario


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
        """Despliega las opciones administrativas en consola.

        # TODO: [Integrante 3 / Módulo UI] Implementar el bucle interactivo
        # completo conectando los métodos de gestión de destinos, paquetes y reservas.
        """
        while True:
            print(f"\n=== PANEL ADMINISTRADOR ({self._usuario.nombre}) ===")
            print("1. Gestionar destinos (Crear / Actualizar / Desactivar / Listar)")
            print("2. Crear paquete turístico")
            print("3. Listar paquetes disponibles")
            print("4. Ver todas las reservas")
            print("0. Cerrar sesión")

            opcion = input("Selecciona una opción: ").strip()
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

    def gestionar_destinos(self) -> None:
        """Submenú CRUD lógico de destinos usando `DestinoDAO`.

        # TODO: [Integrante 3 / Módulo UI] Permitir crear, editar, listar
        # activos y desactivar destinos validando entradas con `Validador`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuAdmin.gestionar_destinos()."
        )

    def crear_paquete(self) -> None:
        """Flujo guiado para crear un `PaqueteTuristico` con sus destinos.

        # TODO: [Integrante 3 / Módulo UI] Listar destinos activos, seleccionar
        # uno o varios destinos, definir fechas, cupos y margen, y persistir
        # mediante `self._paquete_dao.crear(paquete)`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuAdmin.crear_paquete()."
        )

    def listar_paquetes(self) -> None:
        """Muestra los paquetes disponibles consultando `PaqueteTuristicoDAO`.

        # TODO: [Integrante 3 / Módulo UI] Formatear tabla legible en consola.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuAdmin.listar_paquetes()."
        )

    def ver_todas_reservas(self) -> None:
        """Muestra el listado global de reservas mediante `ReservaDAO.listar_todas()`.

        # TODO: [Integrante 3 / Módulo UI] Formatear tabla legible de reservas.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuAdmin.ver_todas_reservas()."
        )
