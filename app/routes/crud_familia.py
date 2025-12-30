from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date
crud_familia_bp = Blueprint("crud_familia", __name__)


@crud_familia_bp.route("/familia/ver/<int:id>")
def ver_familia(id):
    conn = g.db
    cursor = conn.cursor()
 
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1 """ % (repr(id)))

    cursor.execute("""  
    select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.participacion_b,
    f.puntuacion_b,f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante 
    WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()
    
    if familia:
        print("Resultado de la consulta:", familia)
    else:
        print("No se encontró ningún datos de familia de estudiante con ese ID.")

    return render_template("content/familia/ver_familia.html", familia=familia)



@crud_familia_bp.route("/familia/verifica/<int:id>")
def verifica_familia(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1 """ % (repr(id)))

    cursor.execute("""  
    select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()
    
    if familia:
        print("Resultado de la consulta:", familia)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    return jsonify({"existe": bool(familia)})

# solo lee los datos de antecedentes y muestra en el modal
@crud_familia_bp.route("/familia/editar/<int:id>")
def editar_familia(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1 """  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.participacion_b,
    f.puntuacion_b ,f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()
    
    if familia:
        print("Resultado de la consulta familia:", familia)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/familia/editar_familia.html", familia=familia) 

# en crud_estudienates.js
@crud_familia_bp.route("/familia/editarlo", methods=["POST"])
def editarlo_familia():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("llega a update de la tabla de  familia")

    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    id=data["id_estudiante"]
    idfam=data["id_familia"]
    nomapoderado1=data["nomapoderado1"]  
    nomapoderado2 = data["nomapoderado2"]
    participacion = data["participacion"]
    puntuacion=data["puntuacion"]
    participacion_b=data["participacion_b"]
    puntuacion_b=data["puntuacion_b"]
    aimportante = data["aimportante"]
    aparental=data["aparental"] 
    cursor.execute("""
        UPDATE familia e  
        SET e.nomapoderado1=%s, e.nomapoderado2=%s,  e.participacion=%s,e.puntuacion=%s,e.participacion_b=%s,e.puntuacion_b=%s,e.aspectoimportante=%s,e.aspectopaternal=%s
        WHERE e.id_familia=%s and e.id_estudiante=%s 
    """, (nomapoderado1, nomapoderado2, participacion, puntuacion,participacion_b, puntuacion_b, aimportante,aparental,idfam,id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})

@crud_familia_bp.route("/familia/eliminar/<int:id>", methods=["POST"])
def eliminar_familia(id):
    print("entra a eliminar datos de familia de estudiante")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Conexión activa:", g.get('db', None))
    cursor.execute(""" select f.id_familia
        from centroenti.estudiante e inner join centroenti.familia f 
        on e.id_estudiante=f.id_estudiante
        WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()

    print(""" DELETE FROM familia  WHERE id_familia  = %s """ % (repr(id)))
    cursor.execute(""" DELETE FROM familia WHERE id_familia =%s  """, (id))
    conn.commit()  
    return jsonify({"status": "ok"})



@crud_familia_bp.route("/familia/verificaid/<int:id>")
def verificaid_familia(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s and e.estado=1 """ % (repr(id)))

    cursor.execute("""  
    select e.id_estudiante,e.nombre_completo,e.rutdv, 
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion,
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e inner join centroenti.familia f 
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()
    
    if familia:
        return jsonify({"id_familia": familia["id_familia"]})
    else:
        return jsonify({"id_familia": None})

# solo lee los datos de antecedentes y muestra en el modal
@crud_familia_bp.route("/familia/agregar/<int:id>")
def agregar_familia(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante, e.nombre_completo, e.rut, e.rutdv,
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion, 
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e
    left join centroenti.familia f
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante, e.nombre_completo, e.rut, e.rutdv,
    f.id_familia, f.nomapoderado1, f.nomapoderado2, f.participacion, 
    f.puntuacion, f.aspectoimportante, f.aspectopaternal
    from centroenti.estudiante e
    left join centroenti.familia f
    on e.id_estudiante=f.id_estudiante
    WHERE e.id_estudiante = %s """, (id,))
    familia = cursor.fetchone()
    print(familia)
    if familia:
        print("Resultado de la consulta:", familia)
    else:
        print("No se encontró datos familiares del  estudiante con ese ID.")

    return render_template("content/familia/agregar_familia.html", familia=familia) 

@crud_familia_bp.route("/familia/agregarlo", methods=["GET", "POST"])
def agregarlo_familia():
    print("Ruta /prueba  llega a ruta agregarlos familia")

    if request.method == "POST":
        print("Conexión activa:", g.get('db', None))
        data = request.get_json()
        print(data)
        id_estudiante = data["id_estudiante"]
        rutdv = data["rut"]
        nomapoderado1 = data["nomapoderado1"]
        nomapoderado2 = data["nomapoderado2"]
        participacion = data["participacion"]
        puntuacion = data["puntuacion"]
        aimportante = data["aimportante"]
        aparental = data["aparental"]
    
        fechacrea = date.today()
        gestion=str(fechacrea.year)
 
        try:
            cad = rutdv.split('-')[0].replace('.', '')  # '27.390.774-4' → '27390774'
            rut = int(cad)
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO familia (id_estudiante, nomapoderado1, nomapoderado2, gestion, participacion, puntuacion, aspectoimportante, aspectopaternal)
                VALUES (%s, %s,%s, %s, %s,%s, %s,%s)
                """, (id_estudiante, nomapoderado1,nomapoderado2,gestion, participacion,puntuacion,aimportante ,aparental  ))
            conn.commit()
        
            id_insertado = cursor.lastrowid
            print("Se insertó datos de familia con ID:", id_insertado)

            conn.close()
            return jsonify({"status": "ok"})

        except MySQLError as e:
            import traceback
            traceback.print_exc()
            return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

            
   

@crud_familia_bp.route("/listado_estudiantesfamilia", methods=["POST"])
def listado_estudiantesfamilia():
    print("Ruta /prueba  llega a ruta listado_estudiantesfamilia")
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
        
        
@crud_familia_bp.route("/listado_estudiantesfamiliages", methods=["POST"])
def listado_estudiantesfamiliages():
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