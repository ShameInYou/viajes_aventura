"""DAO para la gestión transaccional de paquetes turísticos en MySQL."""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

import pymysql
from pymysql.connections import Connection
from pymysql.cursors import DictCursor

from src.config import ConexionDB, crear_conexion_db
from src.models.destino import Destino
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

    def _obtener_conexion(self) -> Connection:
        """Obtiene una conexión activa a MySQL o lanza ConnectionError."""
        conexion = self._bd.conectar()
        if conexion is None:
            raise ConnectionError(
                "No se pudo establecer la conexión con la base de datos MySQL."
            )
        return conexion

    @staticmethod
    def _validar_id(paquete_id: int) -> int:
        """Valida que el identificador de paquete sea un entero positivo."""
        if (
            isinstance(paquete_id, bool)
            or not isinstance(paquete_id, int)
            or paquete_id <= 0
        ):
            raise ValueError("El 'paquete_id' debe ser un entero positivo.")
        return paquete_id

    @staticmethod
    def _cargar_destinos_de_paquete(
        cursor: DictCursor, paquete_id: int
    ) -> List[Destino]:
        """Consulta y mapea los destinos asociados a un paquete según `orden_visita`."""
        sql_destinos = """
            SELECT d.id, d.nombre, d.descripcion, d.ubicacion, d.costo_base, d.activo
            FROM destinos d
            INNER JOIN paquete_destinos pd ON pd.destino_id = d.id
            WHERE pd.paquete_id = %s
            ORDER BY pd.orden_visita ASC
        """
        cursor.execute(sql_destinos, (paquete_id,))
        filas_destinos = cursor.fetchall()
        return [
            Destino(
                id_destino=int(d_fila["id"]),
                nombre=d_fila["nombre"],
                descripcion=d_fila["descripcion"],
                ubicacion=d_fila["ubicacion"],
                costo_base=d_fila["costo_base"],
                activo=bool(d_fila["activo"]),
            )
            for d_fila in filas_destinos
        ]

    @staticmethod
    def _mapear_paquete(
        fila: Dict[str, Any], destinos: List[Destino]
    ) -> PaqueteTuristico:
        """Construye una instancia de `PaqueteTuristico` a partir de `DictCursor`."""
        return PaqueteTuristico(
            id_paquete=int(fila["id"]),
            nombre=fila["nombre"],
            fecha_inicio=fila["fecha_inicio"],
            fecha_fin=fila["fecha_fin"],
            cupos_disponibles=int(fila["cupos_disponibles"]),
            margen_agencia=fila["margen_agencia"],
            costo_total=fila["costo_total"],
            destinos=destinos,
        )

    def crear(self, paquete: PaqueteTuristico) -> PaqueteTuristico:
        """Crea un paquete turístico y sus relaciones en `paquete_destinos`.

        Args:
            paquete: Entidad `PaqueteTuristico` con destinos asociados.

        Returns:
            PaqueteTuristico: Paquete persistido con su `id` autogenerado.

        Raises:
            TypeError: Si `paquete` no es instancia de `PaqueteTuristico`.
            ValueError: Si no tiene destinos válidos/activos o el nombre ya existe.
            ConnectionError: Si falla la conexión con MySQL.
        """
        if not isinstance(paquete, PaqueteTuristico):
            raise TypeError("Se esperaba una instancia válida de PaqueteTuristico.")

        destinos = paquete.destinos
        if not destinos:
            raise ValueError(
                "El paquete turístico debe incluir al menos un destino asociado."
            )

        ids_vistos = set()
        for destino in destinos:
            if (
                destino.id is None
                or isinstance(destino.id, bool)
                or not isinstance(destino.id, int)
                or destino.id <= 0
            ):
                raise ValueError(
                    f"El destino '{destino.nombre}' debe tener un ID válido en base de datos."
                )
            if not destino.activo:
                raise ValueError(
                    f"El destino '{destino.nombre}' no se encuentra activo."
                )
            if destino.id in ids_vistos:
                raise ValueError(
                    f"El destino '{destino.nombre}' (ID {destino.id}) está duplicado en el paquete."
                )
            ids_vistos.add(destino.id)

        paquete.calcular_costo()
        conexion = self._obtener_conexion()
        id_anterior = paquete.id

        sql_paquete = """
            INSERT INTO paquetes_turisticos
                (nombre, fecha_inicio, fecha_fin, cupos_disponibles, margen_agencia, costo_total)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        sql_relacion = """
            INSERT INTO paquete_destinos (paquete_id, destino_id, orden_visita)
            VALUES (%s, %s, %s)
        """

        conexion.begin()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    sql_paquete,
                    (
                        paquete.nombre,
                        paquete.fecha_inicio,
                        paquete.fecha_fin,
                        paquete.cupos_disponibles,
                        paquete.margen_agencia,
                        paquete.costo_total,
                    ),
                )
                nuevo_id = int(cursor.lastrowid)

                for orden, destino in enumerate(destinos, start=1):
                    cursor.execute(
                        sql_relacion,
                        (nuevo_id, destino.id, orden),
                    )

            conexion.commit()
            paquete.id = nuevo_id
            return paquete
        except pymysql.IntegrityError as exc:
            conexion.rollback()
            paquete.id = id_anterior
            codigo_error = exc.args[0] if exc.args else None
            if codigo_error == 1062:
                raise ValueError(
                    f"Ya existe un paquete turístico registrado con el nombre '{paquete.nombre}'."
                ) from exc
            raise ValueError(
                "No se pudo registrar el paquete: uno o más destinos asociados no existen."
            ) from exc
        except Exception:
            conexion.rollback()
            paquete.id = id_anterior
            raise

    def listar_disponibles(self) -> List[PaqueteTuristico]:
        """Lista paquetes activos con cupos disponibles > 0 y fecha vigente.

        Returns:
            List[PaqueteTuristico]: Paquetes disponibles para reserva con sus destinos.
        """
        conexion = self._obtener_conexion()
        sql_paquetes = """
            SELECT id, nombre, fecha_inicio, fecha_fin, cupos_disponibles,
                   margen_agencia, costo_total
            FROM paquetes_turisticos
            WHERE activo = %s
              AND cupos_disponibles > %s
              AND fecha_fin >= %s
            ORDER BY fecha_inicio ASC
        """

        paquetes: List[PaqueteTuristico] = []
        with conexion.cursor() as cursor:
            cursor.execute(sql_paquetes, (True, 0, date.today()))
            filas = cursor.fetchall()

            for fila in filas:
                paquete_id = int(fila["id"])
                destinos = self._cargar_destinos_de_paquete(cursor, paquete_id)
                paquetes.append(self._mapear_paquete(fila, destinos))

        return paquetes

    def buscar_por_id(self, paquete_id: int) -> Optional[PaqueteTuristico]:
        """Busca un paquete turístico por su ID incluyendo sus destinos asociados.

        Args:
            paquete_id: Identificador único del paquete.

        Returns:
            Optional[PaqueteTuristico]: Instancia encontrada o `None`.
        """
        id_valido = self._validar_id(paquete_id)
        conexion = self._obtener_conexion()
        sql_paquete = """
            SELECT id, nombre, fecha_inicio, fecha_fin, cupos_disponibles,
                   margen_agencia, costo_total
            FROM paquetes_turisticos
            WHERE id = %s
            LIMIT 1
        """

        with conexion.cursor() as cursor:
            cursor.execute(sql_paquete, (id_valido,))
            fila = cursor.fetchone()
            if fila is None:
                return None

            destinos = self._cargar_destinos_de_paquete(cursor, id_valido)
            return self._mapear_paquete(fila, destinos)

    def actualizar_cupos(self, paquete_id: int, nuevos_cupos: int) -> bool:
        """Actualiza manualmente la cantidad de cupos disponibles de un paquete.

        Args:
            paquete_id: ID del paquete a actualizar.
            nuevos_cupos: Nueva cantidad de cupos disponibles (>= 0).

        Returns:
            bool: True si se actualizó correctamente.

        Raises:
            ValueError: Si `paquete_id <= 0` o `nuevos_cupos < 0`.
        """
        id_valido = self._validar_id(paquete_id)
        if (
            isinstance(nuevos_cupos, bool)
            or not isinstance(nuevos_cupos, int)
            or nuevos_cupos < 0
        ):
            raise ValueError(
                "La cantidad de 'nuevos_cupos' debe ser un entero mayor o igual a cero."
            )

        conexion = self._obtener_conexion()
        sql = """
            UPDATE paquetes_turisticos
            SET cupos_disponibles = %s
            WHERE id = %s
        """

        with conexion.cursor() as cursor:
            cursor.execute(sql, (nuevos_cupos, id_valido))
            actualizado = cursor.rowcount > 0
        conexion.commit()
        return actualizado
