"""Punto de entrada de la aplicación Viajes Aventura."""

from __future__ import annotations

import sys

from src.config import ConexionDB, crear_conexion_db
from src.views.menu_principal import MenuPrincipal


def main() -> int:
    """Inicializa la configuración segura y lanza la interfaz de consola.

    Returns:
        int: Código de salida del proceso (0 éxito, 1 error controlado).
    """
    conexion_bd: ConexionDB | None = None
    try:
        conexion_bd = crear_conexion_db()
        menu = MenuPrincipal()
        menu.mostrar()
        return 0
    except KeyboardInterrupt:
        print("\nOperación cancelada por el usuario.")
        return 0
    except (EnvironmentError, ConnectionError) as exc:
        print(f"\n[ERROR DE CONFIGURACIÓN/BD] {exc}")
        return 1
    except NotImplementedError as exc:
        print(f"\n[MÓDULO PENDIENTE] {exc}")
        return 1
    except Exception as exc:
        # TODO: [Módulo Core/BD] Registrar detalle técnico en archivo de log
        # seguro sin exponer stacktraces ni credenciales al usuario final.
        print(f"\n[ERROR INESPERADO] Ocurrió un problema en la aplicación: {exc}")
        return 1
    finally:
        if conexion_bd is not None:
            conexion_bd.desconectar()


if __name__ == "__main__":
    sys.exit(main())
