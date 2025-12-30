
from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app

cursos_bp = Blueprint("cursos", __name__)

@cursos_bp.route("/")
@login_required
def listado_cursos():
    cursor = g.db.cursor()
    cursor.execute("SELECT sigla, descripcion, responsable FROM curso LIMIT 20")
    cursos = cursor.fetchall()
    cursor.close()
    return render_template("cursos.html", cursos=cursos)

@cursos_bp.route("/editar/<sigla>", methods=["GET", "POST"])
@login_required
def editar_curso(sigla):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("cursos.listado_cursos"))
    cursor = g.db.cursor()
    if request.method == "POST":
        descripcion = request.form["descripcion"]
        responsable = request.form["responsable"]
        cursor.execute("UPDATE curso SET descripcion=%s, responsable=%s WHERE sigla=%s", (descripcion, responsable, sigla))
        g.db.commit()
        cursor.close()
        return redirect(url_for("cursos.listado_cursos"))
    cursor.execute("SELECT sigla, descripcion, responsable FROM curso WHERE sigla=%s", (sigla,))
    curso = cursor.fetchone()
    cursor.close()
    return render_template("editar_curso.html", curso=curso)

@cursos_bp.route("/eliminar/<sigla>")
@login_required
def eliminar_curso(sigla):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("cursos.listado_cursos"))
    cursor = g.db.cursor()
    cursor.execute("DELETE FROM curso WHERE sigla=%s", (sigla,))
    g.db.commit()
    cursor.close()
    return redirect(url_for("cursos.listado_cursos"))



@cursos_bp.route("/nombre_curso", methods=["POST"])
def nombre_curso():
    print("Ruta /nombre_curso cursos_bp")
    print("Conexión activa:", g.get('db', None))

    try:
        data = request.get_json()
        id_establecimiento = data.get("id_establecimiento")
        if not id_establecimiento:
            return jsonify({"status": "error", "mensaje": "Falta id_establecimiento"}), 400

        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        cursor.execute("""
            SELECT DISTINCT c.sigla
            FROM curso c
            INNER JOIN registro r ON c.id_curso = r.id_curso
            WHERE r.id_establecimiento = %s
            ORDER BY c.sigla
        """, (id_establecimiento,))
        datos = cursor.fetchall()

        conn.close()
        if datos:
            print("Cursos filtrados:", datos)
            return jsonify({"status": "ok", "cursos": datos})
        else:
            return jsonify({"status": "error", "mensaje": "No se encontraron cursos"}), 404

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@cursos_bp.route("/lista_curso", methods=["POST"])
def lista_curso():
    print("Ruta /prueba lista_curso")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])

    establecimiento = data['establecimiento']
    try:
        print("llega aqui")
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        cursor.execute(f"SELECT id_curso,sigla,descripcion,responsable FROM curso where id_establecimiento='{establecimiento}'")
        curso = cursor.fetchall()
       
        conn.close()
        if curso:
            print("cursos:",curso)
            return jsonify({"status": "ok", "cursos": curso})
        else:
            return jsonify({"status": "error", "mensaje": "no existen datos"}), 401

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
   
@cursos_bp.route("/agregar_curso", methods=["POST"])

def agregar_curso():
    try:
        data = request.get_json()
        sigla = data.get("sigla")
        descripcion = data.get("descripcion")
        responsable = data.get("responsable")
        id_establecimiento = data.get("id_establecimiento")

        if not all([sigla, descripcion, responsable, id_establecimiento]):
            return jsonify({"status": "error", "mensaje": "Faltan campos"}), 400

        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO curso (sigla, descripcion, responsable, id_establecimiento, usuarioregistro) VALUES (%s, %s, %s, %s, 'ecastro')",
            (sigla, descripcion, responsable, id_establecimiento)
        )
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"status": "ok", "mensaje": "Curso agregado exitosamente"}), 201

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
