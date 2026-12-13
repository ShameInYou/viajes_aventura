"""DAO para la gestión de persistencia de usuarios en MySQL."""

from __future__ import annotations

from typing import Optional

import pymysql

from src.config import ConexionDB, crear_conexion_db
from src.models.usuario import Usuario


class UsuarioDAO:
    """Data Access Object exclusivo para la tabla `usuarios` usando PyMySQL.

    Todas las consultas deben ejecutarse mediante `with conexion.cursor() as cursor:`,
    consultas parametrizadas con placeholders `%s` para prevenir inyección SQL,
    y acceso a columnas por nombre de clave (ej. `fila["id"]`) gracias a `DictCursor`.
    """

    def __init__(self, conexion_bd: Optional[ConexionDB] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionDB = conexion_bd or crear_conexion_db()

    def registrar(self, usuario: Usuario) -> Usuario:
        """Inserta un nuevo usuario en la base de datos.

        Args:
            usuario: Entidad `Usuario` con `password_hash` generado por bcrypt.

        Returns:
            Usuario: Entidad persistida con su `id` autogenerado.

        Raises:
            ValueError: Si la entidad no es válida o el correo ya está registrado.
            ConnectionError: Si no se pudo establecer conexión con MySQL.
        """
        if not isinstance(usuario, Usuario):
            raise ValueError("Se esperaba una instancia válida de Usuario.")

        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError("No se pudo establecer conexión con MySQL.")

        sql = """
            INSERT INTO usuarios (nombre, email, password_hash, rol, activo)
            VALUES (%s, %s, %s, %s, %s)
        """
        try:
            if hasattr(conexion, "begin"):
                conexion.begin()
            with conexion.cursor() as cursor:
                cursor.execute(
                    sql,
                    (
                        usuario.nombre,
                        usuario.email,
                        usuario.password_hash,
                        usuario.rol,
                        usuario.activo,
                    ),
                )
                usuario.id = cursor.lastrowid
            conexion.commit()
            return usuario
        except pymysql.IntegrityError as error:
            if getattr(conexion, "open", True):
                conexion.rollback()
            if error.args and error.args[0] == 1062:
                raise ValueError(
                    "El correo electrónico ya está registrado."
                ) from error
            raise
        except pymysql.MySQLError:
            if getattr(conexion, "open", True):
                conexion.rollback()
            raise
        finally:
            if getattr(conexion, "open", True):
                conexion.close()

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        """Busca un usuario por su correo electrónico único.

        Args:
            email: Correo electrónico a buscar.

        Returns:
            Optional[Usuario]: Instancia de `Usuario` o `None` si no existe.

        Raises:
            ValueError: Si el correo está vacío o no es texto válido.
            ConnectionError: Si no se pudo establecer conexión con MySQL.
        """
        if not isinstance(email, str) or not email.strip():
            raise ValueError("El correo electrónico no puede estar vacío.")
        email_normalizado = email.strip().lower()

        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError("No se pudo establecer conexión con MySQL.")

        sql = """
            SELECT id, nombre, email, password_hash, rol, activo
            FROM usuarios
            WHERE email = %s
            LIMIT 1
        """
        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, (email_normalizado,))
                fila = cursor.fetchone()

            if fila is None:
                return None

            return Usuario(
                nombre=fila["nombre"],
                email=fila["email"],
                password_hash=fila["password_hash"],
                rol=fila["rol"],
                activo=bool(fila["activo"]),
                id_usuario=fila["id"],
            )
        finally:
            if getattr(conexion, "open", True):
                conexion.close()
