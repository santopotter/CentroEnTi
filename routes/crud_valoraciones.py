from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date
crud_valoracion_bp = Blueprint("crud_valoracion", __name__)


@crud_valoracion_bp.route("/valoraciones/ver/<int:id>")
def ver_valoracion(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     select e.id_estudiante, e.nombre_completo,e.rutdv, a.valorvs, a.fecvaloracion, a.gestion_reev,
    a.comorbilidad,    a.farmacos,     a.oc, a.otras_atenciones
    from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante  WHERE e.id_estudiante = %s and e.estado=1 """ % (repr(id)))

    cursor.execute("""   select e.id_estudiante, e.nombre_completo,e.rutdv,a.gestion, a.rut, a.valorvs,
    a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad,    a.farmacos,     a.oc, a.otras_atenciones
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
    a.rut_doctor,a.comorbilidad, a.farmacos, a.oc, a.otras_atenciones from centroenti.estudiante e inner join centroenti.valoracion a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))

    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv, a.id_valoracion,a.valorvs, a.valorvsc,a.valorvsd, a.fecvaloracion, a.gestion_reev,
    a.rut_doctor,a.comorbilidad, a.farmacos, a.oc, a.otras_atenciones from centroenti.estudiante e inner join centroenti.valoracion a 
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

    cursor.execute("""
        UPDATE valoracion e  
        SET e.valorvs=%s, e.valorvsd=%s, e.valorvsc=%s, e.fecvaloracion=%s,  e.gestion_reev=%s, rut_doctor = %s, e.comorbilidad=%s, e.farmacos=%s, e.oc=%s, e.otras_atenciones=%s
        WHERE e.id_estudiante=%s and e.estado=1
    """, (valorvs,valorvsd, valorvsc, fecvaloracion, gestionrev, rutdr,comorbilidad, farmacos, oc, otrasat, id))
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
        cad= rutdv[:-2]
        rut = int(cad)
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

        fechacrea = date.today()
        gestion=str(fechacrea.year)
        print(data)
        try:
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO valoracion(gestion, id_estudiante, rut, valorvs, valorvsd, valorvsc, rut_doctor, fecvaloracion, gestion_reev, comorbilidad, farmacos, oc, otras_atenciones,estado)
                VALUES (%s, %s,  %s,%s, %s, %s,%s, %s,  %s, %s,%s ,%s,%s,1)
                """, (gestion, id_estudiante, rut,valorvs, valorvsd,valorvsc,rutdr,fecvaloracion,gestionrev,comorbilidad,farmacos,oc,otrasat))
            conn.commit()
        
            id_insertado = cursor.lastrowid
            print("Se insertó datos de valoracion con ID:", id_insertado)

            conn.close()
            return jsonify({"status": "ok"})

        except MySQLError as e:
            return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
        except Exception as e:
            return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500



@crud_valoracion_bp.route("/listado_estudiantesvalo", methods=["POST"])
def listado_estudiantesvalo():
    print("Ruta /prueba  llega a ruta valoraciones de estudiantes")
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

        cursor.execute("""select e.id_estudiante,e.nombre_completo,e.rut,e.fecnacimiento, 
        e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.id_estudiante 
        inner join establecimiento b on a.id_establecimiento =b.id_establecimiento 
        where a.id_establecimiento= %s and e.estado=1 """, (establecimiento))

        valoraciones = cursor.fetchall()
        conn.close()
  
        if valoraciones:
            print("estudiantes:",valoraciones)
            return jsonify({"status": "ok", "valoraciones": valoraciones})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500