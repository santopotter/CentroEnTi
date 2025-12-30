
from flask import Blueprint, request, jsonify
import mysql.connector

usuarios_bp = Blueprint('usuarios', __name__)

def conectar_bd():
    return mysql.connector.connect(user='root', password='1234', host='localhost', database='usuarios_db')

@usuarios_bp.route("/usuarios", methods=["POST"])

def agregar_usuario(usuario):
    data = request.get_json()
    nuevo_usuario = data.get("usuario")
    password = data.get("password")

    conn = conectar_bd()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO usuarios (usuario, password) VALUES (%s, %s)", (nuevo_usuario, password))
    conn.commit()
    return jsonify({"mensaje": "Usuario añadido"})
