from flask import Blueprint, request, jsonify
from flask import render_template, current_app, g, session
import mysql.connector
import pymysql
from app.utils.token import generar_token

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/", methods=["GET"])
def login_page():
    print("Ruta /prueba fue visitada")
    return render_template("login.html")


@auth_bp.route("/login", methods=["POST"])
def login_post():
    print("Ruta /prueba fue login")
    data = request.get_json()
    if not data:
        return jsonify({"status": "error", "mensaje": "No se recibieron datos"}), 400

    usuario = data.get("usuario")
    password = data.get("password")
    print(usuario)
    if not usuario or not password:
        return jsonify({"status": "error", "mensaje": "Usuario y contraseña son obligatorios"}), 400

    try:
        cursor = g.db.cursor()
        cursor.execute("SELECT * FROM usuario WHERE usuario = %s AND password = %s", (usuario, password))
        user = cursor.fetchone()
        print("consulta:", user)

        try:
            cursor.close()
            print("Cursor cerrado correctamente")
        except Exception as cerrar_error:
            print("Error al cerrar el cursor:", cerrar_error)

        if user:
            print("usuario:", user["usuario"])

            # Guardar usuario y rol en la sesión
            session["usuario"] = user["usuario"]
            session["rol"] = user["par_tipousuario"]  # para controlar acceso

            secret_key = current_app.config["SECRET_KEY"]
            print("secretkey", secret_key)
            token = generar_token(user["usuario"], secret_key)
            print(token)
            return jsonify({"status": "ok", "token": token})
        else:
            return jsonify({"status": "error", "mensaje": "Credenciales inválidas"}), 401

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
