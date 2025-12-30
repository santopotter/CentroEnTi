
from flask import Blueprint, request, jsonify, render_template, g
import pymysql

registro_bp = Blueprint('registro_bp', __name__)

@registro_bp.route('/registro')
def registro_home():
    return render_template("content/listado_registro.html")

@registro_bp.route("/registro/listado", methods=["POST"])
def listado_registro():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    data = request.get_json()
    id_establecimiento = data.get("id_establecimiento")

    cursor.execute("""
        SELECT r.id_registro, e.nombre_completo, e.rutdv, c.nombre_curso, es.nombre_establecimiento,
               r.anio_ingreso, r.fecha_ingreso
        FROM registro r
        JOIN estudiante e ON r.id_estudiante = e.id_estudiante
        JOIN curso c ON r.id_curso = c.id_curso
        JOIN establecimiento es ON r.id_establecimiento = es.id_establecimiento
        WHERE r.estado = 1 AND r.id_establecimiento = %s
    """, (id_establecimiento,))

    registros = cursor.fetchall()
    return jsonify({"registros": registros})

@registro_bp.route("/registro/agregar", methods=["POST"])
def agregar_registro():
    conn = g.db
    cursor = conn.cursor()

    data = request.get_json()

    id_estudiante = data["id_estudiante"]
    rut = data["rut"]
    id_establecimiento = data["id_establecimiento"]
    id_curso = data["id_curso"]
    gestion = data["gestion"]
    fecautorizacion = data["fecautorizacion"]

    # Asegúrate de que la cantidad de %s coincida con los valores entregados
    cursor.execute("""
        INSERT INTO registro (
            id_estudiante, rut, id_establecimiento,
            id_curso, gestion, fecautorizacion, estado
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        id_estudiante, rut, id_establecimiento,
        id_curso, gestion, fecautorizacion, 1
    ))

    conn.commit()
    return jsonify({"mensaje": "Registro agregado exitosamente."})
# ----------- Endpoints auxiliares ------------

@registro_bp.route("/recuperar_establecimientos")
def recuperar_establecimientos():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id_establecimiento, nombre FROM establecimiento WHERE par_estado = 1")
    establecimientos = cursor.fetchall()
    return jsonify(establecimientos)

@registro_bp.route("/recuperar_cursos", methods=["POST"])
def recuperar_cursos():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    data = request.get_json()
    id_establecimiento = data["idestablecimiento"]

    cursor.execute("""
        SELECT id_curso, sigla
        FROM curso
        WHERE id_establecimiento = %s 
    """, (id_establecimiento,))
    cursos = cursor.fetchall()
    return jsonify(cursos)

@registro_bp.route("/recuperar_estudiantes")
def recuperar_estudiantes():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id_estudiante, nombre_completo, rut FROM estudiante WHERE estado = 1")
    estudiantes = cursor.fetchall()
    return jsonify(estudiantes)
    
@registro_bp.route("/recuperar_gestion", methods=["POST"])
def recuperar_gestion():
    try:
        conn = g.db
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT DISTINCT gestion FROM registro ORDER BY gestion DESC")
        resultados = cursor.fetchall()
        return jsonify(status="ok", gestion=resultados)
    except Exception as e:
        return jsonify(status="error", mensaje=str(e)), 500

    
