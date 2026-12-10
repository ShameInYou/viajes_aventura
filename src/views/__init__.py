"""Paquete de interfaz de consola desacoplada de la capa SQL."""

from src.views.menu_admin import MenuAdmin
from src.views.menu_cliente import MenuCliente
from src.views.menu_principal import MenuPrincipal

__all__ = ["MenuPrincipal", "MenuAdmin", "MenuCliente"]
