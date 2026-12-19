"""DAO encargado exclusivamente de las operaciones SQL sobre la tabla 'tareas'."""

 

from datetime import date, datetime

from typing import Dict, List, Optional

import pymysql

from config.database import DatabaseConfig

from exceptions.custom_exceptions import DataAccessError

from models.tarea import Tarea

 

 

class TareaDAO:

    """Implementa el patron Data Access Object para la entidad Tarea."""

 

    @staticmethod

    def _formatear_fecha(valor_fecha) -> Optional[str]:

        """Convierte objetos date/datetime de MySQL a cadena ISO AAAA-MM-DD."""

        if valor_fecha is None:

            return None

        if isinstance(valor_fecha, (date, datetime)):

            return valor_fecha.strftime("%Y-%m-%d")

        return str(valor_fecha)

 

    def _mapear_fila(self, fila: dict) -> Tarea:

        """Transforma un diccionario de cursor MySQL en una instancia de Tarea."""

        return Tarea(

            id=fila["id"],

           proyecto_id=fila["proyecto_id"],

            titulo=fila["titulo"],

           responsable=fila["responsable"],

           prioridad=fila["prioridad"],

            estado=fila["estado"],

           fecha_limite=self._formatear_fecha(fila.get("fecha_limite")),

           creado_en=fila.get("creado_en"),

           proyecto_nombre=fila.get("proyecto_nombre", ""),

        )

 

    def obtener_todas(

        self,

        filtro_estado: str = "",

        filtro_proyecto: Optional[int] = None,

        busqueda: str = "",

    ) -> List[Tarea]:

        """Consulta tareas aplicando filtros opcionales de estado, proyecto y texto."""

        sql = """

            SELECT

                t.id,

                t.proyecto_id,

                t.titulo,

                t.responsable,

                t.prioridad,

                t.estado,

                t.fecha_limite,

                t.creado_en,

                p.nombre AS proyecto_nombre

            FROM tareas t

            INNER JOIN proyectos p ON t.proyecto_id = p.id

            WHERE 1 = 1

        """

        parametros = []

 

        if filtro_estado:

            sql += " AND t.estado = %s"

            parametros.append(filtro_estado)

 

        if filtro_proyecto is not None:

            sql += " AND t.proyecto_id = %s"

            parametros.append(filtro_proyecto)

 

        if busqueda:

            sql += " AND (t.titulo LIKE %s OR t.responsable LIKE %s)"

            patron = f"%{busqueda}%"

            parametros.extend([patron, patron])

 

        sql += " ORDER BY FIELD(t.prioridad, 'Alta', 'Media', 'Baja'), t.id DESC"

 

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, tuple(parametros))

                filas = cursor.fetchall()

                return [self._mapear_fila(fila) for fila in filas]

        except pymysql.MySQLError as error:

            raise DataAccessError(f"Error al listar tareas: {error}") from error

        finally:

            conn.close()

 

    def obtener_por_id(self, tarea_id: int) -> Optional[Tarea]:

        """Obtiene una tarea especifica junto con el nombre de su proyecto."""

        sql = """

            SELECT

                t.id,

                t.proyecto_id,

                t.titulo,

                t.responsable,

                t.prioridad,

               t.estado,

                t.fecha_limite,

                t.creado_en,

                p.nombre AS proyecto_nombre

            FROM tareas t

            INNER JOIN proyectos p ON t.proyecto_id = p.id

            WHERE t.id = %s

        """

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (tarea_id,))

                fila = cursor.fetchone()

                return self._mapear_fila(fila) if fila else None

        except pymysql.MySQLError as error:

            raise DataAccessError(f"Error al obtener tarea {tarea_id}: {error}") from error

        finally:

            conn.close()

 

    def crear(self, tarea: Tarea) -> int:

        """Inserta una nueva tarea en MySQL y retorna su ID generado."""

        sql = """

            INSERT INTO tareas (proyecto_id, titulo, responsable, prioridad, estado, fecha_limite)

           VALUES (%s, %s, %s, %s, %s, %s)

        """

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(

                    sql,

                    (

                        tarea.proyecto_id,

                        tarea.titulo,

                        tarea.responsable,

                        tarea.prioridad,

                        tarea.estado,

                        tarea.fecha_limite,

                    ),

                )

                nuevo_id = cursor.lastrowid

            conn.commit()

            return nuevo_id

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(f"Error al crear tarea: {error}") from error

        finally:

            conn.close()

 

    def actualizar(self, tarea: Tarea) -> bool:

        """Actualiza todos los campos editables de una tarea existente."""

        sql = """

            UPDATE tareas

            SET proyecto_id = %s,

                titulo = %s,

                responsable = %s,

                prioridad = %s,

                estado = %s,

                fecha_limite = %s

            WHERE id = %s

        """

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(

                    sql,

                    (

                        tarea.proyecto_id,

                        tarea.titulo,

                        tarea.responsable,

                        tarea.prioridad,

                        tarea.estado,

                        tarea.fecha_limite,

                        tarea.id,

                    ),

                )

                actualizado = cursor.rowcount > 0

            conn.commit()

            return actualizado

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(f"Error al actualizar tarea {tarea.id}: {error}") from error

        finally:

            conn.close()

 

    def cambiar_estado(self, tarea_id: int, nuevo_estado: str) -> bool:

        """Actualiza unicamente el estado de una tarea."""

        sql = "UPDATE tareas SET estado = %s WHERE id = %s"

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (nuevo_estado, tarea_id))

                actualizado = cursor.rowcount > 0

            conn.commit()

            return actualizado

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(

                f"Error al cambiar estado de tarea {tarea_id}: {error}"

            ) from error

        finally:

            conn.close()

 

    def eliminar(self, tarea_id: int) -> bool:

        """Elimina una tarea por su identificador primario."""

        sql = "DELETE FROM tareas WHERE id = %s"

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (tarea_id,))

                eliminado = cursor.rowcount > 0

            conn.commit()

            return eliminado

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(f"Error al eliminar tarea {tarea_id}: {error}") from error

        finally:

            conn.close()

 

    def obtener_resumen_estados(self) -> Dict[str, int]:

        """Retorna el conteo de tareas agrupado por cada estado."""

        sql = "SELECT estado, COUNT(*) AS total FROM tareas GROUP BY estado"

        resumen = {"Pendiente": 0, "En Progreso": 0, "Completada": 0, "Total": 0}

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql)

                for fila in cursor.fetchall():

                    estado = fila["estado"]

                    cantidad = int(fila["total"])

                    resumen[estado] = cantidad

                    resumen["Total"] += cantidad

            return resumen

        except pymysql.MySQLError as error:

            raise DataAccessError(f"Error al calcular metricas de tareas: {error}") from error

        finally:

            conn.close()
