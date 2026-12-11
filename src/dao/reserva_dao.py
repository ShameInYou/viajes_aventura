"""DAO para la gestión transaccional y atómica de reservas en MySQL."""

from __future__ import annotations

from decimal import Decimal
from typing import List, Optional

from pymysql.err import MySQLError

from src.config import ConexionDB, crear_conexion_db
from src.models.reserva import Reserva


class ReservaDAO:
    """Data Access Object exclusivo para la tabla `reservas` usando PyMySQL.

    Implementa operaciones transaccionales ACID (`begin()`, `commit()`,
    `rollback()`) mediante `with conexion.cursor() as cursor:`, consultas
    parametrizadas `%s` y acceso a columnas por nombre de clave gracias a
    `DictCursor`, evitando sobreventa al descontar cupos.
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

        Args:
            usuario_id: ID del cliente autenticado.
            paquete_id: ID del paquete turístico a reservar.
            cantidad_personas: Número de pasajeros (> 0).

        Returns:
            Reserva: Reserva confirmada y persistida en MySQL.
        """
        if (
            isinstance(usuario_id, bool)
            or not isinstance(usuario_id, int)
            or usuario_id <= 0
        ):
            raise ValueError("El 'usuario_id' debe ser un entero positivo.")
        if (
            isinstance(paquete_id, bool)
            or not isinstance(paquete_id, int)
            or paquete_id <= 0
        ):
            raise ValueError("El 'paquete_id' debe ser un entero positivo.")
        if (
            isinstance(cantidad_personas, bool)
            or not isinstance(cantidad_personas, int)
            or cantidad_personas <= 0
        ):
            raise ValueError("La cantidad de personas debe ser mayor que cero.")

        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError("No se pudo establecer conexión con MySQL.")

        try:
            conexion.begin()
            with conexion.cursor() as cursor:
                # 1. Bloquear la fila del paquete para evitar sobreventa (concurrencia)
                sql_paquete = """
                    SELECT costo_total, cupos_disponibles, activo
                    FROM paquetes_turisticos
                    WHERE id = %s
                    FOR UPDATE
                """
                cursor.execute(sql_paquete, (paquete_id,))
                fila = cursor.fetchone()

                if fila is None:
                    raise ValueError(f"No existe el paquete con ID {paquete_id}.")
                if not fila["activo"]:
                    raise ValueError("El paquete seleccionado no está activo.")
                if fila["cupos_disponibles"] < cantidad_personas:
                    raise ValueError(
                        f"Cupos insuficientes. Disponibles: {fila['cupos_disponibles']}."
                    )

                # 2. Calcular monto total con precisión decimal
                costo_unitario = Decimal(str(fila["costo_total"]))
                monto_total = (costo_unitario * cantidad_personas).quantize(
                    Decimal("0.01")
                )

                # 3. Descontar cupos de forma atómica
                sql_descuento = """
                    UPDATE paquetes_turisticos
                    SET cupos_disponibles = cupos_disponibles - %s
                    WHERE id = %s AND cupos_disponibles >= %s
                """
                cursor.execute(
                    sql_descuento,
                    (cantidad_personas, paquete_id, cantidad_personas),
                )
                if cursor.rowcount != 1:
                    raise ValueError("No fue posible descontar los cupos del paquete.")

                # 4. Insertar reserva confirmada
                sql_reserva = """
                    INSERT INTO reservas
                        (usuario_id, paquete_id, cantidad_personas, monto_total, estado)
                    VALUES (%s, %s, %s, %s, 'CONFIRMADA')
                """
                cursor.execute(
                    sql_reserva,
                    (usuario_id, paquete_id, cantidad_personas, monto_total),
                )
                reserva_id = cursor.lastrowid

            conexion.commit()
            return Reserva(
                usuario_id=usuario_id,
                paquete_id=paquete_id,
                cantidad_personas=cantidad_personas,
                monto_total=monto_total,
                estado="CONFIRMADA",
                id_reserva=reserva_id,
            )
        except (ValueError, MySQLError) as exc:
            conexion.rollback()
            if isinstance(exc, MySQLError):
                raise RuntimeError(
                    "Error en base de datos al procesar la reserva."
                ) from exc
            raise

    def listar_por_usuario(self, usuario_id: int) -> List[Reserva]:
        """Obtiene el historial de reservas de un cliente específico.

        Args:
            usuario_id: ID del cliente.

        Returns:
            List[Reserva]: Lista de reservas asociadas al usuario.
        """
        if (
            isinstance(usuario_id, bool)
            or not isinstance(usuario_id, int)
            or usuario_id <= 0
        ):
            raise ValueError("El 'usuario_id' debe ser un entero positivo.")

        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError("No se pudo establecer conexión con MySQL.")

        sql = """
            SELECT id, usuario_id, paquete_id, fecha_reserva,
                   cantidad_personas, monto_total, estado
            FROM reservas
            WHERE usuario_id = %s
            ORDER BY fecha_reserva DESC
        """
        with conexion.cursor() as cursor:
            cursor.execute(sql, (usuario_id,))
            filas = cursor.fetchall()

        return [self._mapear_reserva(fila) for fila in filas]

    def listar_todas(self) -> List[Reserva]:
        """Lista todas las reservas registradas (vista exclusiva de Administrador).

        Returns:
            List[Reserva]: Historial completo de reservas del sistema.
        """
        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError("No se pudo establecer conexión con MySQL.")

        sql = """
            SELECT id, usuario_id, paquete_id, fecha_reserva,
                   cantidad_personas, monto_total, estado
            FROM reservas
            ORDER BY fecha_reserva DESC
        """
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()

        return [self._mapear_reserva(fila) for fila in filas]

    @staticmethod
    def _mapear_reserva(fila: dict) -> Reserva:
        """Convierte una fila de DictCursor en una entidad de dominio Reserva."""
        return Reserva(
            usuario_id=fila["usuario_id"],
            paquete_id=fila["paquete_id"],
            cantidad_personas=fila["cantidad_personas"],
            monto_total=fila["monto_total"],
            fecha_reserva=fila["fecha_reserva"],
            estado=fila["estado"],
            id_reserva=fila["id"],
        )
