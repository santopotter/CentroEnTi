from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
crud_estudiantes_bp = Blueprint("crud_estudiantes", __name__)

@crud_estudiantes_bp.route("/configuracion/estudiantes")
def listado_estudiantespost():
    print("Ruta /prueba  llega a ruta listado_estudiantespost")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])
    print(data['curso'])
    establecimiento = data['establecimiento']
    curso = data['curso']

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(f"select e.id_estudiante,e.nombre_completo,e.rut,e.fecnacimiento,e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.rut inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'")
        estudiantes = cursor.fetchall()
        conn.close()
  
        if estudiantes:
            print("estudiantes:",estudiantes)
            return jsonify({"status": "ok", "estudiantes": estudiantes})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500



@crud_estudiantes_bp.route("/estudiantes/ver/<int:id>")
def ver_estudiante(id):
    conn = g.db
    cursor = conn.cursor()
    cursor.execute(f"SELECT e.nombre_completo, e.rut, e.fecnacimiento, e.nacionalidad, d.anamnesis, f.aspectoimportante, f.aspectopaternal FROM estudiante e left join antecedentes d on e.rut= d.id_estudiante left join familia f on f.id_estudiante= e.rut WHERE e.id_estudiante = '{id}'")
    estudiante = cursor.fetchone()
    print("estudiantes:",estudiante)
    return render_template("content/estudiantes/ver_estudiante.html", estudiante=estudiante)


@crud_estudiantes_bp.route("/estudiantes/editar/<int:id>", methods=["GET", "POST"])
def editar_estudiante(id):
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    if request.method == "POST":
        nombre = request.form["nombre_completo"]
        rut = request.form["rut"]
        fecnac = request.form["fecnacimiento"]
        nacionalidad = request.form["nacionalidad"]
        cursor.execute("""
            UPDATE estudiante e, antecedentes d, familia f  SET e.nombre_completo=%s, e.rut=%s, e.fecnacimiento=%s, e.nacionalidad=%s
            WHERE e.id_estudiante=%s and d.id_estudiante=e.rut
        """, (nombre, rut, fecnac, nacionalidad, id))
        conn.commit()
        return jsonify({"status": "ok"})

    cursor.execute("SELECT e.nombre_completo, e.rut, e.fecnacimiento, e.nacionalidad, d.anamnesis, f.aspectoimportante, f.aspectopaternal FROM estudiante e inner join antecedentes d on e.rut= d.id_estudiante inner join familia f on f.id_estudiante= e.rut WHERE e.id_estudiante = %s", (id,))
    estudiante = cursor.fetchone()
    return render_template("content/estudiantes/editar_estudiante.html", estudiante=estudiante)


@crud_estudiantes_bp.route("/estudiantes/eliminar/<int:id>", methods=["POST"])
def eliminar_estudiante(id):
    conn = g.db
    cursor = conn.cursor()
    cursor.execute("DELETE FROM estudiante WHERE id_estudiante = %s", (id,))
    conn.commit()
    return jsonify({"status": "ok"})


@crud_estudiantes_bp.route("/estudiantes/agregar", methods=["GET", "POST"])
def agregar_estudiante():
    conn = g.db
    cursor = conn.cursor()

    if request.method == "POST":
        nombre = request.form["nombre_completo"]
        rut = request.form["rut"]
        fecnac = request.form["fecnacimiento"]
        nacionalidad = request.form["nacionalidad"]
        cursor.execute("""
            INSERT INTO estudiante (nombre_completo, rut, fecnacimiento, nacionalidad, par_estado)
            VALUES (%s, %s, %s, %s, 1)
        """, (nombre, rut, fecnac, nacionalidad))
        conn.commit()
        return jsonify({"status": "ok"})

    return render_template("content/estudiantes/agregar_estudiante.html")