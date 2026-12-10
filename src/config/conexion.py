"""Módulo de conexión segura a MySQL Server 8.0 mediante patrón Singleton."""

from __future__ import annotations

from contextlib import contextmanager
import os
from typing import Any, Generator, Optional

from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error as MySQLError
from mysql.connector.connection import MySQLConnection
from mysql.connector.cursor import MySQLCursor


class ConexionBD:
    """Gestor Singleton de conexión segura hacia MySQL Server 8.0.

    Carga las credenciales desde variables de entorno definidas en `.env`
    usando `python-dotenv` y centraliza la apertura, verificación y cierre
    de conexiones para evitar credenciales hardcodeadas.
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
        self._conexion: Optional[MySQLConnection] = None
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

    def obtener_conexion(self) -> MySQLConnection:
        """Obtiene una conexión activa a MySQL, reconectando si es necesario.

        Returns:
            MySQLConnection: Conexión activa con autocommit desactivado
            para soportar transacciones explícitas en la capa DAO.

        Raises:
            ConnectionError: Si no es posible establecer conexión con MySQL.
        """
        try:
            if self._conexion is None or not self._conexion.is_connected():
                self._conexion = mysql.connector.connect(
                    host=self._host,
                    port=self._port,
                    user=self._user,
                    password=self._password,
                    database=self._database,
                    autocommit=False,
                    charset="utf8mb4",
                    use_pure=True,
                )
            else:
                self._conexion.ping(reconnect=True, attempts=2, delay=1)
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
    ) -> Generator[MySQLCursor, None, None]:
        """Provee un cursor administrado con commit/rollback automático.

        Args:
            dictionary: Si es True, retorna filas como diccionarios.
            commit: Si es True, confirma la transacción al salir sin errores.

        Yields:
            MySQLCursor: Cursor listo para ejecutar consultas parametrizadas (%s).
        """
        conexion = self.obtener_conexion()
        cursor: Optional[MySQLCursor] = None
        try:
            cursor = conexion.cursor(dictionary=dictionary)
            yield cursor
            if commit:
                conexion.commit()
        except Exception:
            if conexion.is_connected():
                conexion.rollback()
            raise
        finally:
            if cursor is not None:
                cursor.close()

    def cerrar_conexion(self) -> None:
        """Cierra la conexión activa a MySQL si existe y está abierta."""
        if self._conexion is not None and self._conexion.is_connected():
            self._conexion.close()
        self._conexion = None

    @classmethod
    def reiniciar_instancia(cls) -> None:
        """Cierra la conexión actual y reinicia el Singleton (útil para pruebas)."""
        if cls._instancia is not None:
            cls._instancia.cerrar_conexion()
            cls._instancia = None
