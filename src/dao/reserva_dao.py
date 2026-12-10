"""DAO para la gestión transaccional y atómica de reservas en MySQL."""

from __future__ import annotations

from typing import List, Optional

from src.config import ConexionDB, crear_conexion_db
from src.models.reserva import Reserva


class ReservaDAO:
    """Data Access Object exclusivo para la tabla `reservas` usando PyMySQL.

    Implementa operaciones transaccionales ACID (`begin()`, `commit()`,
    `rollback()`) mediante `with conexion.cursor() as cursor:`, consultas
    parametrizadas `%s` y acceso a columnas por nombre de clave (ej.
    `fila["id"]`) gracias a `DictCursor`, evitando sobreventa al descontar cupos.
    """

    def __init__(self, conexion_bd: Optional[ConexionDB] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionDB = conexion_bd or crear_conexion_db()

    def crear_reserva_transaccional(
        self,
        usuario_id: int,
        paquete_id: int,
        cantidad_personas: int,
    ) -> Reserva:
        """Crea una reserva descontando atómicamente los cupos del paquete.

        # TODO: [Integrante 3 / Módulo Reservas]
        # Implementar dentro de UNA única transacción: obtener
        # `conexion = self._bd.conectar()`, verificar que no sea `None`, iniciar
        # con `conexion.begin()`, ejecutar `conexion.commit()` al finalizar (y
        # `conexion.rollback()` en error), usando `with conexion.cursor() as cursor:`
        # y consultas `%s`:
        # 1. Validar `cantidad_personas > 0`.
        # 2. Bloquear fila del paquete para lectura segura (SQL parametrizado `%s`):
        #    SELECT costo_total, cupos_disponibles, activo
        #    FROM paquetes_turisticos
        #    WHERE id = %s
        #    FOR UPDATE
        # 3. Obtener `fila = cursor.fetchone()` y acceder a sus columnas por clave
        #    gracias a `DictCursor` (`fila["costo_total"]`, `fila["cupos_disponibles"]`,
        #    `fila["activo"]`); verificar que exista, esté activo y tenga
        #    `fila["cupos_disponibles"] >= cantidad_personas` (si no, lanzar ValueError).
        # 4. Calcular `monto_total = Decimal(str(fila["costo_total"])) * cantidad_personas`.
        # 5. Descontar cupos de manera atómica con `%s`:
        #    UPDATE paquetes_turisticos
        #    SET cupos_disponibles = cupos_disponibles - %s
        #    WHERE id = %s AND cupos_disponibles >= %s
        #    Verificar `cursor.rowcount == 1`.
        # 6. Insertar registro en `reservas` con `%s`:
        #    INSERT INTO reservas (usuario_id, paquete_id, cantidad_personas, monto_total, estado)
        #    VALUES (%s, %s, %s, %s, 'CONFIRMADA')
        # 7. Ejecutar `conexion.commit()` y retornar `Reserva` con `id_reserva=cursor.lastrowid`.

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
        # 1. Obtener `conexion = self._bd.conectar()`, usar
        #    `with conexion.cursor() as cursor:` y ejecutar SQL parametrizado `%s`:
        #    SELECT id, usuario_id, paquete_id, fecha_reserva,
        #           cantidad_personas, monto_total, estado
        #    FROM reservas
        #    WHERE usuario_id = %s
        #    ORDER BY fecha_reserva DESC
        # 2. Recorrer `cursor.fetchall()` accediendo a las columnas por nombre de
        #    clave gracias a `DictCursor` (ej. `fila["id"]`, `fila["usuario_id"]`,
        #    `fila["paquete_id"]`, `fila["fecha_reserva"]`, `fila["cantidad_personas"]`,
        #    `fila["monto_total"]`, `fila["estado"]`), mapear a `Reserva(...)` y retornar.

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
        # 1. Obtener `conexion = self._bd.conectar()`, usar
        #    `with conexion.cursor() as cursor:` y ejecutar SQL (usando
        #    placeholders `%s` ante cualquier parámetro):
        #    SELECT id, usuario_id, paquete_id, fecha_reserva,
        #           cantidad_personas, monto_total, estado
        #    FROM reservas
        #    ORDER BY fecha_reserva DESC
        # 2. Recorrer `cursor.fetchall()` accediendo por nombre de clave gracias a
        #    `DictCursor` (ej. `fila["id"]`, `fila["usuario_id"]`, `fila["estado"]`),
        #    mapear cada fila a `Reserva(...)` y retornar la lista.

        Returns:
            List[Reserva]: Historial completo de reservas del sistema.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo Reservas] Implementar ReservaDAO.listar_todas()."
        )
