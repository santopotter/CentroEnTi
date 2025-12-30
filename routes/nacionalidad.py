from flask import Blueprint, render_template, g, current_app, request, redirect, url_for, flash,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app

nacionalidad_bp = Blueprint("nacionalidad", __name__)

@nacionalidad_bp.route("/nombre_nacionalidad", methods=["POST"])
def nombre_nacionalidad():
    print("Ruta /prueba fue llega a ruta")
    print("Conexión activa:", g.get('db', None))
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT nacionalidad FROM nacionalidades")
        estable = cursor.fetchall()
        conn.close()
  
        if estable:
            #print("nacionalidades:",estable)
            return jsonify({"status": "ok", "nacionalidades": estable})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

