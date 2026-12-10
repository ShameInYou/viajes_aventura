"""DAO para la gestión transaccional y atómica de reservas en MySQL."""

from __future__ import annotations

from typing import List, Optional

from src.config.conexion import ConexionBD
from src.models.reserva import Reserva


class ReservaDAO:
    """Data Access Object exclusivo para la tabla `reservas`.

    Implementa operaciones transaccionales ACID para evitar sobreventa
    (race conditions) al descontar cupos de `paquetes_turisticos`.
    """

    def __init__(self, conexion_bd: Optional[ConexionBD] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionBD = conexion_bd or ConexionBD()

    def crear_reserva_transaccional(
        self,
        usuario_id: int,
        paquete_id: int,
        cantidad_personas: int,
    ) -> Reserva:
        """Crea una reserva descontando atómicamente los cupos del paquete.

        # TODO: [Integrante 3 / Módulo Reservas]
        # Implementar dentro de UNA única transacción (`commit=True`, rollback en error):
        # 1. Validar `cantidad_personas > 0`.
        # 2. Bloquear fila del paquete para lectura segura:
        #    SELECT costo_total, cupos_disponibles, activo
        #    FROM paquetes_turisticos
        #    WHERE id = %s
        #    FOR UPDATE
        # 3. Verificar que el paquete exista, esté activo y tenga
        #    `cupos_disponibles >= cantidad_personas` (si no, lanzar ValueError).
        # 4. Calcular `monto_total = Decimal(costo_total) * cantidad_personas`.
        # 5. Descontar cupos de manera atómica:
        #    UPDATE paquetes_turisticos
        #    SET cupos_disponibles = cupos_disponibles - %s
        #    WHERE id = %s AND cupos_disponibles >= %s
        #    Verificar `cursor.rowcount == 1`.
        # 6. Insertar registro en `reservas`:
        #    INSERT INTO reservas (usuario_id, paquete_id, cantidad_personas, monto_total, estado)
        #    VALUES (%s, %s, %s, %s, 'CONFIRMADA')
        # 7. Retornar entidad `Reserva` persistida con `id_reserva=cursor.lastrowid`.

        Args:
            usuario_id: ID del cliente autenticado.
            paquete_id: ID del paquete turístico a reservar.
            cantidad_personas: Número de pasajeros (> 0).

        Returns:
            Reserva: Reserva confirmada y persistida en MySQL.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo Reservas] Implementar crear_reserva_transaccional()."
        )

    def listar_por_usuario(self, usuario_id: int) -> List[Reserva]:
        """Obtiene el historial de reservas de un cliente específico.

        # TODO: [Integrante 3 / Módulo Reservas]
        # 1. Ejecutar SQL parametrizado:
        #    SELECT id, usuario_id, paquete_id, fecha_reserva,
        #           cantidad_personas, monto_total, estado
        #    FROM reservas
        #    WHERE usuario_id = %s
        #    ORDER BY fecha_reserva DESC
        # 2. Mapear cada fila a `Reserva(...)` y retornar la lista.

        Args:
            usuario_id: ID del cliente.

        Returns:
            List[Reserva]: Lista de reservas asociadas al usuario.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo Reservas] Implementar ReservaDAO.listar_por_usuario()."
        )

    def listar_todas(self) -> List[Reserva]:
        """Lista todas las reservas registradas (vista exclusiva de Administrador).

        # TODO: [Integrante 3 / Módulo Reservas]
        # 1. Ejecutar SQL:
        #    SELECT id, usuario_id, paquete_id, fecha_reserva,
        #           cantidad_personas, monto_total, estado
        #    FROM reservas
        #    ORDER BY fecha_reserva DESC
        # 2. Mapear cada fila a `Reserva(...)` y retornar la lista.

        Returns:
            List[Reserva]: Historial completo de reservas del sistema.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo Reservas] Implementar ReservaDAO.listar_todas()."
        )
