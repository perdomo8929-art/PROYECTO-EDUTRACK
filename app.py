"""Capa de Presentacion (Controlador Flask) de EduTrack."""

 

from flask import Flask, flash, redirect, render_template, request, url_for

from markupsafe import escape

from config.database import SECRET_KEY

from exceptions.custom_exceptions import (

    AppBaseError,

    DataAccessError,

    DatabaseConnectionError,

    EntityNotFoundError,

    ValidationError,

)

from services.proyecto_service import ProyectoService

from services.tarea_service import TareaService

 

app = Flask(__name__)

app.secret_key = SECRET_KEY

 

proyecto_service = ProyectoService()

tarea_service = TareaService()

 

 

@app.route("/")

def index():

    """Renderiza el panel principal con metricas, proyectos y tareas filtradas."""

    filtro_estado = request.args.get("estado", "").strip()

    busqueda = request.args.get("q", "").strip()

    proyecto_param = request.args.get("proyecto_id", "").strip()

    filtro_proyecto = (

        int(proyecto_param)

        if proyecto_param.isascii() and proyecto_param.isdigit()

        else None

    )

 

    proyectos = proyecto_service.listar_proyectos()

    tareas = tarea_service.listar_tareas(

        filtro_estado=filtro_estado,

        filtro_proyecto=filtro_proyecto,

        busqueda=busqueda,

    )

    metricas = tarea_service.obtener_metricas()

 

    return render_template(

        "index.html",

        proyectos=proyectos,

        tareas=tareas,

        metricas=metricas,

        filtro_estado=filtro_estado,

        filtro_proyecto=filtro_proyecto,

        busqueda=busqueda,

    )

 

 

@app.route("/proyectos/crear", methods=["POST"])

def crear_proyecto():

    """Procesa el formulario de creacion de un nuevo proyecto."""

    nombre = request.form.get("nombre", "")

    descripcion = request.form.get("descripcion", "")

    try:

       proyecto_service.crear_proyecto(nombre=nombre, descripcion=descripcion)

        flash("Proyecto creado correctamente en MySQL.", "success")

    except AppBaseError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))

 

 

@app.route("/proyectos/<int:proyecto_id>/eliminar", methods=["POST"])

def eliminar_proyecto(proyecto_id: int):

    """Elimina un proyecto y todas sus tareas asociadas en cascada."""

    try:

       proyecto_service.eliminar_proyecto(proyecto_id)

        flash("Proyecto y sus tareas asociadas eliminados correctamente.", "success")

    except AppBaseError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))

 

 

@app.route("/tareas/crear", methods=["POST"])

def crear_tarea():

    """Procesa el registro de una nueva tarea asociada a un proyecto."""

    proyecto_raw = request.form.get("proyecto_id", "").strip()

    if not (proyecto_raw.isascii() and proyecto_raw.isdigit()):

        flash("Debes seleccionar un proyecto valido.", "error")

        return redirect(url_for("index"))

 

    try:

        tarea_service.crear_tarea(

            proyecto_id=int(proyecto_raw),

           titulo=request.form.get("titulo", ""),

           responsable=request.form.get("responsable", ""),

           prioridad=request.form.get("prioridad", "Media"),

           estado=request.form.get("estado", "Pendiente"),

           fecha_limite=request.form.get("fecha_limite", ""),

        )

        flash("Tarea registrada exitosamente.", "success")

    except AppBaseError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))

 

 

@app.route("/tareas/<int:tarea_id>/editar", methods=["GET", "POST"])

def editar_tarea(tarea_id: int):

    """Muestra el formulario de edicion (GET) y guarda los cambios (POST)."""

    try:

        tarea = tarea_service.obtener_tarea(tarea_id)

        proyectos = proyecto_service.listar_proyectos()

    except EntityNotFoundError as error:

        flash(str(error), "error")

        return redirect(url_for("index"))

 

    if request.method == "POST":

        proyecto_raw = request.form.get("proyecto_id", "").strip()

        if not (proyecto_raw.isascii() and proyecto_raw.isdigit()):

            flash("Debes seleccionar un proyecto valido.", "error")

            return render_template("editar_tarea.html", tarea=tarea, proyectos=proyectos)

 

        try:

            tarea_service.actualizar_tarea(

                tarea_id=tarea_id,

                proyecto_id=int(proyecto_raw),

               titulo=request.form.get("titulo", ""),

               responsable=request.form.get("responsable", ""),

                prioridad=request.form.get("prioridad", "Media"),

               estado=request.form.get("estado", "Pendiente"),

               fecha_limite=request.form.get("fecha_limite", ""),

            )

            flash("Tarea actualizada correctamente.", "success")

            return redirect(url_for("index"))

        except ValidationError as error:

            flash(str(error), "error")

        except AppBaseError as error:

            flash(str(error), "error")

            return redirect(url_for("index"))

 

    return render_template("editar_tarea.html", tarea=tarea, proyectos=proyectos)

 

 

@app.route("/tareas/<int:tarea_id>/estado", methods=["POST"])

def cambiar_estado_tarea(tarea_id: int):

    """Cambia el estado de una tarea directamente desde la tabla."""

    nuevo_estado = request.form.get("nuevo_estado", "").strip()

    try:

       tarea_service.cambiar_estado_tarea(tarea_id, nuevo_estado)

        flash(f"Estado actualizado a '{nuevo_estado}'.", "success")

    except AppBaseError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))

 

 

@app.route("/tareas/<int:tarea_id>/eliminar", methods=["POST"])

def eliminar_tarea(tarea_id: int):

    """Elimina una tarea especifica de la base de datos."""

    try:

        tarea_service.eliminar_tarea(tarea_id)

        flash("Tarea eliminada correctamente.", "success")

    except AppBaseError as error:

        flash(str(error), "error")

    return redirect(url_for("index"))

 

 

@app.errorhandler(DatabaseConnectionError)

def manejar_error_conexion(error):

    """Captura fallos de conexion SSL con Aiven y muestra diagnostico claro."""

    mensaje_seguro = escape(str(error))

    return (

        f"<h1>Error de Conexion con MySQL (Aiven)</h1><p>{mensaje_seguro}</p>"

        "<p>Verifica las credenciales en config/database.py y la existencia de "

        "aiven-ca.pem en la raiz.</p>",

        500,

    )

 

 

@app.errorhandler(DataAccessError)

def manejar_error_sql(error):

    """Captura errores de ejecucion SQL en la capa DAO."""

    mensaje_seguro = escape(str(error))

    return (

        f"<h1>Error de Persistencia SQL</h1><p>{mensaje_seguro}</p>"

        "<p>Verifica mediante LibreDB que las tablas 'proyectos' y 'tareas' "

        "existan en Aiven.</p>",

        500,

    )

 

 

if __name__ == "__main__":

    app.run(debug=False)
