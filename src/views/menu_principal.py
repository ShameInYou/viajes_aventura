"""Vista de menú principal: inicio de sesión, registro y enrutamiento por rol."""

from __future__ import annotations

from getpass import getpass
from typing import Optional

import pymysql

from src.dao.usuario_dao import UsuarioDAO
from src.models.usuario import Usuario
from src.security.seguridad import Seguridad
from src.security.validador import Validador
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
        """Despliega el bucle principal del sistema en consola."""
        while True:
            print("\n=== VIAJES AVENTURA - SISTEMA DE RESERVAS ===")
            print("1. Iniciar sesión")
            print("2. Registrarse como cliente")
            print("0. Salir")

            try:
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
            except ValueError as exc:
                print(f"\n[ERROR] {exc}")
            except ConnectionError as exc:
                print(f"\n[ERROR DE CONEXIÓN] {exc}")
            except pymysql.MySQLError:
                print(
                    "\n[ERROR DE BASE DE DATOS] No se pudo completar la operación en MySQL."
                )
            except NotImplementedError as exc:
                print(f"\n[MÓDULO PENDIENTE] {exc}")
            except EOFError:
                print("\nEntrada finalizada. Saliendo del sistema.")
                break
            except Exception:
                print(
                    "\n[ERROR INESPERADO] Ocurrió un problema al procesar la solicitud."
                )

    def iniciar_sesion(self) -> Optional[Usuario]:
        """Solicita credenciales, verifica hash bcrypt y retorna el usuario.

        Returns:
            Optional[Usuario]: Usuario autenticado o `None` si falla el acceso.
        """
        print("\n--- Iniciar Sesión ---")
        email_ingresado = input("Correo electrónico: ")
        password_plana = getpass("Contraseña: ")

        email = Validador.validar_email(email_ingresado)
        usuario = self._usuario_dao.buscar_por_email(email)

        if (
            usuario is None
            or not usuario.activo
            or not Seguridad.verificar_password(password_plana, usuario.password_hash)
        ):
            print("\n[ERROR] Credenciales inválidas o cuenta inactiva.")
            return None

        print(f"\n[OK] Bienvenido(a), {usuario.nombre}.")
        return usuario

    def registrar_cliente(self) -> Optional[Usuario]:
        """Registra un nuevo usuario con rol 'CLIENTE' desde consola.

        Returns:
            Optional[Usuario]: Usuario recién creado o `None` si se cancela/falla.
        """
        print("\n--- Registro de Nuevo Cliente ---")
        nombre_ingresado = input("Nombre completo: ")
        email_ingresado = input("Correo electrónico: ")
        password_plana = getpass("Contraseña (mínimo 8 caracteres): ")
        confirmacion = getpass("Confirmar contraseña: ")

        nombre = Validador.validar_texto_no_vacio(nombre_ingresado, "nombre")
        email = Validador.validar_email(email_ingresado)
        Validador.validar_texto_no_vacio(password_plana, "contraseña")

        if password_plana != confirmacion:
            raise ValueError("Las contraseñas no coinciden.")

        password_hash = Seguridad.generar_hash(password_plana)
        nuevo_usuario = Usuario(
            nombre=nombre,
            email=email,
            password_hash=password_hash,
            rol="CLIENTE",
            activo=True,
        )
        usuario_registrado = self._usuario_dao.registrar(nuevo_usuario)
        print(
            f"\n[OK] Registro exitoso. Ya puedes iniciar sesión con '{usuario_registrado.email}'."
        )
        return usuario_registrado

    def _enrutar_por_rol(self, usuario: Usuario) -> None:
        """Deriva la sesión al menú correspondiente según el rol del usuario."""
        if usuario.es_admin():
            MenuAdmin(usuario).mostrar()
        else:
            MenuCliente(usuario).mostrar()
