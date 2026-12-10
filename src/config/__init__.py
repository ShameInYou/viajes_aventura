"""Paquete de configuración e infraestructura de base de datos."""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv

from src.config.conexion import ConexionDB

_conexion_por_defecto: Optional[ConexionDB] = None


def crear_conexion_db() -> ConexionDB:
    """Retorna la instancia compartida de `ConexionDB` configurada desde `.env`.

    Usa valores por defecto compatibles con `viajes_aventura` si no existe `.env`.
    """
    global _conexion_por_defecto
    if _conexion_por_defecto is None:
        load_dotenv()
        puerto_str = os.getenv("DB_PORT", "3306").strip() or "3306"
        try:
            puerto = int(puerto_str)
        except ValueError as exc:
            raise ValueError(
                "La variable 'DB_PORT' debe ser un número entero válido."
            ) from exc

        _conexion_por_defecto = ConexionDB(
            host=os.getenv("DB_HOST", "127.0.0.1").strip() or "127.0.0.1",
            user=os.getenv("DB_USER", "root").strip() or "root",
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "viajes_aventura").strip() or "viajes_aventura",
            port=puerto,
        )
    return _conexion_por_defecto


__all__ = ["ConexionDB", "crear_conexion_db"]
