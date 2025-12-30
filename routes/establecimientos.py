from flask import Blueprint, render_template, g, current_app, request, redirect, url_for, flash,jsonify
from flask_login import login_required, current_user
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
    print("Ruta /prueba fue llega a ruta")
    print("Conexión activa:", g.get('db', None))
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT id_establecimiento,nombre FROM establecimiento")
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

