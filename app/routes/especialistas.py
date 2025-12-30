from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app


especialistas_bp = Blueprint("especialistas", __name__)


@especialistas_bp.route("/nombre_especialidades", methods=["POST"])
def nombre_especialidades():
    print("Ruta /prueba fue llega nombre_especialidades")
    print("Conexión activa:", g.get('db', None))
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM centroenti.parametrica where nombre='Especialidad';")
        especialidad = cursor.fetchall()
        conn.close()
  
        if especialidad:
            print("especialidad:",especialidad)
            return jsonify({"status": "ok", "especialidad": especialidad})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500




@especialistas_bp.route("/listado_especialistas", methods=["POST"])
def listado_especialistas():
    print("Ruta /prueba  llega a ruta listado_especialistas")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    especialidad = data['especialidad']
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        if(especialidad=='9999'):
            cursor.execute(f"SELECT e.id_especialista,e.nombre_completo,e.rut,d.dato_parametrico,e.fecingreso FROM especialista e inner join parametrica d on e.par_especialidad=d.id_parametrica")
        else:
            cursor.execute(f"SELECT e.id_especialista,e.nombre_completo,e.rut,d.dato_parametrico,e.fecingreso FROM especialista e inner join parametrica d on e.par_especialidad=d.id_parametrica where par_especialidad='{especialidad}'")
        especialistas = cursor.fetchall()
        conn.close()
  
        if especialistas:
            print("especialistas:",especialistas)
            return jsonify({"status": "ok", "especialistas": especialistas})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@especialistas_bp.route("/listado_especialistas_todos", methods=["GET"])
def listado_especialistas_todos():
    try:
        with pymysql.connect(**current_app.config["DB_CONFIG"]) as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT nombre_especialista, rut
                    FROM especialista
                    WHERE par_estado = 1
                """)
                especialistas = cursor.fetchall()

        # Devuelve la clave "data" que espera DataTables
        return jsonify({"data": especialistas})

    except MySQLError as e:
        current_app.logger.error(f"Error MySQL: {e}")
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        current_app.logger.error(f"Error inesperado: {e}")
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@especialistas_bp.route("/eliminar_especialista/<int:id>", methods=["POST"])
def eliminar_especialista(id):
    try:
        with pymysql.connect(**current_app.config["DB_CONFIG"]) as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    UPDATE especialista e SET e.estado=0 WHERE e.id_especialista=%s
                """, (id))
        conn.commit()
        if cursor.rowcount > 0:
          return jsonify({"status": "ok", "eliminado": True})
        else:
          return jsonify({"status": "ok", "eliminado": False})
    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@especialistas_bp.route("/agregar_especialista", methods=["POST"])
def agregar_especialista():
    try:
        data = request.get_json()
        nombre_completo = data.get("nombre_completo")
        rut = data.get("rut")

        if not nombre_completo or not rut:
            return jsonify({"status": "error", "mensaje": "Faltan datos"}), 400

        with pymysql.connect(**current_app.config["DB_CONFIG"]) as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO especialista (nombre_especialista, rut, par_estado, id_establecimiento) 
                    VALUES (%s, %s, 1,1)
                """, (nombre_completo, rut))
            conn.commit()

        return jsonify({"status": "ok", "mensaje": "Especialista agregado correctamente"})

    except MySQLError as e:
        current_app.logger.error(f"Error MySQL: {e}")
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        current_app.logger.error(f"Error inesperado: {e}")
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@especialistas_bp.route("/editar_especialista/<int:id>", methods=["POST"])
def editar_especialista(id):
    try:
        data = request.get_json()
        nombre_completo = data.get("nombre_completo")
        rut = data.get("rut")

        if not nombre_completo or not rut:
            return jsonify({"status": "error", "mensaje": "Faltan datos"}), 400

        with pymysql.connect(**current_app.config["DB_CONFIG"]) as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE especialista 
                    SET nombre_especialista = %s, rut = %s
                    WHERE id_especialista = %s
                """, (nombre_completo, rut, id))
            conn.commit()

            if cursor.rowcount > 0:
                return jsonify({"status": "ok", "mensaje": "Especialista actualizado correctamente"})
            else:
                return jsonify({"status": "ok", "mensaje": "No se encontró el especialista"}), 404

    except MySQLError as e:
        current_app.logger.error(f"Error MySQL: {e}")
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        current_app.logger.error(f"Error inesperado: {e}")
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

