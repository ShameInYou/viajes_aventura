"""Entidad de dominio PaqueteTuristico (sin dependencias SQL)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import List, Optional, Union

from src.models.destino import Destino
from src.security.validador import Validador


class PaqueteTuristico:
    """Representa un paquete turístico compuesto por uno o más destinos.

    Encapsula fechas de vigencia, cupos disponibles, margen de ganancia de la
    agencia y el cálculo dinámico de su costo total en función de los destinos.
    """

    def __init__(
        self,
        nombre: str,
        fecha_inicio: Union[date, str],
        fecha_fin: Union[date, str],
        cupos_disponibles: int,
        margen_agencia: Union[int, float, Decimal, str] = Decimal("0.00"),
        costo_total: Union[int, float, Decimal, str] = Decimal("0.00"),
        destinos: Optional[List[Destino]] = None,
        id_paquete: Optional[int] = None,
    ) -> None:
        """Inicializa un paquete turístico validando fechas, cupos y montos.

        Args:
            nombre: Nombre comercial del paquete.
            fecha_inicio: Fecha de inicio (`date` o string `YYYY-MM-DD`).
            fecha_fin: Fecha de término (`date` o string `YYYY-MM-DD`).
            cupos_disponibles: Cantidad de cupos iniciales (>= 0).
            margen_agencia: Porcentaje o monto de margen de la agencia (>= 0).
            costo_total: Costo total calculado del paquete (>= 0).
            destinos: Lista opcional de objetos `Destino` asociados.
            id_paquete: Identificador único en BD (None si es nuevo).
        """
        inicio_valido, fin_valido = Validador.validar_rango_fechas(
            fecha_inicio, fecha_fin
        )
        if isinstance(cupos_disponibles, bool) or not isinstance(
            cupos_disponibles, int
        ) or cupos_disponibles < 0:
            raise ValueError("Los cupos disponibles deben ser un entero >= 0.")

        self._id: Optional[int] = id_paquete
        self._nombre: str = Validador.validar_texto_no_vacio(nombre, "nombre")
        self._fecha_inicio: date = inicio_valido
        self._fecha_fin: date = fin_valido
        self._cupos_disponibles: int = cupos_disponibles
        self._margen_agencia: Decimal = Validador.validar_monto_positivo(
            margen_agencia, "margen_agencia", permitir_cero=True
        )
        self._costo_total: Decimal = Validador.validar_monto_positivo(
            costo_total, "costo_total", permitir_cero=True
        )
        self._destinos: List[Destino] = list(destinos) if destinos else []

    @property
    def id(self) -> Optional[int]:
        """Retorna el identificador único del paquete."""
        return self._id

    @id.setter
    def id(self, valor: Optional[int]) -> None:
        """Asigna el identificador único del paquete."""
        self._id = valor

    @property
    def nombre(self) -> str:
        """Retorna el nombre del paquete turístico."""
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Actualiza el nombre validando texto no vacío."""
        self._nombre = Validador.validar_texto_no_vacio(valor, "nombre")

    @property
    def fecha_inicio(self) -> date:
        """Retorna la fecha de inicio del paquete."""
        return self._fecha_inicio

    @property
    def fecha_fin(self) -> date:
        """Retorna la fecha de término del paquete."""
        return self._fecha_fin

    @property
    def cupos_disponibles(self) -> int:
        """Retorna los cupos disponibles actuales."""
        return self._cupos_disponibles

    @property
    def margen_agencia(self) -> Decimal:
        """Retorna el margen de ganancia configurado para la agencia."""
        return self._margen_agencia

    @property
    def costo_total(self) -> Decimal:
        """Retorna el costo total vigente del paquete."""
        return self._costo_total

    @property
    def destinos(self) -> List[Destino]:
        """Retorna una copia de la lista de destinos para proteger el encapsulamiento."""
        return list(self._destinos)

    def agregar_destino(self, destino: Destino) -> None:
        """Asocia un destino activo al paquete y recalcula el costo total.

        # TODO: [Integrante 2 / Módulo Paquetes] Validar que `destino` sea
        # instancia de `Destino`, esté activo, no esté duplicado en `_destinos`,
        # agregarlo a `self._destinos` y llamar a `self.calcular_costo()`.

        Args:
            destino: Objeto Destino a incorporar al paquete.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar agregar_destino()."
        )

    def calcular_costo(self) -> Decimal:
        """Calcula y actualiza `_costo_total` sumando costos base + margen.

        # TODO: [Integrante 2 / Módulo Paquetes] Sumar `destino.costo_base` de
        # cada elemento en `self._destinos`, aplicar `self._margen_agencia`
        # (porcentaje o monto según regla de negocio definida), guardar en
        # `self._costo_total` con 2 decimales y retornarlo.

        Returns:
            Decimal: Costo total calculado del paquete.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar calcular_costo()."
        )

    def tiene_cupos(self, cantidad: int) -> bool:
        """Verifica si existen cupos suficientes para una cantidad de personas.

        # TODO: [Integrante 2 / Módulo Paquetes] Validar que `cantidad > 0`
        # y retornar `self._cupos_disponibles >= cantidad`.

        Args:
            cantidad: Número de cupos solicitados.

        Returns:
            bool: True si hay disponibilidad suficiente.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar tiene_cupos()."
        )

    def descontar_cupo(self, cantidad: int) -> None:
        """Descuenta cupos disponibles en el objeto de dominio tras validar stock.

        # TODO: [Integrante 2 / Módulo Paquetes] Validar `cantidad > 0` y
        # `self.tiene_cupos(cantidad)`; en caso contrario lanzar `ValueError`.
        # Luego restar `cantidad` de `self._cupos_disponibles`.

        Args:
            cantidad: Cantidad de cupos a descontar.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar descontar_cupo()."
        )

    def __repr__(self) -> str:
        return (
            f"PaqueteTuristico(id={self._id}, nombre={self._nombre!r}, "
            f"inicio={self._fecha_inicio}, fin={self._fecha_fin}, "
            f"cupos={self._cupos_disponibles}, costo_total={self._costo_total})"
        )
