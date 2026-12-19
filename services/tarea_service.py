"""Capa de negocio para validar y coordinar operaciones sobre Tareas."""

 

from datetime import datetime

from typing import Dict, List, Optional

from dao.proyecto_dao import ProyectoDAO

from dao.tarea_dao import TareaDAO

from exceptions.custom_exceptions import EntityNotFoundError, ValidationError

from models.tarea import Tarea

 

 

class TareaService:

    """Aplica reglas de validacion e integridad referencial antes de invocar el DAO."""

 

    PRIORIDADES_VALIDAS = {"Baja", "Media", "Alta"}

    ESTADOS_VALIDOS = {"Pendiente", "En Progreso", "Completada"}

 

    def __init__(self) -> None:

        self.tarea_dao = TareaDAO()

        self.proyecto_dao = ProyectoDAO()

 

    def listar_tareas(

        self,

        filtro_estado: str = "",

        filtro_proyecto: Optional[int] = None,

        busqueda: str = "",

    ) -> List[Tarea]:

        """Lista tareas filtradas validando parametros de consulta."""

        estado_valido = filtro_estado if filtro_estado in self.ESTADOS_VALIDOS else ""

        texto_busqueda = busqueda.strip()[:80]

        return self.tarea_dao.obtener_todas(

            filtro_estado=estado_valido,

           filtro_proyecto=filtro_proyecto,

            busqueda=texto_busqueda,

        )

 

    def obtener_tarea(self, tarea_id: int) -> Tarea:

        """Obtiene una tarea por ID o lanza EntityNotFoundError si no existe."""

        tarea = self.tarea_dao.obtener_por_id(tarea_id)

        if not tarea:

            raise EntityNotFoundError(f"La tarea con ID {tarea_id} no existe.")

        return tarea

 

    def obtener_metricas(self) -> Dict[str, int]:

        """Entrega el conteo de tareas por estado para el panel principal."""

        return self.tarea_dao.obtener_resumen_estados()

 

    def _validar_datos_tarea(

        self,

        proyecto_id: int,

        titulo: str,

        responsable: str,

        prioridad: str,

        estado: str,

        fecha_limite: str,

    ) -> tuple:

        """Valida y normaliza todos los atributos de una tarea."""

        if not self.proyecto_dao.obtener_por_id(proyecto_id):

            raise EntityNotFoundError(

                "El proyecto seleccionado no existe. Crea o selecciona un proyecto valido."

            )

 

        titulo_limpio = titulo.strip()

        if len(titulo_limpio) < 3 or len(titulo_limpio) > 120:

            raise ValidationError(

                "El titulo de la tarea debe tener entre 3 y 120 caracteres."

            )

 

        responsable_limpio = responsable.strip()

        if len(responsable_limpio) < 2 or len(responsable_limpio) > 80:

            raise ValidationError(

                "El nombre del responsable debe tener entre 2 y 80 caracteres."

            )

 

        if prioridad not in self.PRIORIDADES_VALIDAS:

            raise ValidationError("La prioridad seleccionada no es valida.")

 

        if estado not in self.ESTADOS_VALIDOS:

            raise ValidationError("El estado seleccionado no es valido.")

 

        fecha_normalizada = fecha_limite.strip() or None

        if fecha_normalizada is not None:

            try:

               datetime.strptime(fecha_normalizada, "%Y-%m-%d")

            except ValueError as error:

                raise ValidationError(

                    "La fecha limite debe tener el formato valido AAAA-MM-DD."

                ) from error

 

        return (

            titulo_limpio,

            responsable_limpio,

            prioridad,

            estado,

            fecha_normalizada,

        )

 

    def crear_tarea(

        self,

        proyecto_id: int,

        titulo: str,

        responsable: str,

        prioridad: str,

        estado: str,

        fecha_limite: str,

    ) -> int:

        """Valida reglas de negocio y registra una nueva tarea."""

        datos = self._validar_datos_tarea(

            proyecto_id, titulo, responsable, prioridad, estado, fecha_limite

        )

        nueva_tarea = Tarea(

            proyecto_id=proyecto_id,

            titulo=datos[0],

            responsable=datos[1],

            prioridad=datos[2],

            estado=datos[3],

            fecha_limite=datos[4],

        )

        return self.tarea_dao.crear(nueva_tarea)

 

    def actualizar_tarea(

        self,

        tarea_id: int,

        proyecto_id: int,

        titulo: str,

        responsable: str,

        prioridad: str,

        estado: str,

        fecha_limite: str,

    ) -> None:

        """Valida y actualiza una tarea existente."""

        self.obtener_tarea(tarea_id)

        datos = self._validar_datos_tarea(

            proyecto_id, titulo, responsable, prioridad, estado, fecha_limite

        )

        tarea_editada = Tarea(

            id=tarea_id,

            proyecto_id=proyecto_id,

            titulo=datos[0],

            responsable=datos[1],

            prioridad=datos[2],

            estado=datos[3],

            fecha_limite=datos[4],

        )

       self.tarea_dao.actualizar(tarea_editada)

 

    def cambiar_estado_tarea(self, tarea_id: int, nuevo_estado: str) -> None:

        """Cambia rapidamente el estado de una tarea existente."""

        if nuevo_estado not in self.ESTADOS_VALIDOS:

            raise ValidationError("El estado destino no es valido.")

        self.obtener_tarea(tarea_id)

        self.tarea_dao.cambiar_estado(tarea_id, nuevo_estado)

 

    def eliminar_tarea(self, tarea_id: int) -> None:

        """Elimina una tarea por su ID."""

        eliminado = self.tarea_dao.eliminar(tarea_id)

        if not eliminado:

            raise EntityNotFoundError(f"No se encontro la tarea con ID {tarea_id}.")
