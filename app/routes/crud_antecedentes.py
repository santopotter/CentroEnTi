from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date
crud_antecedentes_bp = Blueprint("crud_antecedentes", __name__)


@crud_antecedentes_bp.route("/antecedentes/ver/<int:id>")
def ver_antecedentes(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.nombre_completo,e.rutdv, a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1 """ % (repr(id)))

    cursor.execute("""  
    select e.nombre_completo,e.rutdv, a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1 """, (id,))
    antecedentes = cursor.fetchone()
    print(antecedentes)
    if antecedentes:
        print("Resultado de la consulta:", antecedentes)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    return render_template("content/antecedentes/ver_antecedentes.html", antecedentes=antecedentes)

@crud_antecedentes_bp.route("/antecedentes/verifica/<int:id>")
def verifica_antecedentes(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.nombre_completo,e.rutdv, a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1 """ % (repr(id)))

    cursor.execute("""  
    select e.nombre_completo,e.rutdv, a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1 """, (id,))
    antecedentes = cursor.fetchone()
    if antecedentes:
        print("Resultado de la consulta:", antecedentes)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    return jsonify({"existe": bool(antecedentes)})
    

# solo lee los datos de antecedentes y muestra en el modal
@crud_antecedentes_bp.route("/antecedentes/editar/<int:id>")
def editar_antecedentes(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, a.id_antecedentes,a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv, a.id_antecedentes,a.cn, a.fecautorizacion, a.fecanamnesis,
    a.anamnesis from centroenti.estudiante e inner join centroenti.antecedentes a 
    on e.id_estudiante=a.id_estudiante
    WHERE e.id_estudiante = %s and a.estado=1""", (id,))
    antecedentes = cursor.fetchone()
    
    if antecedentes:
        print("Resultado de la consulta:", antecedentes)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/antecedentes/editar_antecedentes.html", antecedentes=antecedentes) 

# en crud_estudienates.js
@crud_antecedentes_bp.route("/antecedentes/editarlo", methods=["POST"])
def editarlo_antecedentes():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("llega a update de la tabla de  antecedentes")

    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    id=data["id_estudiante"]
    cn=data["cn"]  
    fecaut = data["fecautorizacion"]
    fecana = data["fecanamnesis"]
    anamnesis=data["anamnesis"]
   
    cursor.execute("""
        UPDATE antecedentes e  
        SET e.cn=%s, e.fecautorizacion=%s,  e.fecanamnesis=%s,e.anamnesis=%s
        WHERE e.id_estudiante=%s 
    """, (cn, fecaut, fecana, anamnesis, id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})


@crud_antecedentes_bp.route("/antecedentes/eliminar/<int:id>", methods=["POST"])
def eliminar_antecedentes(id):
    print("entra a eliminar datos acstudiante")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE antecedentes e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE antecedentes e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})


# solo lee los datos de antecedentes y muestra en el modal
@crud_antecedentes_bp.route("/antecedentes/agregar/<int:id>")
def agregar_antecedentes(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    antecedentes = cursor.fetchone()
    
    if antecedentes:
        print("Resultado de la consulta:", antecedentes)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/antecedentes/agregar_antecedentes.html", antecedentes=antecedentes) 

@crud_antecedentes_bp.route("/antecedentes/agregarlo", methods=["GET", "POST"])
def agregarlo_antecedentes():
    print("Ruta /prueba  llega a ruta agregarlos antecedentes")
  
    if request.method == "POST":
        print("Conexión activa:", g.get('db', None))
        data = request.get_json()
        print(data)
        id_estudiante = data["id_estudiante"]
        rutdv = data["rut"]
        cn = data["cn"]
        fecautorizacion = data["fecautorizacion"]
        fecanamnesis = data["fecanamnesis"]
        anamnesis = data["anamnesis"]

    
        fechacrea = date.today()
        gestion=str(fechacrea.year)
 
        try:
            cad = rutdv.split('-')[0].replace('.', '')  # '27.390.774-4' → '27390774'
            rut = int(cad)
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO antecedentes (gestion,id_estudiante, rut, cn,fecautorizacion, fecanamnesis,anamnesis,estado)
                VALUES (%s, %s,  %s,%s, %s, %s,%s, 1)
                """, (gestion, id_estudiante, rut, cn,fecautorizacion, fecanamnesis,anamnesis))
            conn.commit()
        
            id_insertado = cursor.lastrowid
            print("Se insertó el antecedentes con ID:", id_insertado)

            conn.close()
            return jsonify({"status": "ok"})

        except MySQLError as e:
            return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
        except Exception as e:
            return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    return render_template("content/antecedentes/agregar_estudiante.html")


@crud_antecedentes_bp.route("/listado_estudiantesante", methods=["POST"])
def listado_estudiantesante():
    print("Ruta /prueba  llega a ruta listado_estudiantesfamilia")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])
    
    gestion = data['gestion']
    establecimiento = data['establecimiento']
  

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        print(""" select e.id_estudiante,e.nombre_completo,e.rut,e.fecnacimiento, 
        e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.id_estudiante 
        inner join establecimiento b on a.id_establecimiento =b.id_establecimiento 
        where a.id_establecimiento= %s and a.gestion=%s and e.estado=1 """ % (repr(establecimiento), repr(gestion)))

        cursor.execute("""select e.id_estudiante,e.nombre_completo,e.rutdv,e.fecnacimiento, 
        e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.id_estudiante 
        inner join establecimiento b on a.id_establecimiento =b.id_establecimiento 
        where a.id_establecimiento= %s and a.gestion=%s and e.estado=1 """, (establecimiento, gestion))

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