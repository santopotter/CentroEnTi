from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date
crud_estudiantes_bp = Blueprint("crud_estudiantes", __name__)
#no se utiliza
""" @crud_estudiantes_bp.route("/configuracion/estudiantes")
def listado_estudiantespost():
    print("Ruta /prueba  llega a ruta listado_estudiantespost")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])
    print(data['curso'])
    establecimiento = data['establecimiento']
    curso = data['curso']

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(f"select e.id_estudiante,e.nombre_completo,e.rut,e.fecnacimiento,e.nacionalidad from estudiante e inner join registro a on a.id_estudiante = e.rut inner join establecimiento b on a.id_establecimiento =b.id_establecimiento inner join curso c on a.id_curso= c.id_curso where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'")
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
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500 """

@crud_estudiantes_bp.route("/estudiantes/ver/<int:id>")
def ver_estudiante(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" SELECT e.id_estudiante, e.nombre_completo, e.rut, e.rutdv, e.fecnacimiento,
    e.nacionalidad, e.junaeb, f.id_familia, f.nomapoderado1, f.nomapoderado2,
    f.participacion, f.puntuacion, f.aspectoimportante, f.aspectopaternal
    FROM estudiante e INNER JOIN familia f
    ON e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """ % (repr(id)))

    cursor.execute("""  
    SELECT e.id_estudiante, e.nombre_completo, e.nombre, e.rut, e.rutdv, e.fecnacimiento,
    e.nacionalidad, e.junaeb, f.id_familia, f.nomapoderado1, f.nomapoderado2,
    f.participacion, f.puntuacion, f.aspectoimportante, f.aspectopaternal
    FROM estudiante AS e INNER JOIN familia AS f
    ON e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s""", (id,))
    estudiante = cursor.fetchone()
    
    if estudiante:
        print("Resultado de la consulta:", estudiante)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    

    return render_template("content/estudiantes/ver_estudiante.html", estudiante=estudiante)

@crud_estudiantes_bp.route("/estudiantes/editar/<int:id>")
def editar_estudiante(id):
    conn = g.db
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estudiante WHERE id_estudiante = %s", (id,))
    estudiante = cursor.fetchone()
    
    if estudiante:
        print("Resultado de la consulta:", estudiante)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/estudiantes/editar_estudiante.html", estudiante=estudiante) 

# en crud_estudienates.js
@crud_estudiantes_bp.route("/estudiantes/editarlo", methods=["POST"])
def editarlo_estudiante():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    id=data["id_estudiante"]
    nombre = data["nombrecompleto"]
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)
    fecnac = data["fecnacimiento"]
    junaeb=data["junaebswitch"]
    cursor.execute("""
        UPDATE estudiante e  
        SET e.nombre_completo=%s, e.rut=%s,  e.rutdv=%s,e.fecnacimiento=%s, e.junaeb=%s
        WHERE e.id_estudiante=%s 
    """, (nombre, rut, rutdv, fecnac, junaeb, id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})


@crud_estudiantes_bp.route("/estudiantes/eliminar/<int:id>", methods=["POST"])
def eliminar_estudiante(id):
    print("entra a eliminar datos acstudiante")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE estudiante e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE estudiante e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})


@crud_estudiantes_bp.route("/estudiantes/agregar", methods=["GET", "POST"])
def agregar_estudiante():
    print("Ruta /prueba  llega a ruta agregar estudiante")
  
    if request.method == "POST":
        print("Conexión activa:", g.get('db', None))
        data = request.get_json()
        print(data)
        nombre = data["nombrecompleto"]
        rutdv = data["rut"]
        cad= rutdv[:-2]
        rut = int(cad)
        fecnac = data["fecnacimiento"]
        nacionalidad = data["idnacionalidad"]
        junaeb=data["junaebswitch"]
    
        fechacrea = date.today()
        gestion=str(fechacrea.year)
 
        apoderado1=data["apoderado1"]
        apoderado2=data["apoderado2"]
        participacion=data["participacion"]
        puntuacion=data["puntuacion"]
        aimportante=data["aimportante"]
        aparental=data["aparental"]
        print(apoderado1)
        print(apoderado2)
        print(participacion)
        print(puntuacion)
        print(aimportante)
        print(aparental)
        try:
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO estudiante (nombre_completo, rut, rutdv,fecnacimiento, feccreacion,nacionalidad,junaeb, estado)
                VALUES (%s, %s,  %s,%s, %s, %s,%s, 1)
                """, (nombre, rut, rutdv,fecnac, fechacrea,nacionalidad,junaeb))
            conn.commit()
        
            id_insertado = cursor.lastrowid
            print("Se insertó el estudiante con ID:", id_insertado)
            print(""" INSERT INTO familia (id_estudiante, nomapoderado1, nomapoderado2, gestion, participacion, puntuacion, aspectoimportante, aspectopaternal)
            VALUES (%s, %s,  %s,%s, %s, %s,%s, %s) """ % (repr(id_insertado), repr(apoderado1), repr(apoderado2), repr(gestion), repr(participacion), repr(puntuacion),repr(aimportante),repr(aparental)))


            cursor.execute("""
                INSERT INTO familia (id_estudiante, nomapoderado1, nomapoderado2, gestion, participacion, puntuacion, aspectoimportante, aspectopaternal)
                VALUES (%s, %s,  %s,%s, %s, %s,%s, %s)
                """, (id_insertado, apoderado1, apoderado2,gestion, participacion,puntuacion,aimportante,aparental))
            conn.commit()
            id_insertado2 = cursor.lastrowid
            print("Se insertó el familia con ID:", id_insertado2)

            conn.close()
            return jsonify({"status": "ok"})

        except MySQLError as e:
            return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
        except Exception as e:
            return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    return render_template("content/estudiantes/agregar_estudiante.html")