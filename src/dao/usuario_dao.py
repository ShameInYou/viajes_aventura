"""DAO para la gestión de persistencia de usuarios en MySQL."""

from __future__ import annotations

from typing import Optional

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

        # TODO: [Integrante 1 / Módulo Seguridad/Auth]
        # 1. Obtener conexión (`conexion = self._bd.conectar()`), verificar que
        #    no sea `None` y abrir cursor con `with conexion.cursor() as cursor:`.
        # 2. Ejecutar SQL parametrizado con `%s`:
        #    INSERT INTO usuarios (nombre, email, password_hash, rol, activo)
        #    VALUES (%s, %s, %s, %s, %s)
        # 3. Asignar `usuario.id = cursor.lastrowid` y retornar `usuario`
        #    (si se usa `conexion.begin()`, confirmar con `conexion.commit()`).
        # 4. Capturar `pymysql.IntegrityError` (email duplicado) y lanzar
        #    `ValueError("El correo ya se encuentra registrado.")`.

        Args:
            usuario: Entidad `Usuario` con `password_hash` generado por bcrypt.

        Returns:
            Usuario: Entidad persistida con su `id` autogenerado.
        """
        raise NotImplementedError(
            "TODO: [Integrante 1 / Módulo Seguridad/Auth] Implementar UsuarioDAO.registrar()."
        )

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        """Busca un usuario por su correo electrónico único.

        # TODO: [Integrante 1 / Módulo Seguridad/Auth]
        # 1. Validar/normalizar `email` con `Validador.validar_email(email)`.
        # 2. Obtener `conexion = self._bd.conectar()`, verificar que no sea `None`
        #    y abrir cursor con `with conexion.cursor() as cursor:`.
        # 3. Ejecutar SQL parametrizado con `%s`:
        #    SELECT id, nombre, email, password_hash, rol, activo
        #    FROM usuarios
        #    WHERE email = %s
        #    LIMIT 1
        # 4. Obtener `fila = cursor.fetchone()`. Si `fila` es None, retornar None;
        #    si existe, acceder a las columnas por nombre de clave gracias a
        #    `DictCursor` (ej. `fila["id"]`, `fila["nombre"]`, `fila["email"]`,
        #    `fila["password_hash"]`, `fila["rol"]`, `fila["activo"]`) para
        #    instanciar y retornar `Usuario(...)`.

        Args:
            email: Correo electrónico a buscar.

        Returns:
            Optional[Usuario]: Instancia de `Usuario` o `None` si no existe.
        """
        raise NotImplementedError(
            "TODO: [Integrante 1 / Módulo Seguridad/Auth] Implementar UsuarioDAO.buscar_por_email()."
        )
