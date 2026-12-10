"""Entidad de dominio Destino (sin dependencias SQL)."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional, Union

from src.security.validador import Validador


class Destino:
    """Representa un destino turístico disponible en el catálogo de la agencia."""

    def __init__(
        self,
        nombre: str,
        descripcion: str,
        ubicacion: str,
        costo_base: Union[int, float, Decimal, str],
        activo: bool = True,
        id_destino: Optional[int] = None,
    ) -> None:
        """Inicializa un destino turístico validando sus atributos base.

        Args:
            nombre: Nombre del destino turístico.
            descripcion: Descripción breve de actividades y atractivos.
            ubicacion: Ciudad, región o país del destino.
            costo_base: Costo base por persona (positivo).
            activo: Estado lógico del destino (True = disponible).
            id_destino: Identificador único en BD (None si aún no persiste).
        """
        self._id: Optional[int] = id_destino
        self._nombre: str = Validador.validar_texto_no_vacio(nombre, "nombre")
        self._descripcion: str = Validador.validar_texto_no_vacio(
            descripcion, "descripcion"
        )
        self._ubicacion: str = Validador.validar_texto_no_vacio(
            ubicacion, "ubicacion"
        )
        self._costo_base: Decimal = Validador.validar_monto_positivo(
            costo_base, "costo_base"
        )
        self._activo: bool = bool(activo)

    @property
    def id(self) -> Optional[int]:
        """Retorna el identificador único del destino."""
        return self._id

    @id.setter
    def id(self, valor: Optional[int]) -> None:
        """Asigna el identificador único del destino."""
        self._id = valor

    @property
    def nombre(self) -> str:
        """Retorna el nombre del destino."""
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Actualiza el nombre validando texto no vacío."""
        self._nombre = Validador.validar_texto_no_vacio(valor, "nombre")

    @property
    def descripcion(self) -> str:
        """Retorna la descripción del destino."""
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        """Actualiza la descripción validando texto no vacío."""
        self._descripcion = Validador.validar_texto_no_vacio(valor, "descripcion")

    @property
    def ubicacion(self) -> str:
        """Retorna la ubicación geográfica del destino."""
        return self._ubicacion

    @ubicacion.setter
    def ubicacion(self, valor: str) -> None:
        """Actualiza la ubicación validando texto no vacío."""
        self._ubicacion = Validador.validar_texto_no_vacio(valor, "ubicacion")

    @property
    def costo_base(self) -> Decimal:
        """Retorna el costo base del destino."""
        return self._costo_base

    @costo_base.setter
    def costo_base(self, valor: Union[int, float, Decimal, str]) -> None:
        """Actualiza el costo base validando que sea mayor que cero."""
        self._costo_base = Validador.validar_monto_positivo(valor, "costo_base")

    @property
    def activo(self) -> bool:
        """Indica si el destino está activo para nuevos paquetes."""
        return self._activo

    def desactivar(self) -> None:
        """Marca el destino como inactivo (eliminación lógica en dominio).

        # TODO: [Integrante 2 / Módulo Destinos] Validar reglas de negocio
        # adicionales si se requiere impedir desactivar destinos ya inactivos.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar desactivar()."
        )

    def __repr__(self) -> str:
        return (
            f"Destino(id={self._id}, nombre={self._nombre!r}, "
            f"ubicacion={self._ubicacion!r}, costo_base={self._costo_base}, "
            f"activo={self._activo})"
        )
