"""Vista de menú principal: inicio de sesión, registro y enrutamiento por rol."""

from __future__ import annotations

from typing import Optional

from src.dao.usuario_dao import UsuarioDAO
from src.models.usuario import Usuario
from src.views.menu_admin import MenuAdmin
from src.views.menu_cliente import MenuCliente


class MenuPrincipal:
    """Controlador de interfaz de consola para autenticación y enrutamiento.

    Desacoplado de SQL: delega persistencia en `UsuarioDAO`, hashing en
    `Seguridad` y validación de entradas en `Validador`.
    """

    def __init__(self, usuario_dao: Optional[UsuarioDAO] = None) -> None:
        """Inicializa el menú principal inyectando las dependencias DAO."""
        self._usuario_dao: UsuarioDAO = usuario_dao or UsuarioDAO()

    def mostrar(self) -> None:
        """Despliega el bucle principal del sistema en consola.

        # TODO: [Integrante 3 / Módulo UI] Completar la experiencia de menú
        # interactivo conectando `iniciar_sesion()` y `registrar_cliente()`,
        # validando errores de entrada sin filtrar trazas técnicas al usuario.
        """
        while True:
            print("\n=== VIAJES AVENTURA - SISTEMA DE RESERVAS ===")
            print("1. Iniciar sesión")
            print("2. Registrarse como cliente")
            print("0. Salir")

            opcion = input("Selecciona una opción: ").strip()
            if opcion == "1":
                usuario = self.iniciar_sesion()
                if usuario is not None:
                    self._enrutar_por_rol(usuario)
            elif opcion == "2":
                self.registrar_cliente()
            elif opcion == "0":
                print("Gracias por usar Viajes Aventura. ¡Hasta pronto!")
                break
            else:
                print("Opción inválida. Intenta nuevamente.")

    def iniciar_sesion(self) -> Optional[Usuario]:
        """Solicita credenciales, verifica hash bcrypt y retorna el usuario.

        # TODO: [Integrante 3 / Módulo UI]
        # 1. Solicitar email y contraseña (usar `getpass.getpass` si se desea ocultar).
        # 2. Validar email con `Validador.validar_email(email)`.
        # 3. Buscar usuario con `self._usuario_dao.buscar_por_email(email)`.
        # 4. Verificar contraseña con `Seguridad.verificar_password(...)` y que
        #    `usuario.activo` sea True.
        # 5. Mostrar mensaje genérico "Credenciales inválidas" ante fallos.

        Returns:
            Optional[Usuario]: Usuario autenticado o `None` si falla el acceso.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuPrincipal.iniciar_sesion()."
        )

    def registrar_cliente(self) -> Optional[Usuario]:
        """Registra un nuevo usuario con rol 'CLIENTE' desde consola.

        # TODO: [Integrante 3 / Módulo UI]
        # 1. Solicitar nombre, email y contraseña + confirmación.
        # 2. Validar entradas con `Validador` y generar hash con `Seguridad.generar_hash`.
        # 3. Instanciar `Usuario(..., rol="CLIENTE")` y persistir con
        #    `self._usuario_dao.registrar(usuario)`.

        Returns:
            Optional[Usuario]: Usuario recién creado o `None` si se cancela/falla.
        """
        raise NotImplementedError(
            "TODO: [Integrante 3 / Módulo UI] Implementar MenuPrincipal.registrar_cliente()."
        )

    def _enrutar_por_rol(self, usuario: Usuario) -> None:
        """Deriva la sesión al menú correspondiente según el rol del usuario."""
        if usuario.es_admin():
            MenuAdmin(usuario).mostrar()
        else:
            MenuCliente(usuario).mostrar()
