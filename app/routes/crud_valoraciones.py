from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import datetime, date


crud_valoracion_bp = Blueprint("crud_valoracion", __name__)


@crud_valoracion_bp.route("/valoraciones/ver/<int:id>")
def ver_valoracion(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     select e.id_estudiante, e.nombre_completo,e.rutdv, a.valorvs, a.fecvaloracion, a.gestion_reev,
    a.comorbilidad,    a.farmacos,     a.oc, a.otras_atenciones, a.especialidad, a.quienderiva, a.antecedentes_der
    from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante  WHERE e.id_estudiante = %s and e.estado=1 """ % (repr(id)))

    cursor.execute("""   select e.id_estudiante, e.nombre_completo,e.rutdv,a.gestion, a.rut, a.valorvs,
    a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad,    a.farmacos,     a.oc, a.otras_atenciones, a.especialidad, a.quienderiva, a.antecedentes_der
    from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante  WHERE e.id_estudiante = %s and a.estado=1 """, (id,))
    valoracion = cursor.fetchone()
    print(valoracion)
    if valoracion:
        print("Resultado de la consulta:", valoracion)
    else:
        print("No se encontró ningún valoracion con ese ID.")

    return render_template("content/valoraciones/ver_valoraciones.html", valoracion=valoracion)

@crud_valoracion_bp.route("/valoraciones/verifica/<int:id>")
def verifica_valoraciones(id):
    conn = g.db
    cursor = conn.cursor()
    print("entra a verifica")
    cursor.execute("""  
    select e.id_estudiante, e.nombre_completo,e.rutdv,a.gestion, a.rut, a.valorvs,
    a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad,    a.farmacos,     a.oc, a.otras_atenciones
    from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante 
    WHERE e.id_estudiante = %s and a.estado=1 """ , (id,))
    valoracion = cursor.fetchone()

    if valoracion:
        print("Resultado de la consulta:", valoracion)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    return jsonify({"existe": bool(valoracion)})

# solo lee los datos de valoracion y muestra en el modal
@crud_valoracion_bp.route("/valoraciones/editar/<int:id>")
def editar_valoracion(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, a.id_valoracion,a.valorvs, a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad, a.farmacos, a.oc, a.otras_atenciones, a.especialidad, a.quienderiva, a.antecedentes_der from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))

    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv, a.id_valoracion,a.valorvs, a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad, a.farmacos, a.oc, a.otras_atenciones, a.especialidad, a.quienderiva, a.antecedentes_der from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1""", (id,))
    valoracion = cursor.fetchone()
    
    if valoracion:
        print("Resultado de la consulta:", valoracion)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/valoraciones/editar_valoraciones.html", valoracion=valoracion) 

# en crud_estudienates.js
@crud_valoracion_bp.route("/valoraciones/editarlo", methods=["POST"])
def editarlo_valoracion():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("llega a update de la tabla de  valoracion")

    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    id=data["id_estudiante"]
    gestionrev = data["gestionrev"]
    valorvs = data["valorvs"]
    valorvsd = data["valorvsd"]
    valorvsc = data["valorvsc"]
    rutdr = data["rutdr"]
    fecvaloracion = data["fecvaloracion"]
    comorbilidad=data["comorbilidad"]
    farmacos = data["farmacos"]
    oc=data["oc"]
    otrasat=data["otrasat"]
    especialidad=data["especialidad"]
    quienderiva=data["quienderiva"]
    antecedentes_der=data["antecedentes_der"]

    cursor.execute("""
        UPDATE valoracion e  
        SET e.valorvs=%s, e.valorvsd=%s, e.valorvsc=%s, e.fecvaloracion=%s,  e.gestion_reev=%s, rut_doctor = %s, e.comorbilidad=%s, e.farmacos=%s, e.oc=%s, e.otras_atenciones=%s, e.especialidad=%s, e.quienderiva=%s, e.antecedentes_der=%s
        WHERE e.id_estudiante=%s and e.estado=1
    """, (valorvs,valorvsd, valorvsc, fecvaloracion, gestionrev, rutdr,comorbilidad, farmacos, oc, otrasat, especialidad, quienderiva, antecedentes_der, id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})


@crud_valoracion_bp.route("/valoraciones/eliminar/<int:id>", methods=["POST"])
def eliminar_valoracion(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE valoracion e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE valoracion e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})


# solo lee los datos de antecedentes y muestra en el modal
@crud_valoracion_bp.route("/valoraciones/agregar/<int:id>")
def agregar_valoraciones(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv,
    v.id_valoracion, v.gestion, v.id_estudiante, v.rut, v.valorvs, v.valorvsd, v.valorvsc, 
    v.rut_doctor, v.fecvaloracion, v.gestion_reev, v.comorbilidad, v.farmacos, v.oc, v.otras_atenciones
    from centroenti.estudiante e left join centroenti.valoracion v
    on e.id_estudiante=v.id_estudiante
    WHERE e.id_estudiante = %s """  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv,
    v.id_valoracion, v.gestion, v.id_estudiante, v.rut, v.valorvs, v.valorvsd, v.valorvsc, 
    v.rut_doctor, v.fecvaloracion, v.gestion_reev, v.comorbilidad, v.farmacos, v.oc, v.otras_atenciones
    from centroenti.estudiante e left join centroenti.valoracion v
    on e.id_estudiante=v.id_estudiante
    WHERE e.id_estudiante = %s """, (id,))
    valoracion = cursor.fetchone()
    print(valoracion)
    if valoracion:
        print("Resultado de la consulta valoracion:", valoracion)
    else:
        print("No se encontró datos valoracion del  estudiante con ese ID.")

    return render_template("content/valoraciones/agregar_valoraciones.html", valoracion=valoracion) 


@crud_valoracion_bp.route("/valoraciones/agregarlo", methods=["GET", "POST"])
def agregarlo_valoracion():
    print("Ruta /prueba  llega a ruta agregar valoraciones")
  
    if request.method == "POST":
        print("Conexión activa:", g.get('db', None))
        data = request.get_json()
        print(data)

        id_estudiante = data["id_estudiante"]
        rutdv = data["rut"]

        gestionrev = data["gestionrev"]
        valorvs = data["valorvs"]
        valorvsd = data["valorvsd"]
        valorvsc = data["valorvsc"]
        rutdr = data["rutdr"]
        fecvaloracion = data["fecvaloracion"]
        comorbilidad = data["comorbilidad"]
        farmacos = data["farmacos"]
        oc = data["oc"]
        otrasat = data["otrasat"]
        especialidad = data["especialidad"]
        quienderiva = data["quienderiva"]
        antecedentes_der = data["antecedentes_der"]

        fechacrea = date.today()
        gestion = str(fechacrea.year)

        try:
            cad = rutdv.split('-')[0].replace('.', '')  # '27.390.774-4' → '27390774'
            rut = int(cad)
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)

            # ������ Verificar si ya existe una valoración para ese estudiante
            cursor.execute("SELECT id_valoracion FROM valoracion WHERE id_estudiante = %s", (id_estudiante,))
            resultado = cursor.fetchone()
            if resultado:
                return jsonify({"status": "error", "mensaje": "Ya existe una valoración para este estudiante"}), 400

            # ✅ Si no existe, insertar
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO valoracion(
                    gestion, id_estudiante, rut, valorvs, valorvsd, valorvsc,
                    rut_doctor, fecvaloracion, gestion_reev, comorbilidad,
                    farmacos, oc, otras_atenciones, estado,
                    especialidad, quienderiva, antecedentes_der
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, 1,
                    %s, %s, %s
                )
            """, (
                gestion, id_estudiante, rut, valorvs, valorvsd, valorvsc,
                rutdr, fecvaloracion, gestionrev, comorbilidad,
                farmacos, oc, otrasat,
                especialidad, quienderiva, antecedentes_der
            ))

            conn.commit()
            id_insertado = cursor.lastrowid
            print("Se insertó datos de valoracion con ID:", id_insertado)

            conn.close()
            return jsonify({"status": "ok"})

        except MySQLError as e:
            return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
        except Exception as e:
            return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 50



@crud_valoracion_bp.route("/listado_estudiantesvalo", methods=["POST"])
def listado_estudiantesvalo():
    print("Ruta /prueba llega a ruta valoraciones de estudiantes")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    establecimiento = data['establecimiento']

    # Año actual
    gestion_actual = datetime.now().year
    print("Gestion actual:", gestion_actual)

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        consulta_sql = """
            SELECT e.id_estudiante, e.nombre_completo, e.rut, e.fecnacimiento, 
                   e.nacionalidad 
            FROM estudiante e 
            INNER JOIN registro a ON a.id_estudiante = e.id_estudiante 
            INNER JOIN establecimiento b ON a.id_establecimiento = b.id_establecimiento 
            WHERE a.id_establecimiento = %s AND a.gestion = %s AND e.estado = 1
        """
        print("Consulta SQL:", consulta_sql)

        cursor.execute(consulta_sql, (establecimiento, gestion_actual))

        valoraciones = cursor.fetchall()
        conn.close()
  
        if valoraciones:
            print("Estudiantes:", valoraciones)
            return jsonify({"status": "ok", "valoraciones": valoraciones})
        else:
            return jsonify({"status": "error", "mensaje": "No existen datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

@crud_valoracion_bp.route("/listado_valoraciones", methods=["POST"])
def listado_valoraciones():
    print("Ruta /prueba llega a ruta listado_valoraciones")
    print("Conexión activa:", g.get('db', None))
    
    data = request.get_json()
    establecimiento = data['establecimiento']
    curso = data['curso']

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # Consulta 1: listado
        consulta_listado = """
            SELECT 
                f.gestion, e.nombre_completo, e.rutdv,
                f.valorvsc, f.valorvs, f.valorvsd
            FROM estudiante e
            INNER JOIN registro a ON a.id_estudiante = e.id_estudiante
            INNER JOIN establecimiento b ON a.id_establecimiento = b.id_establecimiento
            INNER JOIN curso c ON a.id_curso = c.id_curso
            INNER JOIN valoracion f ON e.id_estudiante = f.id_estudiante
            WHERE a.id_establecimiento = %s AND c.sigla = %s AND a.gestion = YEAR(CURDATE())
        """
        cursor.execute(consulta_listado, (establecimiento, curso))
        adir = cursor.fetchall()

        # Consulta 2: totales
        consulta_totales = """
            SELECT 
                SUM(f.valorvsc) AS total_valorvsc,
                SUM(f.valorvs) AS total_valorvs,
                SUM(f.valorvsd) AS total_valorvsd
            FROM valoracion f
            INNER JOIN registro a ON a.id_estudiante = f.id_estudiante
            INNER JOIN curso c ON a.id_curso = c.id_curso
            WHERE a.id_establecimiento = %s AND c.sigla = %s AND a.gestion = YEAR(CURDATE())
        """
        cursor.execute(consulta_totales, (establecimiento, curso))
        totales = cursor.fetchone()

        conn.close()

        if adir:
            return jsonify({
                "status": "ok",
                "valoraciones": adir,
                "totales": totales
            })
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
        