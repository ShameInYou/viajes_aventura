"""DAO para la gestión de persistencia de usuarios en MySQL."""

from __future__ import annotations

from typing import Optional

from src.config.conexion import ConexionBD
from src.models.usuario import Usuario


class UsuarioDAO:
    """Data Access Object exclusivo para la tabla `usuarios`.

    Todas las consultas deben ejecutarse mediante placeholders `%s` para
    prevenir inyección SQL.
    """

    def __init__(self, conexion_bd: Optional[ConexionBD] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionBD = conexion_bd or ConexionBD()

    def registrar(self, usuario: Usuario) -> Usuario:
        """Inserta un nuevo usuario en la base de datos.

        # TODO: [Integrante 1 / Módulo Seguridad/Auth]
        # 1. Usar `with self._bd.obtener_cursor(commit=True) as cursor:`
        # 2. Ejecutar SQL parametrizado:
        #    INSERT INTO usuarios (nombre, email, password_hash, rol, activo)
        #    VALUES (%s, %s, %s, %s, %s)
        # 3. Asignar `usuario.id = cursor.lastrowid` y retornar `usuario`.
        # 4. Capturar `mysql.connector.IntegrityError` (email duplicado) y
        #    lanzar `ValueError("El correo ya se encuentra registrado.")`.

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
        # 2. Ejecutar SQL parametrizado:
        #    SELECT id, nombre, email, password_hash, rol, activo
        #    FROM usuarios
        #    WHERE email = %s
        #    LIMIT 1
        # 3. Si `fila` es None, retornar None; si existe, instanciar y retornar
        #    el objeto `Usuario(...)`.

        Args:
            email: Correo electrónico a buscar.

        Returns:
            Optional[Usuario]: Instancia de `Usuario` o `None` si no existe.
        """
        raise NotImplementedError(
            "TODO: [Integrante 1 / Módulo Seguridad/Auth] Implementar UsuarioDAO.buscar_por_email()."
        )
