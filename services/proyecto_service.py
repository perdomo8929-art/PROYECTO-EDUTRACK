"""Capa de negocio para validar y coordinar operaciones sobre Proyectos."""

 

from typing import List

from dao.proyecto_dao import ProyectoDAO

from exceptions.custom_exceptions import EntityNotFoundError, ValidationError

from models.proyecto import Proyecto

 

 

class ProyectoService:

    """Aplica reglas de negocio antes de delegar la persistencia al ProyectoDAO."""

 

    def __init__(self) -> None:

        self.proyecto_dao = ProyectoDAO()

 

    def listar_proyectos(self) -> List[Proyecto]:

        """Obtiene todos los proyectos registrados."""

        return self.proyecto_dao.obtener_todos()

 

    def crear_proyecto(self, nombre: str, descripcion: str) -> int:

        """Valida los datos de entrada y registra un nuevo proyecto."""

        nombre_limpio = nombre.strip()

        descripcion_limpia = descripcion.strip()

 

        if len(nombre_limpio) < 3 or len(nombre_limpio) > 100:

            raise ValidationError(

                "El nombre del proyecto debe tener entre 3 y 100 caracteres."

            )

 

        if len(descripcion_limpia) < 5 or len(descripcion_limpia) > 255:

            raise ValidationError(

                "La descripcion del proyecto debe tener entre 5 y 255 caracteres."

            )

 

        nuevo_proyecto = Proyecto(nombre=nombre_limpio, descripcion=descripcion_limpia)

        return self.proyecto_dao.crear(nuevo_proyecto)

 

    def eliminar_proyecto(self, proyecto_id: int) -> None:

        """Verifica la existencia del proyecto y lo elimina junto con sus tareas."""

        eliminado = self.proyecto_dao.eliminar(proyecto_id)

        if not eliminado:

            raise EntityNotFoundError(

                f"No se encontro el proyecto con ID {proyecto_id} para eliminar."

            )
