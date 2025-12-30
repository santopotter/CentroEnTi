from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date, datetime
pda_bp = Blueprint("pda", __name__)


@pda_bp.route("/pda/ver/<int:id>")
def ver_pda(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     select e.id_estudiante, e.nombre_completo,e.rutdv, p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2,p.educador_diferencial,    p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and p.estado=1 """ % (repr(id)))

    cursor.execute("""   select e.id_estudiante, e.nombre_completo,e.rutdv,p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2,p.educador_diferencial,    p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and p.estado=1 """, (id,))
    pda = cursor.fetchone()
    print(pda)
    if pda:
        print("Resultado de la consulta:", pda)
    else:
        print("No se encontró ningún valoracion con ese ID.")

    return render_template("content/pda/ver_pda.html", pda=pda)

@pda_bp.route("/pda/verifica/<int:id>")
def verifica_pda(id):
    conn = g.db
    cursor = conn.cursor()
    print("entra a verifica")
    cursor.execute("""  
    select e.id_estudiante, e.nombre_completo,e.rutdv, p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2, p.educador_diferencial,   p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and e.estado=1""" , (id,))
    pda = cursor.fetchone()

    if pda:
        print("Resultado de la consulta:", pda)
    else:
        print("No se encontró ningún estudiante con ese ID.")
    return jsonify({"existe": bool(pda)})

# solo lee los datos de valoracion y muestra en el modal
@pda_bp.route("/pda/editar/<int:id>")
def editar_pda(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante, e.nombre_completo,e.rutdv,p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2, p.educador_diferencial,   p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and p.estado=1"""  % (repr(id)))

    cursor.execute(""" select e.id_estudiante, e.nombre_completo,e.rutdv,p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2, p.educador_diferencial,  p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and p.estado=1""", (id,))
    pda = cursor.fetchone()
    
    if pda:
        print("Resultado de la consulta:", pda)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/pda/editar_pda.html", pda=pda) 

# en crud_estudienates.js
@pda_bp.route("/pda/editarlo", methods=["POST"])
def editarlo_pda():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("llega a update de la tabla de  valoracion")

    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    id=data["id_estudiante"]
    gestion = data['gestion']
    semestre = data['semestre']
    profesor_jefe = data['profesor_jefe']
    profesion1 = data['profesion1']
    asistente_aula = data['asistente_aula']
    profesion2 = data['profesion2']
    educador_diferencial=data['educador_diferencial']
    horario_aula = data['horario_aula']
    horario_recursos = data['horario_recursos']
    tipo_apoyo = data['tipo_apoyo']
    psicologo = data['psicologo']
    horariopsi = data['horariopsi']
    tipo_apoyo_psi = data['tipo_apoyo_psi']
    fonoaudiologo = data['fonoaudiologo']
    horariofono = data['horariofono']
    tipo_apoyo_fono = data['tipo_apoyo_fono']
    tocupacional = data['tocupacional']
    horariotocup = data['horariotocup']
    tipo_apoyo_tocup = data['tipo_apoyo_tocup']
    pre_informacion = data['pre_informacion']
    forma_respuesta = data['forma_respuesta']
    entorno = data['entorno']
    org_th = data['org_th']
    grad_niv_comp = data['grad_niv_comp']
    prio_obj = data['prio_obj']
    temporalizacion = data['temporalizacion']
    enriquecimiento = data['enriquecimiento']
    eliminacion = data['eliminacion']
    cursor.execute("""
UPDATE pda e  
SET 
    e.gestion = %s,
    e.semestre = %s,
    e.profesor_jefe = %s,
    e.profesion1 = %s,
    e.asistente_aula = %s,
    e.profesion2 = %s,
    e.educador_diferencial = %s,
    e.horario_aula = %s,
    e.horario_recursos = %s,
    e.tipo_apoyo = %s,
    e.psicologo = %s,
    e.horariopsi = %s,
    e.tipo_apoyo_psi = %s,
    e.fonoaudiologo = %s,
    e.horariofono = %s,
    e.tipo_apoyo_fono = %s,
    e.tocupacional = %s,
    e.horariotocup = %s,
    e.tipo_apoyo_tocup = %s,
    e.pre_informacion = %s,
    e.forma_respuesta = %s,
    e.entorno = %s,
    e.org_th = %s,
    e.grad_niv_comp = %s,
    e.prio_obj = %s,
    e.temporalizacion = %s,
    e.enriquecimiento = %s,
    e.eliminacion = %s
WHERE 
    e.id_estudiante = %s
    AND e.estado = 1;
    """, (gestion, semestre, profesor_jefe, profesion1, asistente_aula, profesion2, educador_diferencial,
            horario_aula, horario_recursos, tipo_apoyo, psicologo, horariopsi, tipo_apoyo_psi,
            fonoaudiologo, horariofono, tipo_apoyo_fono, tocupacional   , horariotocup,
            tipo_apoyo_tocup, pre_informacion, forma_respuesta, entorno, org_th, grad_niv_comp,
            prio_obj, temporalizacion, enriquecimiento, eliminacion, id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})


@pda_bp.route("/pda/eliminar/<int:id>", methods=["POST"])
def eliminar_pda(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE pda e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE pda e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})


# solo lee los datos de antecedentes y muestra en el modal
@pda_bp.route("/pda/agregar/<int:id>")
def agregar_pda(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante, e.nombre_completo,e.rutdv,p.gestion, p.semestre, p.profesor_jefe, p.profesion1, p.asistente_aula,
    p.profesion2,    p.horario_aula,     p.horario_recursos, p.tipo_apoyo,p. psicologo, p.horariopsi, p.tipo_apoyo_psi,  fonoaudiologo,
    p.horariofono,p.tipo_apoyo_fono, p.tocupacional, p.horariotocup, p.tipo_apoyo_tocup, p.pre_informacion ,p.forma_respuesta,  p.entorno,p.org_th,  
    p.grad_niv_comp,  p.prio_obj,  p.temporalizacion,  p.enriquecimiento,  p.eliminacion
    from centroenti.estudiante e inner join centroenti.pda p 
    on e.id_estudiante=p.id_estudiante  WHERE e.id_estudiante = %s and a.estado=1 """  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante, e.nombre_completo,e.rutdv from estudiante e  WHERE e.id_estudiante = %s and e.estado=1 """, (id,))
    pda = cursor.fetchone()
    print(pda)
    if pda:
        print("Resultado de la consulta valoracion:", pda)
    else:
        print("No se encontró datos valoracion del  estudiante con ese ID.")

    return render_template("content/pda/agregar_pda.html", pda=pda) 


@pda_bp.route("/pda/agregarlo", methods=["GET", "POST"])
def agregarlo_pda():
    print("Ruta /prueba  llega a ruta agregar valoraciones")
  
    if request.method == "POST":
        print("Conexión activa:", g.get('db', None))
        data = request.get_json()
        print(data)
        id_estudiante=data["id_estudiante"]
        gestion = data['gestion']
        semestre = data['semestre']
        profesor_jefe = data['profesor_jefe']
        profesion1 = data['profesion1']
        asistente_aula = data['asistente_aula']
        profesion2 = data['profesion2']
        educador_diferencial=data['educador_diferencial']
        horario_aula = data['horario_aula']
        horario_recursos = data['horario_recursos']
        tipo_apoyo = data['tipo_apoyo']
        psicologo = data['psicologo']
        horariopsi = data['horariopsi']
        tipo_apoyo_psi = data['tipo_apoyo_psi']
        fonoaudiologo = data['fonoaudiologo']
        horariofono = data['horariofono']
        tipo_apoyo_fono = data['tipo_apoyo_fono']
        tocupacional = data['tocupacional']
        horariotocup = data['horariotocup']
        tipo_apoyo_tocup = data['tipo_apoyo_tocup']
        pre_informacion = data['pre_informacion']
        forma_respuesta = data['forma_respuesta']
        entorno = data['entorno']
        org_th = data['org_th']
        grad_niv_comp = data['grad_niv_comp']
        prio_obj = data['prio_obj']
        temporalizacion = data['temporalizacion']
        enriquecimiento = data['enriquecimiento']
        eliminacion = data['eliminacion']
        fechacrea = date.today()
        gestion=str(fechacrea.year)
        print(data)
        try:
            conn = pymysql.connect(**current_app.config["DB_CONFIG"])
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            print("Consulta SQL:")
            cursor.execute("""
                INSERT INTO pda (
                    gestion,
                    semestre,
                    profesor_jefe,
                    profesion1,
                    asistente_aula,
                    profesion2,
                    educador_diferencial,
                    horario_aula,
                    horario_recursos,
                    tipo_apoyo,
                    psicologo,
                    horariopsi,
                    tipo_apoyo_psi,
                    fonoaudiologo,
                    horariofono,
                    tipo_apoyo_fono,
                    tocupacional,
                    horariotocup,
                    tipo_apoyo_tocup,
                    pre_informacion,
                    forma_respuesta,
                    entorno,
                    org_th,
                    grad_niv_comp,
                    prio_obj,
                    temporalizacion,
                    enriquecimiento,
                    eliminacion,
                    id_estudiante,
                    estado
                    
                )
                VALUES (
                    %s, %s, %s, %s, %s,%s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,%s,1
                    
                );
                """, (gestion, semestre, profesor_jefe, profesion1, asistente_aula,
                    profesion2, educador_diferencial, horario_aula, horario_recursos, tipo_apoyo, psicologo,
                    horariopsi, tipo_apoyo_psi, fonoaudiologo, horariofono, tipo_apoyo_fono,
                    tocupacional, horariotocup, tipo_apoyo_tocup, pre_informacion
                    , forma_respuesta, entorno, org_th, grad_niv_comp, prio_obj,
                    temporalizacion, enriquecimiento, eliminacion, id_estudiante))
            conn.commit()
        
            id_insertado = cursor.lastrowid
            print("Se insertó datos de valoracion con ID:", id_insertado)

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



@pda_bp.route("/listado_estudiantespda", methods=["POST"])
def listado_estudiantespda():
    year_actual = datetime.now().year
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

        cursor.execute("""
            SELECT 
                e.id_estudiante,
                e.nombre_completo,
                e.rut,
                e.fecnacimiento,
                e.nacionalidad
            FROM estudiante e
            INNER JOIN registro a ON a.id_estudiante = e.id_estudiante
            INNER JOIN establecimiento b ON a.id_establecimiento = b.id_establecimiento
            WHERE a.id_establecimiento = %s
              AND a.gestion = %s
              AND e.estado = 1
              group by e.id_estudiante
        """, (establecimiento, year_actual))

        pda = cursor.fetchall()
        conn.close()
  
        if pda:
            print("estudiantes:",pda)
            return jsonify({"status": "ok", "valoraciones": pda})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500