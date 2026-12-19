"""Excepciones personalizadas para separar errores de negocio e infraestructura."""

 

 

class AppBaseError(Exception):

    """Clase base para todas las excepciones controladas del sistema."""

 

 

class ValidationError(AppBaseError):

    """Se lanza cuando los datos ingresados incumplen una regla de negocio."""

 

 

class EntityNotFoundError(AppBaseError):

    """Se lanza cuando el registro consultado o editado no existe en MySQL."""

 

 

class DatabaseConnectionError(AppBaseError):

    """Se lanza cuando falla la conexion SSL hacia el servidor MySQL en Aiven."""

 

 

class DataAccessError(AppBaseError):

    """Se lanza cuando ocurre un error SQL durante una operacion del DAO."""
