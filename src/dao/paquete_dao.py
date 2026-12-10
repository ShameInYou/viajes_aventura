"""DAO para la gestión transaccional de paquetes turísticos en MySQL."""

from __future__ import annotations

from typing import List, Optional

from src.config import ConexionDB, crear_conexion_db
from src.models.paquete_turistico import PaqueteTuristico


class PaqueteTuristicoDAO:
    """Data Access Object para `paquetes_turisticos` y `paquete_destinos` con PyMySQL.

    Gestiona inserciones compuestas dentro de transacciones explícitas (`begin()`,
    `commit()` y `rollback()`) usando `with conexion.cursor() as cursor:`,
    consultas parametrizadas (`%s`) y acceso a columnas por nombre de clave
    (ej. `fila["id"]`) gracias a `DictCursor`.
    """

    def __init__(self, conexion_bd: Optional[ConexionDB] = None) -> None:
        """Inicializa el DAO inyectando el gestor de conexión a MySQL."""
        self._bd: ConexionDB = conexion_bd or crear_conexion_db()

    def crear(self, paquete: PaqueteTuristico) -> PaqueteTuristico:
        """Crea un paquete turístico y sus relaciones en `paquete_destinos`.

        # TODO: [Integrante 2 / Módulo Paquetes]
        # 1. Validar que `paquete.destinos` contenga al menos 1 destino con ID válido.
        # 2. Calcular `paquete.calcular_costo()` antes de insertar.
        # 3. Obtener `conexion = self._bd.conectar()`, verificar que no sea `None`,
        #    iniciar transacción con `conexion.begin()` y usar
        #    `with conexion.cursor() as cursor:` con consultas `%s`:
        #    a) INSERT INTO paquetes_turisticos
        #       (nombre, fecha_inicio, fecha_fin, cupos_disponibles, margen_agencia, costo_total)
        #       VALUES (%s, %s, %s, %s, %s, %s)
        #    b) Obtener `paquete.id = cursor.lastrowid`.
        #    c) Por cada destino (con `orden_visita` = 1, 2, ...):
        #       INSERT INTO paquete_destinos (paquete_id, destino_id, orden_visita)
        #       VALUES (%s, %s, %s)
        # 4. Ejecutar `conexion.commit()` al finalizar; ante cualquier error ejecutar
        #    `conexion.rollback()` y propagar la excepción.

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
        # 1. Obtener `conexion = self._bd.conectar()`, usar
        #    `with conexion.cursor() as cursor:` (`DictCursor`) y ejecutar
        #    consulta SQL (con placeholders `%s` para cualquier parámetro):
        #    SELECT id, nombre, fecha_inicio, fecha_fin, cupos_disponibles,
        #           margen_agencia, costo_total
        #    FROM paquetes_turisticos
        #    WHERE activo = TRUE AND cupos_disponibles > 0
        #    ORDER BY fecha_inicio ASC
        # 2. Leer cada fila de `cursor.fetchall()` accediendo por nombre de clave
        #    gracias a `DictCursor` (ej. `fila["id"]`, `fila["nombre"]`,
        #    `fila["fecha_inicio"]`, `fila["cupos_disponibles"]`) y, opcionalmente,
        #    hidratar sus `destinos` mediante JOIN parametrizado (`%s`) sobre
        #    `paquete_destinos` y `destinos`.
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
        # 1. Obtener `conexion = self._bd.conectar()`, usar
        #    `with conexion.cursor() as cursor:` y consultar `paquetes_turisticos`
        #    con consulta parametrizada (`WHERE id = %s`).
        # 2. Si `fila = cursor.fetchone()` existe, acceder a sus columnas por clave
        #    gracias a `DictCursor` (ej. `fila["id"]`, `fila["nombre"]`,
        #    `fila["margen_agencia"]`) y consultar los destinos asociados con `%s`:
        #    SELECT d.id, d.nombre, d.descripcion, d.ubicacion, d.costo_base, d.activo
        #    FROM destinos d
        #    INNER JOIN paquete_destinos pd ON pd.destino_id = d.id
        #    WHERE pd.paquete_id = %s
        #    ORDER BY pd.orden_visita ASC
        #    accediendo también a cada destino por clave (ej. `d_fila["id"]`).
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
        # 2. Obtener `conexion = self._bd.conectar()`, usar
        #    `with conexion.cursor() as cursor:` y ejecutar SQL parametrizado `%s`:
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
