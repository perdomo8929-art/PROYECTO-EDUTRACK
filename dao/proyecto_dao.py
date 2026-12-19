"""DAO encargado exclusivamente de las operaciones SQL sobre la tabla 'proyectos'."""

 

from typing import List, Optional

import pymysql

from config.database import DatabaseConfig

from exceptions.custom_exceptions import DataAccessError

from models.proyecto import Proyecto

 

 

class ProyectoDAO:

    """Implementa el patron Data Access Object para la entidad Proyecto."""

 

    def obtener_todos(self) -> List[Proyecto]:

        """Retorna todos los proyectos junto con el conteo de sus tareas asociadas."""

        sql = """

            SELECT

                p.id,

                p.nombre,

                p.descripcion,

                p.creado_en,

                COUNT(t.id) AS total_tareas

            FROM proyectos p

            LEFT JOIN tareas t ON p.id = t.proyecto_id

            GROUP BY p.id, p.nombre, p.descripcion, p.creado_en

            ORDER BY p.id DESC

        """

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql)

                filas = cursor.fetchall()

                return [

                    Proyecto(

                       id=fila["id"],

                       nombre=fila["nombre"],

                       descripcion=fila["descripcion"],

                       creado_en=fila["creado_en"],

                       total_tareas=int(fila["total_tareas"]),

                    )

                    for fila in filas

                ]

        except pymysql.MySQLError as error:

            raise DataAccessError(f"Error al listar proyectos: {error}") from error

        finally:

            conn.close()

 

    def obtener_por_id(self, proyecto_id: int) -> Optional[Proyecto]:

        """Busca un proyecto por su identificador primario."""

        sql = "SELECT id, nombre, descripcion, creado_en FROM proyectos WHERE id = %s"

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (proyecto_id,))

                fila = cursor.fetchone()

                if not fila:

                    return None

                return Proyecto(

                    id=fila["id"],

                   nombre=fila["nombre"],

                   descripcion=fila["descripcion"],

                   creado_en=fila["creado_en"],

                )

        except pymysql.MySQLError as error:

            raise DataAccessError(

                f"Error al consultar proyecto {proyecto_id}: {error}"

            ) from error

        finally:

            conn.close()

 

    def crear(self, proyecto: Proyecto) -> int:

        """Inserta un nuevo proyecto y retorna el ID autogenerado."""

        sql = "INSERT INTO proyectos (nombre, descripcion) VALUES (%s, %s)"

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (proyecto.nombre, proyecto.descripcion))

                nuevo_id = cursor.lastrowid

            conn.commit()

            return nuevo_id

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(f"Error al crear proyecto: {error}") from error

        finally:

            conn.close()

 

    def eliminar(self, proyecto_id: int) -> bool:

        """Elimina un proyecto por ID (elimina en cascada sus tareas asociadas)."""

        sql = "DELETE FROM proyectos WHERE id = %s"

        conn = DatabaseConfig.get_connection()

        try:

            with conn.cursor() as cursor:

                cursor.execute(sql, (proyecto_id,))

                eliminado = cursor.rowcount > 0

            conn.commit()

            return eliminado

        except pymysql.MySQLError as error:

            conn.rollback()

            raise DataAccessError(

                f"Error al eliminar proyecto {proyecto_id}: {error}"

            ) from error

        finally:

            conn.close()
