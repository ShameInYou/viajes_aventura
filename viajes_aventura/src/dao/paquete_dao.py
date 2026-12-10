"""DAO para la gestión transaccional de paquetes turísticos en MySQL."""

from __future__ import annotations

from typing import List, Optional

from src.config.conexion import ConexionBD
from src.models.paquete_turistico import PaqueteTuristico


class PaqueteTuristicoDAO:
    """Data Access Object para `paquetes_turisticos` y `paquete_destinos`.

    Gestiona inserciones compuestas dentro de transacciones explícitas para
    garantizar integridad referencial entre el paquete y sus destinos.
    """

    def __init__(self, conexion_bd: Optional[ConexionBD] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionBD = conexion_bd or ConexionBD()

    def crear(self, paquete: PaqueteTuristico) -> PaqueteTuristico:
        """Crea un paquete turístico y sus relaciones en `paquete_destinos`.

        # TODO: [Integrante 2 / Módulo Paquetes]
        # 1. Validar que `paquete.destinos` contenga al menos 1 destino con ID válido.
        # 2. Calcular `paquete.calcular_costo()` antes de insertar.
        # 3. Abrir transacción única con `self._bd.obtener_cursor(commit=True)`:
        #    a) INSERT INTO paquetes_turisticos
        #       (nombre, fecha_inicio, fecha_fin, cupos_disponibles, margen_agencia, costo_total)
        #       VALUES (%s, %s, %s, %s, %s, %s)
        #    b) Obtener `paquete.id = cursor.lastrowid`.
        #    c) Por cada destino (con `orden_visita` = 1, 2, ...):
        #       INSERT INTO paquete_destinos (paquete_id, destino_id, orden_visita)
        #       VALUES (%s, %s, %s)
        # 4. Ante cualquier error se ejecuta rollback automático y se propaga la excepción.

        Args:
            paquete: Entidad `PaqueteTuristico` con destinos asociados.

        Returns:
            PaqueteTuristico: Paquete persistido con su `id` autogenerado.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar PaqueteTuristicoDAO.crear()."
        )

    def listar_disponibles(self) -> List[PaqueteTuristico]:
        """Lista paquetes activos con cupos disponibles > 0 y fecha vigente.

        # TODO: [Integrante 2 / Módulo Paquetes]
        # 1. Ejecutar consulta SQL parametrizada/segura:
        #    SELECT id, nombre, fecha_inicio, fecha_fin, cupos_disponibles,
        #           margen_agencia, costo_total
        #    FROM paquetes_turisticos
        #    WHERE activo = TRUE AND cupos_disponibles > 0
        #    ORDER BY fecha_inicio ASC
        # 2. Para cada paquete, opcionalmente hidratar sus `destinos` mediante
        #    JOIN sobre `paquete_destinos` y `destinos`.
        # 3. Retornar lista de `PaqueteTuristico`.

        Returns:
            List[PaqueteTuristico]: Paquetes disponibles para reserva.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar PaqueteTuristicoDAO.listar_disponibles()."
        )

    def buscar_por_id(self, paquete_id: int) -> Optional[PaqueteTuristico]:
        """Busca un paquete turístico por su ID incluyendo sus destinos asociados.

        # TODO: [Integrante 2 / Módulo Paquetes]
        # 1. Consultar `paquetes_turisticos` WHERE id = %s.
        # 2. Si existe, consultar los destinos asociados mediante:
        #    SELECT d.id, d.nombre, d.descripcion, d.ubicacion, d.costo_base, d.activo
        #    FROM destinos d
        #    INNER JOIN paquete_destinos pd ON pd.destino_id = d.id
        #    WHERE pd.paquete_id = %s
        #    ORDER BY pd.orden_visita ASC
        # 3. Construir y retornar `PaqueteTuristico` o `None` si no existe.

        Args:
            paquete_id: Identificador único del paquete.

        Returns:
            Optional[PaqueteTuristico]: Instancia encontrada o `None`.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar PaqueteTuristicoDAO.buscar_por_id()."
        )

    def actualizar_cupos(self, paquete_id: int, nuevos_cupos: int) -> bool:
        """Actualiza manualmente la cantidad de cupos disponibles de un paquete.

        # TODO: [Integrante 2 / Módulo Paquetes]
        # 1. Validar que `nuevos_cupos >= 0`.
        # 2. Ejecutar SQL parametrizado con `commit=True`:
        #    UPDATE paquetes_turisticos
        #    SET cupos_disponibles = %s
        #    WHERE id = %s
        # 3. Retornar `cursor.rowcount > 0`.

        Args:
            paquete_id: ID del paquete a actualizar.
            nuevos_cupos: Nueva cantidad de cupos disponibles (>= 0).

        Returns:
            bool: True si se actualizó correctamente.
        """
        raise NotImplementedError(
            "TODO: [Integrante 2 / Módulo Paquetes] Implementar PaqueteTuristicoDAO.actualizar_cupos()."
        )
