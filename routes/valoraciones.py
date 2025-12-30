from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
valoraciones_bp = Blueprint("valoraciones", __name__)
# cambios del 07-06-2025 revisar errores

@valoraciones_bp.route("/configuracion/valoraciones")
def listado_valoraciones():
    print("Ruta /prueba  llega a ruta listado_valoracionespost")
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
        cursor.execute(f"select e.nombre_completo,e.rut,e.fecnacimiento,e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.rut inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'")
        valoraciones = cursor.fetchall()
        conn.close()
  
        if valoraciones:
            print("valoraciones:",valoraciones)
            return jsonify({"status": "ok", "valoraciones": valoraciones})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
