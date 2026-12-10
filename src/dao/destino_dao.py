"""DAO para la gestión de persistencia de destinos turísticos en MySQL."""

from __future__ import annotations

from typing import List, Optional

from src.config.conexion import ConexionBD
from src.models.destino import Destino


class DestinoDAO:
    """Data Access Object exclusivo para la tabla `destinos` usando PyMySQL.

    Utiliza `with conexion.cursor() as cursor:`, consultas parametrizadas (`%s`),
    acceso a columnas por nombre de clave (ej. `fila["id"]`) gracias a `DictCursor`
    y eliminación lógica mediante la columna `activo`.
    """

    def __init__(self, conexion_bd: Optional[ConexionBD] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionBD = conexion_bd or ConexionBD()

    def crear(self, destino: Destino) -> Destino:
        """Registra un nuevo destino turístico en la tabla `destinos`.

        # TODO: [Integrante 2 / Módulo Destinos]
        # 1. Obtener `conexion = self._bd.obtener_conexion()` y usar
        #    `with conexion.cursor() as cursor:`.
        # 2. Ejecutar SQL parametrizado con `%s`:
        #    INSERT INTO destinos (nombre, descripcion, ubicacion, costo_base, activo)
        #    VALUES (%s, %s, %s, %s, %s)
        # 3. Ejecutar `conexion.commit()`, asignar `destino.id = cursor.lastrowid`
        #    y retornar `destino`.
        # 4. Ejecutar `conexion.rollback()` ante error y manejar
        #    `pymysql.IntegrityError` si el nombre ya existe.

        Args:
            destino: Entidad `Destino` validada.

        Returns:
            Destino: Entidad persistida con su `id` asignado.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar DestinoDAO.crear()."
        )

    def actualizar(self, destino: Destino) -> bool:
        """Actualiza los datos de un destino existente por su ID.

        # TODO: [Integrante 2 / Módulo Destinos]
        # 1. Verificar que `destino.id` no sea None.
        # 2. Usar `with conexion.cursor() as cursor:` y ejecutar SQL parametrizado
        #    con `%s`:
        #    UPDATE destinos
        #    SET nombre = %s, descripcion = %s, ubicacion = %s, costo_base = %s
        #    WHERE id = %s
        # 3. Ejecutar `conexion.commit()` (`conexion.rollback()` si falla) y
        #    retornar `cursor.rowcount > 0`.

        Args:
            destino: Entidad `Destino` con `id` existente y datos actualizados.

        Returns:
            bool: True si se modificó al menos una fila.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar DestinoDAO.actualizar()."
        )

    def desactivar(self, destino_id: int) -> bool:
        """Realiza la baja lógica de un destino (`activo = FALSE`).

        # TODO: [Integrante 2 / Módulo Destinos]
        # 1. Usar `with conexion.cursor() as cursor:` y ejecutar SQL parametrizado
        #    con `%s`:
        #    UPDATE destinos SET activo = FALSE WHERE id = %s AND activo = TRUE
        # 2. Ejecutar `conexion.commit()` (`conexion.rollback()` si falla) y
        #    retornar `cursor.rowcount > 0`.

        Args:
            destino_id: Identificador único del destino a desactivar.

        Returns:
            bool: True si el destino fue desactivado.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar DestinoDAO.desactivar()."
        )

    def listar_activos(self) -> List[Destino]:
        """Lista todos los destinos activos ordenados alfabéticamente.

        # TODO: [Integrante 2 / Módulo Destinos]
        # 1. Usar `with conexion.cursor() as cursor:` (con `DictCursor`) y
        #    ejecutar SQL (manteniendo estándar parametrizado `%s` ante filtros):
        #    SELECT id, nombre, descripcion, ubicacion, costo_base, activo
        #    FROM destinos
        #    WHERE activo = TRUE
        #    ORDER BY nombre ASC
        # 2. Recorrer `cursor.fetchall()` accediendo a columnas por nombre de clave
        #    (ej. `fila["id"]`, `fila["nombre"]`, `fila["descripcion"]`,
        #    `fila["ubicacion"]`, `fila["costo_base"]`, `fila["activo"]`),
        #    mapear cada fila a `Destino(...)` y retornar la lista.

        Returns:
            List[Destino]: Lista de destinos con `activo = True`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar DestinoDAO.listar_activos()."
        )

    def buscar_por_id(self, destino_id: int) -> Optional[Destino]:
        """Obtiene un destino específico por su ID.

        # TODO: [Integrante 2 / Módulo Destinos]
        # 1. Usar `with conexion.cursor() as cursor:` y ejecutar SQL parametrizado
        #    con `%s`:
        #    SELECT id, nombre, descripcion, ubicacion, costo_base, activo
        #    FROM destinos
        #    WHERE id = %s
        #    LIMIT 1
        # 2. Obtener `fila = cursor.fetchone()`. Si existe, acceder por nombre de
        #    clave gracias a `DictCursor` (ej. `fila["id"]`, `fila["nombre"]`)
        #    y retornar `Destino(...)`, o `None` si no existe.

        Args:
            destino_id: Identificador del destino.

        Returns:
            Optional[Destino]: Entidad encontrada o `None`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Destinos] Implementar DestinoDAO.buscar_por_id()."
        )
