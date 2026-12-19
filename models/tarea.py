"""Modelo de dominio que representa una Tarea o Entregable de un Proyecto."""

 

from dataclasses import dataclass

from datetime import datetime

from typing import Optional

 

 

@dataclass

class Tarea:

    """Entidad Tarea alineada con la tabla 'tareas' en MySQL."""

 

    proyecto_id: int

    titulo: str

    responsable: str

    prioridad: str = "Media"

    estado: str = "Pendiente"

    fecha_limite: Optional[str] = None

    id: Optional[int] = None

    creado_en: Optional[datetime] = None

    proyecto_nombre: str = ""
