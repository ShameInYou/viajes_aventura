"""Módulo de conexión segura a MySQL Server 8.0 mediante patrón Singleton."""

from __future__ import annotations

from contextlib import contextmanager
import os
from typing import Generator, Optional

from dotenv import load_dotenv
import pymysql
from pymysql.connections import Connection as PyMySQLConnection
from pymysql.cursors import Cursor as PyMySQLCursor
import pymysql.cursors
from pymysql.err import MySQLError


class ConexionBD:
    """Gestor Singleton de conexión segura hacia MySQL Server 8.0 con PyMySQL.

    Carga las credenciales desde variables de entorno definidas en `.env`
    usando `python-dotenv` y centraliza la apertura, verificación y cierre
    de conexiones con `DictCursor`, `utf8mb4` y `autocommit=False`.
    """

    _instancia: Optional[ConexionBD] = None

    def __new__(cls) -> ConexionBD:
        """Garantiza una única instancia de ConexionBD (patrón Singleton)."""
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializado = False
        return cls._instancia

    def __init__(self) -> None:
        """Inicializa los parámetros de conexión leyendo desde `.env`."""
        if getattr(self, "_inicializado", False):
            return

        load_dotenv()

        self._host: str = self._leer_env("DB_HOST")
        self._port: int = self._leer_puerto("DB_PORT")
        self._user: str = self._leer_env("DB_USER")
        self._password: str = self._leer_env("DB_PASSWORD")
        self._database: str = self._leer_env("DB_NAME")
        self._conexion: Optional[PyMySQLConnection] = None
        self._inicializado = True

    @staticmethod
    def _leer_env(clave: str) -> str:
        """Lee y valida que una variable de entorno obligatoria exista."""
        valor = os.getenv(clave)
        if valor is None or not valor.strip():
            raise EnvironmentError(
                f"Falta la variable de entorno obligatoria '{clave}'. "
                "Copia '.env.example' a '.env' y configura tus credenciales."
            )
        return valor.strip()

    @classmethod
    def _leer_puerto(cls, clave: str) -> int:
        """Lee y valida el puerto TCP de MySQL como entero positivo."""
        valor = cls._leer_env(clave)
        try:
            puerto = int(valor)
        except ValueError as exc:
            raise ValueError(
                f"La variable '{clave}' debe ser un número entero válido."
            ) from exc
        if puerto <= 0 or puerto > 65535:
            raise ValueError(f"El puerto '{clave}' debe estar entre 1 y 65535.")
        return puerto

    @property
    def host(self) -> str:
        """Retorna el host configurado de MySQL."""
        return self._host

    @property
    def port(self) -> int:
        """Retorna el puerto configurado de MySQL."""
        return self._port

    @property
    def database(self) -> str:
        """Retorna el nombre de la base de datos configurada."""
        return self._database

    def _crear_conexion(self) -> PyMySQLConnection:
        """Crea y retorna una nueva conexión PyMySQL configurada con DictCursor."""
        return pymysql.connect(
            host=self._host,
            port=self._port,
            user=self._user,
            password=self._password,
            database=self._database,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )

    def obtener_conexion(self) -> PyMySQLConnection:
        """Obtiene una conexión activa a MySQL, reconectando si es necesario.

        Returns:
            PyMySQLConnection: Conexión activa con `DictCursor`, `utf8mb4` y
            `autocommit=False` para controlar transacciones manualmente con
            `commit()` y `rollback()`.

        Raises:
            ConnectionError: Si no es posible establecer conexión con MySQL.
        """
        try:
            if self._conexion is not None and self._conexion.open:
                try:
                    self._conexion.ping(reconnect=False)
                    return self._conexion
                except MySQLError:
                    self.cerrar_conexion()

            self._conexion = self._crear_conexion()
            return self._conexion
        except MySQLError as exc:
            raise ConnectionError(
                f"No se pudo conectar a MySQL ({self._host}:{self._port}/{self._database}): {exc}"
            ) from exc

    @contextmanager
    def obtener_cursor(
        self,
        dictionary: bool = True,
        commit: bool = False,
    ) -> Generator[PyMySQLCursor, None, None]:
        """Provee un cursor administrado con `commit()` y `rollback()` manual.

        Args:
            dictionary: Si es True, usa `DictCursor` (valor por defecto de la
                conexión); si es False, usa el cursor estándar posicional.
            commit: Si es True, confirma la transacción con `conexion.commit()`
                al salir sin errores.

        Yields:
            PyMySQLCursor: Cursor listo para ejecutar consultas parametrizadas (`%s`).
        """
        conexion = self.obtener_conexion()
        try:
            cursor_ctx = (
                conexion.cursor()
                if dictionary
                else conexion.cursor(pymysql.cursors.Cursor)
            )
            with cursor_ctx as cursor:
                yield cursor
            if commit:
                conexion.commit()
        except Exception:
            if conexion.open:
                conexion.rollback()
            raise

    def cerrar_conexion(self) -> None:
        """Cierra la conexión activa a MySQL si existe y está abierta."""
        try:
            if self._conexion is not None and self._conexion.open:
                self._conexion.close()
        finally:
            self._conexion = None

    @classmethod
    def reiniciar_instancia(cls) -> None:
        """Cierra la conexión actual y reinicia el Singleton (útil para pruebas)."""
        if cls._instancia is not None:
            cls._instancia.cerrar_conexion()
            cls._instancia = None
