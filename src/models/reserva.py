"""Entidad de dominio Reserva (sin dependencias SQL)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional, Union

from src.security.validador import Validador


class Reserva:
    """Representa una reserva de paquete turístico realizada por un cliente."""

    ESTADOS_VALIDOS = ("CONFIRMADA", "CANCELADA")

    def __init__(
        self,
        usuario_id: int,
        paquete_id: int,
        cantidad_personas: int,
        monto_total: Union[int, float, Decimal, str],
        fecha_reserva: Optional[datetime] = None,
        estado: str = "CONFIRMADA",
        id_reserva: Optional[int] = None,
    ) -> None:
        """Inicializa una reserva validando cantidades, montos y estado.

        Args:
            usuario_id: ID del usuario cliente que realiza la reserva.
            paquete_id: ID del paquete turístico reservado.
            cantidad_personas: Número de pasajeros (> 0).
            monto_total: Monto total de la reserva (>= 0).
            fecha_reserva: Fecha y hora de emisión (por defecto ahora).
            estado: Estado de la reserva ('CONFIRMADA' o 'CANCELADA').
            id_reserva: Identificador único en BD (None si es nueva).
        """
        if isinstance(usuario_id, bool) or not isinstance(usuario_id, int) or usuario_id <= 0:
            raise ValueError("El 'usuario_id' debe ser un entero positivo.")
        if isinstance(paquete_id, bool) or not isinstance(paquete_id, int) or paquete_id <= 0:
            raise ValueError("El 'paquete_id' debe ser un entero positivo.")
        if (
            isinstance(cantidad_personas, bool)
            or not isinstance(cantidad_personas, int)
            or cantidad_personas <= 0
        ):
            raise ValueError("La cantidad de personas debe ser mayor que cero.")

        self._id: Optional[int] = id_reserva
        self._usuario_id: int = usuario_id
        self._paquete_id: int = paquete_id
        self._fecha_reserva: datetime = fecha_reserva or datetime.now()
        self._cantidad_personas: int = cantidad_personas
        self._monto_total: Decimal = Validador.validar_monto_positivo(
            monto_total, "monto_total", permitir_cero=True
        )
        self._estado: str = self._validar_estado(estado)

    @classmethod
    def _validar_estado(cls, estado: str) -> str:
        """Valida que el estado pertenezca al conjunto permitido."""
        estado_limpio = Validador.validar_texto_no_vacio(estado, "estado").upper()
        if estado_limpio not in cls.ESTADOS_VALIDOS:
            raise ValueError(
                f"Estado inválido '{estado}'. Permitidos: {cls.ESTADOS_VALIDOS}."
            )
        return estado_limpio

    @property
    def id(self) -> Optional[int]:
        """Retorna el identificador único de la reserva."""
        return self._id

    @id.setter
    def id(self, valor: Optional[int]) -> None:
        """Asigna el identificador único de la reserva."""
        self._id = valor

    @property
    def usuario_id(self) -> int:
        """Retorna el ID del usuario propietario de la reserva."""
        return self._usuario_id

    @property
    def paquete_id(self) -> int:
        """Retorna el ID del paquete turístico reservado."""
        return self._paquete_id

    @property
    def fecha_reserva(self) -> datetime:
        """Retorna la fecha y hora de creación de la reserva."""
        return self._fecha_reserva

    @property
    def cantidad_personas(self) -> int:
        """Retorna la cantidad de personas reservadas."""
        return self._cantidad_personas

    @property
    def monto_total(self) -> Decimal:
        """Retorna el monto total calculado de la reserva."""
        return self._monto_total

    @property
    def estado(self) -> str:
        """Retorna el estado actual ('CONFIRMADA' o 'CANCELADA')."""
        return self._estado

    def cancelar(self) -> None:
        """Cambia el estado de la reserva a 'CANCELADA'.

        # TODO: [Integrante 3 / Módulo Reservas] Validar que la reserva no esté
        # ya cancelada (lanzar ValueError si ya lo está) y actualizar
        # `self._estado = 'CANCELADA'`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo Reservas] Implementar cancelar()."
        )

    def __repr__(self) -> str:
        return (
            f"Reserva(id={self._id}, usuario_id={self._usuario_id}, "
            f"paquete_id={self._paquete_id}, personas={self._cantidad_personas}, "
            f"monto_total={self._monto_total}, estado={self._estado!r})"
        )
