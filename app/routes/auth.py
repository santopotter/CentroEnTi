from flask import Blueprint, request, jsonify
from flask import render_template, current_app, g, session
from flask import session, redirect, url_for, request, jsonify
import mysql.connector
import pymysql
from app.utils.token import generar_token
from functools import wraps
import secrets

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/", methods=["GET"])
def login_page():
    print("Ruta /prueba fue visitada")
    return render_template("login.html")



def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 1. Verifica sesión Flask
        if "usuario" in session:
            return f(*args, **kwargs)

        # 2. Verifica token en headers (para AJAX)
        token = request.headers.get("Authorization")
        if token and token == session.get("token"):
            return f(*args, **kwargs)

        # 3. Si es request JSON o API, devuelve 401
        if request.is_json or request.path.startswith("/api/") or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"status": "error", "mensaje": "No autenticado"}), 401

        # 4. Si es navegador, redirige a login
        return redirect(url_for("auth.login_page"))

    return decorated_function

@auth_bp.route("/login", methods=["POST"])
def login_post():
    data = request.get_json()
    usuario = data.get("usuario")
    password = data.get("password")

    conn = pymysql.connect(**current_app.config["DB_CONFIG"])
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM usuario WHERE usuario=%s AND password=%s", (usuario, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        # Guardamos en la sesión Flask
        session["usuario"] = {
            "id_usuario": user["id_usuario"],
            "usuario": user["usuario"],
            "id_establecimiento": user["id_establecimiento"],
            "rol": user["par_tipousuario"]
        }

        # Generamos un token único para AJAX
        token = secrets.token_hex(16)
        session["token"] = token
        print("DEBUG NAVIGATION CARGADO - ROL:", session.get("usuario", {}).get("rol"))
   

        return jsonify({"status": "ok", "token": token})
    else:
        return jsonify({"status": "error", "mensaje": "Credenciales inválidas"}), 401
        
        
