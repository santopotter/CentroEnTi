from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app


estudiantes_bp = Blueprint("estudiantes", __name__)

""" 

@estudiantes_bp.route("/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_estudiante(id):
    if not current_user.es_admin():
        flash("Acceso no autorizado")
        return redirect(url_for("estudiantes.listado_estudiantes"))
    print("llega aq editar")
    cursor = g.db.cursor()
    if request.method == "POST":
        nombre = request.form["nombre_completo"]
        rut = request.form["rut"]
        fecnac = request.form["fecnacimiento"]
        nac = request.form["nacionalidad"]
        cursor.execute(
            "UPDATE estudiante SET nombre_completo=%s, rut=%s, fecnacimiento=%s, nacionalidad=%s WHERE id_estudiante=%s",
            (nombre, rut, fecnac, nac, id)
        )
        g.db.commit()
        cursor.close()
        return redirect(url_for("estudiantes.listado_estudiantes"))
    else:
        cursor.execute("SELECT id_estudiante, nombre_completo, rut, fecnacimiento, nacionalidad FROM estudiante WHERE id_estudiante=%s", (id,))
        est = cursor.fetchone()
        cursor.close()
        return render_template("editar_estudiante.html", est=est)

@estudiantes_bp.route("/eliminar/<int:id>")
@login_required
def eliminar_estudiante(id):
    if not current_user.es_admin():
        flash("Acceso no autorizado")
        return redirect(url_for("estudiantes.listado_estudiantes"))

    cursor = g.db.cursor()
    cursor.execute("DELETE FROM estudiante WHERE id_estudiante=%s", (id,))
    g.db.commit()
    cursor.close()
    return redirect(url_for("estudiantes.listado_estudiantes"))


@estudiantes_bp.route("/listado_estudiantes", methods=["GET"])
def listado_estudiantes():
    pagina = int(request.args.get("page", 1))
    por_pagina = 10
    offset = (pagina - 1) * por_pagina

    busqueda = request.args.get("busqueda", "")
    cursor = g.db.cursor()
    if busqueda:
        query = "SELECT * FROM estudiante WHERE nombrecompleto LIKE %s OR rut LIKE %s LIMIT %s OFFSET %s"
        cursor.execute(query, (f"%{busqueda}%", f"%{busqueda}%", por_pagina, offset))
    else:
        query = "SELECT * FROM estudiante LIMIT %s OFFSET %s"
        cursor.execute(query, (por_pagina, offset))
    estudiantes = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM estudiante")
    total = cursor.fetchone()[0]
    total_paginas = (total + por_pagina - 1) // por_pagina

    return render_template("estudiantes_listado.html", estudiantes=estudiantes, pagina=pagina, total_paginas=total_paginas, busqueda=busqueda)
 """

@estudiantes_bp.route("/listado_estudiantespost", methods=["POST"])
def listado_estudiantespost():
    print("Ruta /prueba  llega a ruta listado_estudiantespost")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])
 
    establecimiento = data['establecimiento']
  

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        print(""" select e.id_estudiante,e.nombre_completo,e.rut,e.fecnacimiento, 
        e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.id_estudiante 
        inner join establecimiento b on a.id_establecimiento =b.id_establecimiento 
        where a.id_establecimiento= %s  and e.estado=1 """ % (repr(establecimiento)))

        cursor.execute("""select e.id_estudiante,e.nombre_completo,e.rutdv,e.fecnacimiento, 
        e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.id_estudiante 
        inner join establecimiento b on a.id_establecimiento =b.id_establecimiento 
        where a.id_establecimiento= %s and e.estado=1 """, (establecimiento))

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
