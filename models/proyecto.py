"""Modelo de dominio que representa un Proyecto Academico."""

 

from dataclasses import dataclass

from datetime import datetime

from typing import Optional

 

 

@dataclass

class Proyecto:

    """Entidad Proyecto alineada con la tabla 'proyectos' en MySQL."""

 

    nombre: str

    descripcion: str

    id: Optional[int] = None

    creado_en: Optional[datetime] = None

    total_tareas: int = 0
