from flask import Blueprint, render_template
from flask import Blueprint,g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app


familia_bp = Blueprint("familiares", __name__)


@familia_bp.route("/listado_familia", methods=["POST"])
def listadodela_familia():
    print("Ruta /prueba  llega a ruta listado_familia")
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
        if(curso=='9999'):
            cad=f"SELECT e.nombre_completo, e.rut , f.nomapoderado1,f.nomapoderado2 ,f.participacion,f.puntuacion,f.aspectoimportante,f.aspectopaternal FROM estudiante e inner join registro a on a.id_estudiante = e.id_estudiante inner join familia f on f.id_estudiante= e.id_estudiante  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' "
            print(cad)
            cursor.execute(f"SELECT e.nombre_completo, e.rut , f.nomapoderado1,f.nomapoderado2 ,f.participacion,f.puntuacion,f.aspectoimportante,f.aspectopaternal FROM estudiante e inner join registro a on a.id_estudiante = e.id_estudiante inner join familia f on f.id_estudiante= e.id_estudiante  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' ")
            familia = cursor.fetchall()
        else:
            cad=f"SELECT e.nombre_completo, e.rut , f.nomapoderado1,f.nomapoderado2 ,f.participacion,f.puntuacion,f.aspectoimportante,f.aspectopaternal FROM estudiante e inner join registro a on a.id_estudiante = e.id_estudiante inner join familia f on f.id_estudiante= e.id_estudiante  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
            print(cad)
            cursor.execute(f"SELECT e.nombre_completo, e.rut , f.nomapoderado1,f.nomapoderado2 ,f.participacion,f.puntuacion,f.aspectoimportante,f.aspectopaternal FROM estudiante e inner join registro a on a.id_estudiante = e.id_estudiante inner join familia f on f.id_estudiante= e.id_estudiante  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'")
            familia = cursor.fetchall()         
        conn.close()
  
        if familia:
            print("familia:",familia)
            return jsonify({"status": "ok", "familia": familia})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
