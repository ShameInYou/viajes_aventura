"""Módulo de seguridad criptográfica para contraseñas con bcrypt."""

from __future__ import annotations

import bcrypt


class Seguridad:
    """Servicio de hashing y verificación segura de contraseñas con bcrypt.

    Prohíbe el almacenamiento en texto plano o el uso de algoritmos débiles
    (MD5/SHA). Todas las contraseñas se procesan con sal aleatoria por usuario.
    """

    _COST_FACTOR: int = 12

    @classmethod
    def generar_hash(cls, password: str) -> str:
        """Genera un hash bcrypt seguro a partir de una contraseña en texto plano.

        Args:
            password: Contraseña ingresada por el usuario (no vacía).

        Returns:
            str: Hash bcrypt codificado en UTF-8 listo para almacenar en MySQL.

        Raises:
            ValueError: Si la contraseña es nula, vacía, menor a 8 caracteres
                o supera el límite de 72 bytes de bcrypt.
        """
        if not isinstance(password, str) or not password.strip():
            raise ValueError("La contraseña no puede estar vacía.")
        if len(password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")

        password_bytes = password.encode("utf-8")
        if len(password_bytes) > 72:
            raise ValueError("La contraseña no puede superar los 72 bytes.")

        salt = bcrypt.gensalt(rounds=cls._COST_FACTOR)
        hash_bytes = bcrypt.hashpw(password_bytes, salt)
        return hash_bytes.decode("utf-8")

    @staticmethod
    def verificar_password(password: str, password_hash: str) -> bool:
        """Verifica si una contraseña coincide con su hash bcrypt almacenado.

        Args:
            password: Contraseña en texto plano a comprobar.
            password_hash: Hash bcrypt almacenado en la base de datos.

        Returns:
            bool: True si la contraseña coincide; False en cualquier otro caso.
        """
        if (
            not isinstance(password, str)
            or not isinstance(password_hash, str)
            or not password
            or not password_hash
        ):
            return False

        try:
            return bcrypt.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8"),
            )
        except (ValueError, TypeError):
            return False
