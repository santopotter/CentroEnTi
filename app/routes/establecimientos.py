from flask import Blueprint, render_template, g, current_app, request, redirect, url_for, flash,jsonify
from flask_login import login_required, current_user
from flask import session
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app

establecimientos_bp = Blueprint("establecimientos", __name__)

@establecimientos_bp.route("/")
@login_required
def listado_establecimientos():
    
    cursor = g.db.cursor()
    cursor.execute("SELECT id_establecimiento, nombre, direccion, comuna, representante FROM establecimiento LIMIT 20")
    estabs = cursor.fetchall()
    cursor.close()
    return render_template("establecimientos.html", establecimientos=estabs)

@establecimientos_bp.route("/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_establecimiento(id):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("establecimientos.listado_establecimientos"))
    cursor = g.db.cursor()
    if request.method == "POST":
        nombre = request.form["nombre"]
        direccion = request.form["direccion"]
        comuna = request.form["comuna"]
        representante = request.form["representante"]
        cursor.execute("UPDATE establecimiento SET nombre=%s, direccion=%s, comuna=%s, representante=%s WHERE id_establecimiento=%s",
                       (nombre, direccion, comuna, representante, id))
        g.db.commit()
        cursor.close()
        return redirect(url_for("establecimientos.listado_establecimientos"))
    cursor.execute("SELECT id_establecimiento, nombre, direccion, comuna, representante FROM establecimiento WHERE id_establecimiento=%s", (id))
    est = cursor.fetchone()
    cursor.close()
    return render_template("editar_establecimiento.html", est=est)

@establecimientos_bp.route("/eliminar/<int:id>")
@login_required
def eliminar_establecimiento(id):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("establecimientos.listado_establecimientos"))
    cursor = g.db.cursor()
    cursor.execute("DELETE FROM establecimiento WHERE id_establecimiento=%s", (id,))
    g.db.commit()
    cursor.close()
    return redirect(url_for("establecimientos.listado_establecimientos"))


@establecimientos_bp.route("/nombre_establecimiento", methods=["POST"])
def nombre_establecimiento():
    print("Ruta /nombre_establecimiento llegó correctamente")
    print("Conexión activa:", g.get('db', None))
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # obtenemos el id_establecimiento del usuario desde la sesión
        user_establecimiento = session.get("usuario", {}).get("id_establecimiento", 0)

        if user_establecimiento == 0:
            # si es 0, listar todos
            cursor.execute("SELECT id_establecimiento, nombre FROM establecimiento")
        else:
            # si no es 0, solo devolver el suyo
            cursor.execute(
                "SELECT id_establecimiento, nombre FROM establecimiento WHERE id_establecimiento = %s",
                (user_establecimiento,)
            )

        estable = cursor.fetchall()
        conn.close()

        if estable:
            print("establecimientos:", estable)
            return jsonify({"status": "ok", "establecimiento": estable})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 404

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@establecimientos_bp.route("/listado_todosestablecimientos", methods=["POST"])
def listado_todosestablecimientos():
    print("Ruta /prueba listado_establecimientos")
    print("Conexión activa:", g.get('db', None))
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT id_establecimiento, nombre, direccion  , comuna, email, numcelular, representante FROM establecimiento")
        estable = cursor.fetchall()
        conn.close()
  
        if estable:
            print("establecimientos:",estable)
            return jsonify({"status": "ok", "establecimiento": estable})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@establecimientos_bp.route("/agregar_establecimiento", methods=["POST"])
def agregar_establecimiento():
    try:
        data = request.get_json() or {}

        nombre = (data.get("nombre") or "").strip()
        direccion = (data.get("direccion") or "").strip()
        comuna = (data.get("comuna") or "").strip()

        if not nombre or not direccion or not comuna:
            return jsonify({"status": "error", "mensaje": "Nombre, Dirección y Comuna son obligatorios."}), 400

        rut = (data.get("rut") or "").strip()
        email = (data.get("email") or "").strip()
        numcelular = (data.get("numcelular") or "").strip()
        representante = (data.get("representante") or "").strip()
        feccreacion = data.get("feccreacion")  # 'YYYY-MM-DDTHH:MM' desde <input type="datetime-local">
        rbd = (data.get("rbd") or "").strip()

        # Normaliza fecha para MySQL (o usa NOW() si viene vacío)
        feccreacion_sql = None
        if feccreacion:
            feccreacion_sql = feccreacion.replace("T", " ") + (":00" if len(feccreacion) == 16 else "")

        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        sql = """
            INSERT INTO establecimiento
            (nombre, direccion, comuna, rut, email, numcelular, representante, feccreacion, par_estado, rbd)
            VALUES (%s, %s, %s, %s, %s, %s, %s, {fecc}, 1, %s)
        """.format(fecc="%s" if feccreacion_sql is not None else "NOW()")

        params = (nombre, direccion, comuna, rut, email, numcelular, representante)
        if feccreacion_sql is not None:
            params = params + (feccreacion_sql,)
        params = params + (rbd,)

        cursor.execute(sql, params)
        conn.commit()
        new_id = cursor.lastrowid

        cursor.execute("""
            SELECT id_establecimiento, nombre, direccion, comuna, email, numcelular, representante
            FROM establecimiento
            WHERE id_establecimiento=%s
        """, (new_id,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        return jsonify({"status": "ok", "establecimiento": row})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
