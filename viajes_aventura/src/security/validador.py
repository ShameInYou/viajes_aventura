"""Módulo de validación y sanitización estricta de entradas de usuario."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import re
from typing import Tuple, Union


class Validador:
    """Validador centralizado para datos de entrada y reglas de dominio."""

    _PATRON_EMAIL = re.compile(
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )

    @classmethod
    def validar_email(cls, email: str) -> str:
        """Valida formato de correo electrónico y lo normaliza en minúsculas.

        Args:
            email: Cadena de correo electrónico a validar.

        Returns:
            str: Correo electrónico limpio y en minúsculas.

        Raises:
            ValueError: Si el formato del correo es inválido o supera 150 caracteres.
        """
        correo_limpio = cls.validar_texto_no_vacio(email, "correo electrónico").lower()
        if len(correo_limpio) > 150 or not cls._PATRON_EMAIL.match(correo_limpio):
            raise ValueError("El formato del correo electrónico no es válido.")
        return correo_limpio

    @staticmethod
    def validar_texto_no_vacio(texto: str, nombre_campo: str = "campo") -> str:
        """Valida que un texto no sea nulo ni contenga solo espacios en blanco.

        Args:
            texto: Cadena a validar.
            nombre_campo: Nombre legible del campo para mensajes de error.

        Returns:
            str: Cadena sin espacios al inicio ni al final.

        Raises:
            ValueError: Si el texto no es un string o queda vacío tras strip().
        """
        if not isinstance(texto, str) or not texto.strip():
            raise ValueError(f"El campo '{nombre_campo}' no puede estar vacío.")
        return texto.strip()

    @staticmethod
    def validar_monto_positivo(
        monto: Union[int, float, Decimal, str],
        nombre_campo: str = "monto",
        permitir_cero: bool = False,
    ) -> Decimal:
        """Valida que un valor numérico sea válido y positivo.

        Args:
            monto: Valor numérico o cadena numérica a validar.
            nombre_campo: Nombre legible del campo para mensajes de error.
            permitir_cero: Si es True, acepta el valor 0.00 (útil para márgenes).

        Returns:
            Decimal: Monto validado y redondeado a 2 decimales.

        Raises:
            ValueError: Si el monto no es numérico o no cumple la condición positiva.
        """
        if isinstance(monto, bool):
            raise ValueError(f"El campo '{nombre_campo}' debe ser un número válido.")

        try:
            valor = Decimal(str(monto)).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(
                f"El campo '{nombre_campo}' debe ser un número válido."
            ) from exc

        if permitir_cero:
            if valor < Decimal("0.00"):
                raise ValueError(
                    f"El campo '{nombre_campo}' no puede ser negativo."
                )
        else:
            if valor <= Decimal("0.00"):
                raise ValueError(
                    f"El campo '{nombre_campo}' debe ser mayor que cero."
                )
        return valor

    @classmethod
    def validar_rango_fechas(
        cls,
        fecha_inicio: Union[date, str],
        fecha_fin: Union[date, str],
    ) -> Tuple[date, date]:
        """Valida un rango cronológico de fechas (formato YYYY-MM-DD si es str).

        Args:
            fecha_inicio: Fecha de inicio como `date` o string `YYYY-MM-DD`.
            fecha_fin: Fecha de término como `date` o string `YYYY-MM-DD`.

        Returns:
            Tuple[date, date]: Tupla `(fecha_inicio, fecha_fin)` validada.

        Raises:
            ValueError: Si el formato es incorrecto o `fecha_fin < fecha_inicio`.
        """
        inicio = cls._parsear_fecha(fecha_inicio, "fecha_inicio")
        fin = cls._parsear_fecha(fecha_fin, "fecha_fin")

        if fin < inicio:
            raise ValueError(
                "La fecha de término no puede ser anterior a la fecha de inicio."
            )
        return inicio, fin

    @staticmethod
    def _parsear_fecha(fecha: Union[date, str], nombre_campo: str) -> date:
        """Convierte una entrada `date` o string `YYYY-MM-DD` en objeto `date`."""
        if isinstance(fecha, datetime):
            return fecha.date()
        if isinstance(fecha, date):
            return fecha
        if isinstance(fecha, str):
            try:
                return datetime.strptime(fecha.strip(), "%Y-%m-%d").date()
            except ValueError as exc:
                raise ValueError(
                    f"El campo '{nombre_campo}' debe tener formato YYYY-MM-DD."
                ) from exc
        raise ValueError(
            f"El campo '{nombre_campo}' debe ser una fecha válida (YYYY-MM-DD)."
        )
