"""Punto de entrada de la aplicación Viajes Aventura."""

from __future__ import annotations

import logging
import os
import sys

from src.config import ConexionDB, crear_conexion_db
from src.views.menu_principal import MenuPrincipal

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename=os.path.join("logs", "sistema.log"),
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    encoding="utf-8",
)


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
    except Exception:
        logging.exception("Error inesperado en la aplicación")
        print(
            "\n[ERROR INESPERADO] Ocurrió un problema interno. "
            "Por favor, intente nuevamente."
        )
        return 1
    finally:
        if conexion_bd is not None:
            conexion_bd.desconectar()


if __name__ == "__main__":
    sys.exit(main())
