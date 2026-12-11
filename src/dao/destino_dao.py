"""DAO para la gestión de persistencia de destinos turísticos en MySQL."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pymysql
from pymysql.connections import Connection

from src.config import ConexionDB, crear_conexion_db
from src.models.destino import Destino


class DestinoDAO:
    """Data Access Object exclusivo para la tabla `destinos` usando PyMySQL.

    Utiliza `with conexion.cursor() as cursor:`, consultas parametrizadas (`%s`),
    acceso a columnas por nombre de clave (ej. `fila["id"]`) gracias a `DictCursor`
    y eliminación lógica mediante la columna `activo`.
    """

    def __init__(self, conexion_bd: Optional[ConexionDB] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionDB = conexion_bd or crear_conexion_db()

    def _obtener_conexion(self) -> Connection:
        """Obtiene una conexión activa a MySQL o lanza ConnectionError."""
        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError(
                "No se pudo establecer la conexión con la base de datos MySQL."
            )
        return conexion

    @staticmethod
    def _validar_id(destino_id: int) -> int:
        """Valida que el identificador de destino sea un entero positivo."""
        if (
            isinstance(destino_id, bool)
            or not isinstance(destino_id, int)
            or destino_id <= 0
        ):
            raise ValueError("El 'destino_id' debe ser un entero positivo.")
        return destino_id

    @staticmethod
    def _mapear_fila(fila: Dict[str, Any]) -> Destino:
        """Convierte una fila de `DictCursor` en una entidad `Destino`."""
        return Destino(
            id_destino=int(fila["id"]),
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            ubicacion=fila["ubicacion"],
            costo_base=fila["costo_base"],
            activo=bool(fila["activo"]),
        )

    def crear(self, destino: Destino) -> Destino:
        """Registra un nuevo destino turístico en la tabla `destinos`.

        Args:
            destino: Entidad `Destino` validada.

        Returns:
            Destino: Entidad persistida con su `id` asignado.

        Raises:
            TypeError: Si `destino` no es instancia de `Destino`.
            ValueError: Si ya existe un destino con el mismo nombre.
            ConnectionError: Si falla la conexión con MySQL.
        """
        if not isinstance(destino, Destino):
            raise TypeError("Se esperaba una instancia válida de Destino.")

        conexion = self._obtener_conexion()
        sql = """
            INSERT INTO destinos (nombre, descripcion, ubicacion, costo_base, activo)
            VALUES (%s, %s, %s, %s, %s)
        """
        parametros = (
            destino.nombre,
            destino.descripcion,
            destino.ubicacion,
            destino.costo_base,
            destino.activo,
        )

        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                destino.id = int(cursor.lastrowid)
            conexion.commit()
            return destino
        except pymysql.IntegrityError as exc:
            conexion.rollback()
            raise ValueError(
                f"Ya existe un destino registrado con el nombre '{destino.nombre}'."
            ) from exc

    def actualizar(self, destino: Destino) -> bool:
        """Actualiza los datos de un destino existente por su ID.

        Args:
            destino: Entidad `Destino` con `id` existente y datos actualizados.

        Returns:
            bool: True si se modificó al menos una fila.

        Raises:
            TypeError: Si `destino` no es instancia de `Destino`.
            ValueError: Si el destino no tiene un `id` válido o el nombre se duplica.
            ConnectionError: Si falla la conexión con MySQL.
        """
        if not isinstance(destino, Destino):
            raise TypeError("Se esperaba una instancia válida de Destino.")
        if destino.id is None:
            raise ValueError(
                "No se puede actualizar un destino sin un 'id' asignado."
            )
        destino_id = self._validar_id(destino.id)

        conexion = self._obtener_conexion()
        sql = """
            UPDATE destinos
            SET nombre = %s, descripcion = %s, ubicacion = %s, costo_base = %s
            WHERE id = %s
        """
        parametros = (
            destino.nombre,
            destino.descripcion,
            destino.ubicacion,
            destino.costo_base,
            destino_id,
        )

        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                actualizado = cursor.rowcount > 0
            conexion.commit()
            return actualizado
        except pymysql.IntegrityError as exc:
            conexion.rollback()
            raise ValueError(
                f"Ya existe otro destino con el nombre '{destino.nombre}'."
            ) from exc

    def desactivar(self, destino_id: int) -> bool:
        """Realiza la baja lógica de un destino (`activo = FALSE`).

        Args:
            destino_id: Identificador único del destino a desactivar.

        Returns:
            bool: True si el destino fue desactivado.
        """
        id_valido = self._validar_id(destino_id)
        conexion = self._obtener_conexion()
        sql = """
            UPDATE destinos
            SET activo = %s
            WHERE id = %s AND activo = %s
        """

        with conexion.cursor() as cursor:
            cursor.execute(sql, (False, id_valido, True))
            desactivado = cursor.rowcount > 0
        conexion.commit()
        return desactivado

    def listar_activos(self) -> List[Destino]:
        """Lista todos los destinos activos ordenados alfabéticamente.

        Returns:
            List[Destino]: Lista de destinos con `activo = True`.
        """
        conexion = self._obtener_conexion()
        sql = """
            SELECT id, nombre, descripcion, ubicacion, costo_base, activo
            FROM destinos
            WHERE activo = %s
            ORDER BY nombre ASC
        """

        with conexion.cursor() as cursor:
            cursor.execute(sql, (True,))
            filas = cursor.fetchall()

        return [self._mapear_fila(fila) for fila in filas]

    def buscar_por_id(self, destino_id: int) -> Optional[Destino]:
        """Obtiene un destino específico por su ID.

        Args:
            destino_id: Identificador del destino.

        Returns:
            Optional[Destino]: Entidad encontrada o `None`.
        """
        id_valido = self._validar_id(destino_id)
        conexion = self._obtener_conexion()
        sql = """
            SELECT id, nombre, descripcion, ubicacion, costo_base, activo
            FROM destinos
            WHERE id = %s
            LIMIT 1
        """

        with conexion.cursor() as cursor:
            cursor.execute(sql, (id_valido,))
            fila = cursor.fetchone()

        if fila is None:
            return None
        return self._mapear_fila(fila)
