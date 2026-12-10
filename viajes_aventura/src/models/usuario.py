"""Entidad de dominio Usuario (sin dependencias SQL)."""

from __future__ import annotations

from typing import Optional

from src.security.validador import Validador


class Usuario:
    """Representa a un usuario del sistema (Administrador o Cliente).

    Aplica encapsulamiento estricto mediante atributos protegidos y propiedades.
    La contraseña se almacena únicamente como hash bcrypt (`_password_hash`).
    """

    ROLES_VALIDOS = ("ADMIN", "CLIENTE")

    def __init__(
        self,
        nombre: str,
        email: str,
        password_hash: str,
        rol: str = "CLIENTE",
        activo: bool = True,
        id_usuario: Optional[int] = None,
    ) -> None:
        """Inicializa una instancia de Usuario validando sus invariantes.

        Args:
            nombre: Nombre completo del usuario.
            email: Correo electrónico único validado.
            password_hash: Hash bcrypt de la contraseña (nunca texto plano).
            rol: Rol del usuario ('ADMIN' o 'CLIENTE').
            activo: Indica si la cuenta está habilitada.
            id_usuario: Identificador único en base de datos (None si es nuevo).
        """
        self._id: Optional[int] = id_usuario
        self._nombre: str = Validador.validar_texto_no_vacio(nombre, "nombre")
        self._email: str = Validador.validar_email(email)
        self._password_hash: str = Validador.validar_texto_no_vacio(
            password_hash, "password_hash"
        )
        self._rol: str = self._validar_rol(rol)
        self._activo: bool = bool(activo)

    @classmethod
    def _validar_rol(cls, rol: str) -> str:
        """Valida que el rol pertenezca al conjunto permitido."""
        rol_limpio = Validador.validar_texto_no_vacio(rol, "rol").upper()
        if rol_limpio not in cls.ROLES_VALIDOS:
            raise ValueError(
                f"Rol inválido '{rol}'. Valores permitidos: {cls.ROLES_VALIDOS}."
            )
        return rol_limpio

    @property
    def id(self) -> Optional[int]:
        """Retorna el identificador único del usuario."""
        return self._id

    @id.setter
    def id(self, valor: Optional[int]) -> None:
        """Asigna el identificador único del usuario."""
        self._id = valor

    @property
    def nombre(self) -> str:
        """Retorna el nombre completo del usuario."""
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Actualiza el nombre validando que no esté vacío."""
        self._nombre = Validador.validar_texto_no_vacio(valor, "nombre")

    @property
    def email(self) -> str:
        """Retorna el correo electrónico normalizado."""
        return self._email

    @email.setter
    def email(self, valor: str) -> None:
        """Actualiza el correo validando su formato."""
        self._email = Validador.validar_email(valor)

    @property
    def password_hash(self) -> str:
        """Retorna el hash bcrypt almacenado (nunca exponer en logs/UI)."""
        return self._password_hash

    @password_hash.setter
    def password_hash(self, valor: str) -> None:
        """Actualiza el hash bcrypt de la contraseña."""
        self._password_hash = Validador.validar_texto_no_vacio(
            valor, "password_hash"
        )

    @property
    def rol(self) -> str:
        """Retorna el rol del usuario ('ADMIN' o 'CLIENTE')."""
        return self._rol

    @rol.setter
    def rol(self, valor: str) -> None:
        """Actualiza el rol validando los valores permitidos."""
        self._rol = self._validar_rol(valor)

    @property
    def activo(self) -> bool:
        """Indica si el usuario se encuentra activo."""
        return self._activo

    @activo.setter
    def activo(self, valor: bool) -> None:
        """Habilita o deshabilita el estado activo del usuario."""
        self._activo = bool(valor)

    def es_admin(self) -> bool:
        """Determina si el usuario posee privilegios de administrador.

        # TODO: [Integrante 1 / Módulo Seguridad/Auth] Verificar si requiere
        # validar también `self._activo` según reglas de autorización de sesión.

        Returns:
            bool: True si el rol es 'ADMIN'; False en caso contrario.
        """
        return self._rol == "ADMIN"

    def __repr__(self) -> str:
        return (
            f"Usuario(id={self._id}, nombre={self._nombre!r}, "
            f"email={self._email!r}, rol={self._rol!r}, activo={self._activo})"
        )
