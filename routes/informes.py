from flask import Blueprint, render_template
from flask import Blueprint,g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
import os
from flask import current_app
from docxtpl import DocxTemplate
from datetime import datetime
import unicodedata
import re
import subprocess

informes_bp = Blueprint("informes", __name__)
def normalizar_nombre(nombre):
    nombre = unicodedata.normalize('NFKD', nombre).encode('ASCII', 'ignore').decode('ASCII')
    nombre = re.sub(r'\s+', '', nombre)  # elimina espacios
    nombre = re.sub(r'[^\w\-]', '', nombre)  # elimina cualquier carácter no válido
    return nombre

def convertir_a_pdf_linux(input_path, output_dir):
    try:
        subprocess.run([
            "libreoffice",
            "--headless",
            "--convert-to", "pdf",
            "--outdir", output_dir,
            input_path
        ], check=True)
        output_path = os.path.join(output_dir, os.path.splitext(os.path.basename(input_path))[0] + ".pdf")
        return output_path if os.path.exists(output_path) else None
    except Exception as e:
        print("Error al convertir a PDF:", e)
        return None

@informes_bp.route("/lista_informes", methods=["POST"])
def lista_informes():
    print("Ruta /prueba lista_informes")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    print(data['establecimiento'])

    establecimiento = data['establecimiento']
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cad=f"SELECT id_plantilla, codigo, nombre_informe, titulo_informe, nombre_plantilla, nombre_archivo, id_establecimiento, estado FROM plantillas_informes where id_establecimiento ='{establecimiento}' "
        print(cad)
        cursor.execute(f"SELECT id_plantilla, codigo, nombre_informe, titulo_informe, nombre_plantilla, nombre_archivo, id_establecimiento, estado FROM plantillas_informes where id_establecimiento='{establecimiento}'")
        informes = cursor.fetchall()
        print(informes)
        conn.close()
        if informes:
            print("informe:",informes)
            return jsonify({"status": "ok", "informes": informes})
        else:
            print("informe:",informes)
            return jsonify({"status": "error", "mensaje": "no existen datos"}), 401

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    
 

@informes_bp.route("/genera_informe", methods=["POST"])
def genera_informe():
    print("Ruta /prueba genera_informe")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    establecimiento = data['establecimiento']
    codigo=data['codigoinforme']
    try:
        print("llega aqui")
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        cursor.execute(f"SELECT titulo_informe, nombre_plantilla, nombre_archivo FROM plantillas_informes WHERE id_establecimiento = '{establecimiento}' AND codigo = '{codigo}' AND estado=1 ")
        archivo = cursor.fetchall()
       
        conn.close()
        if archivo:
            print("archivo:",archivo)
            titulo_informe = archivo[0]['titulo_informe']
            nombre_plantilla = archivo[0]['nombre_plantilla']
            nombre_archivo = archivo[0]['nombre_archivo']
            archivogenerado=generar_archivo(titulo_informe,nombre_plantilla,nombre_archivo,data)
            print(archivogenerado)
            if archivogenerado:
                return jsonify({
                    "ruta": url_for('static', filename=f"informes/{archivogenerado}")
                })
            else:
                return jsonify({"error": "No se pudo generar el informe"}), 500
        else:
            return jsonify({"status": "error", "mensaje": "no existen nombre_archivo"}), 401

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    
def generar_archivo(titulo_informe,nombre_plantilla,nombre_archivo,data):
    print("titulo_informe:", titulo_informe)
    print("Plantilla:", nombre_plantilla)
    print("nombre_archivo:", nombre_archivo)

    print("Establecimiento:", data['establecimiento'])
    print("fecha articulacion:", data['fecha_articulacion'])
    # Recuperar datos
    datosestudiante = recuperar_datos(data)
    """    
    if datosestudiante["status"] == "ok":
        print(datosestudiante["datos"][0]) 
    else:
        print("Error:", datosestudiante["mensaje"])
    """
    registro=datosestudiante["datos"][0]
    nombre_estudiante=(registro['nombre_completo']).replace(" ","")
    print(nombre_estudiante)
    
    datos_profesionales= recuperar_datos_profesionales(data['establecimiento'])
    especialistas=datos_profesionales["especialista"][0]
    print(especialistas)
    print(especialistas["nombre_completo"])
    # Directorios base
    # Asumiendo este archivo está en /var/www/mi_app_centroenti/app
    APP_DIR = os.path.dirname(os.path.abspath(__file__))  # /var/www/mi_app_centroenti/app
    PROYECTO_DIR = os.path.dirname(APP_DIR)               # /var/www/mi_app_centroenti
    RUTA_STATIC_INFORMES = os.path.join(PROYECTO_DIR, "static", "informes")
    os.makedirs(RUTA_STATIC_INFORMES, exist_ok=True)

    # Ruta de plantilla
    ruta_plantilla = os.path.join(PROYECTO_DIR, "plantillas", nombre_plantilla)
    print(ruta_plantilla)
    if not os.path.exists(ruta_plantilla):
        print("La plantilla no existe:", ruta_plantilla)
        return None

    try:
        doc = DocxTemplate(ruta_plantilla)
        print("Plantilla cargada correctamente")
    except Exception as e:
        print(" Error al cargar la plantilla:", e)
        return None

    antecedentes_id_antecedentes = registro.get('antecedentes.id_antecedentes', '')
    antecedentes_gestion = registro.get('antecedentes.gestion', '')
    antecedentes_id_estudiante = registro.get('antecedentes.id_estudiante', '')
    antecedentes_rut = registro.get('antecedentes.rut', '')
    antecedentes_cn = registro.get('antecedentes.cn', '')
    antecedentes_fecautorizacion = registro.get('antecedentes.fecautorizacion', '')
    antecedentes_fecanamnesis = registro.get('antecedentes.fecanamnesis', '')
    antecedentes_anamnesis = registro.get('antecedentes.anamnesis', '')
    antecedentes_estado = registro.get('antecedentes.estado', '')
    curso_id_curso = registro.get('curso.id_curso', '')
    curso_sigla = registro.get('curso.sigla', '')
    curso_descripcion = registro.get('curso.descripcion', '')
    curso_id_establecimiento = registro.get('curso.id_establecimiento', '')
    curso_responsable = registro.get('curso.responsable', '')
    curso_fcreacion = registro.get('curso.fcreacion', '')
    curso_finicio = registro.get('curso.finicio', '')
    curso_usuarioregistro = registro.get('curso.usuarioregistro', '')
    establecimiento_id_establecimiento = registro.get('establecimiento.id_establecimiento', '')
    establecimiento_nombre = registro.get('establecimiento.nombre', '')
    establecimiento_direccion = registro.get('establecimiento.direccion', '')
    establecimiento_comuna = registro.get('establecimiento.comuna', '')
    establecimiento_rut = registro.get('establecimiento.rut', '')
    establecimiento_email = registro.get('establecimiento.email', '')
    establecimiento_numcelular = registro.get('establecimiento.numcelular', '')
    establecimiento_representante = registro.get('establecimiento.representante', '')
    establecimiento_feccreacion = registro.get('establecimiento.feccreacion', '')
    establecimiento_rbd = registro.get('establecimiento.rbd', '')    
    establecimiento_par_estado = registro.get('establecimiento.par_estado', '')
    estudiante_id_estudiante = registro.get('estudiante.id_estudiante', '')
    estudiante_nombre_completo = registro.get('estudiante.nombre_completo', '')
    estudiante_nombre = registro.get('estudiante.nombre', '')
    estudiante_rut = registro.get('estudiante.rut', '')
    estudiante_rutdv = registro.get('estudiante.rutdv', '')
    estudiante_fecnacimiento = registro.get('estudiante.fecnacimiento', '')
    estudiante_nee = registro.get('estudiante.nee', '')
    estudiante_repitencia = registro.get('estudiante.repitencia', '')
    estudiante_foto = registro.get('estudiante.foto', '')
    estudiante_email = registro.get('estudiante.email', '')
    estudiante_numcelular = registro.get('estudiante.numcelular', '')
    estudiante_feccreacion = registro.get('estudiante.feccreacion', '')
    estudiante_nacionalidad = registro.get('estudiante.nacionalidad', '')
    estudiante_junaeb = registro.get('estudiante.junaeb', '')
    estudiante_estado = registro.get('estudiante.estado', '')
    evaluacion_adir_id_adir = registro.get('evaluacion_adir.id_adir', '')
    evaluacion_adir_id_estudiante = registro.get('evaluacion_adir.id_estudiante', '')
    evaluacion_adir_gestion = registro.get('evaluacion_adir.gestion', '')
    evaluacion_adir_semestre = registro.get('evaluacion_adir.semestre', '')
    evaluacion_adir_rutdv = registro.get('evaluacion_adir.rutdv', '')
    evaluacion_adir_rut_evaluador = registro.get('evaluacion_adir.rut_evaluador', '')
    evaluacion_adir_fecha_evaluacion = registro.get('evaluacion_adir.fecha_evaluacion', '')
    evaluacion_adir_resultado = registro.get('evaluacion_adir.resultado', '')
    evaluacion_adir_observacion = registro.get('evaluacion_adir.observacion', '')
    evaluacion_adir_analisis = registro.get('evaluacion_adir.analisis', '')
    evaluacion_adir_conclusion = registro.get('evaluacion_adir.conclusion', '')
    evaluacion_adir_estado = registro.get('evaluacion_adir.estado', '')
    evaluacion_adir_estado_eva = registro.get('evaluacion_adir.estado_eva', '')
    evaluacion_adir_corte_int = registro.get('evaluacion_adir.corte_int', '')
    evaluacion_adir_algor_int = registro.get('evaluacion_adir.algor_int', '')
    evaluacion_adir_corte_com = registro.get('evaluacion_adir.corte_com', '')
    evaluacion_adir_algor_com = registro.get('evaluacion_adir.algor_com', '')
    evaluacion_adir_corte_con = registro.get('evaluacion_adir.corte_con', '')
    evaluacion_adir_algor_con = registro.get('evaluacion_adir.algor_con', '')
    evaluacion_adir_corte_alt = registro.get('evaluacion_adir.corte_alt', '')
    evaluacion_adir_algor_alt = registro.get('evaluacion_adir.algor_alt', '')
    evaluacion_ados_id_ados = registro.get('evaluacion_ados.id_ados', '')
    evaluacion_ados_gestion = registro.get('evaluacion_ados.gestion', '')
    evaluacion_ados_id_estudiante = registro.get('evaluacion_ados.id_estudiante', '')
    evaluacion_ados_semestre = registro.get('evaluacion_ados.semestre', '')
    evaluacion_ados_rutdv = registro.get('evaluacion_ados.rutdv', '')
    evaluacion_ados_rut_evaluador = registro.get('evaluacion_ados.rut_evaluador', '')
    evaluacion_ados_fecha_evaluacion = registro.get('evaluacion_ados.fecha_evaluacion', '')
    evaluacion_ados_resultado = registro.get('evaluacion_ados.resultado', '')
    evaluacion_ados_observacion = registro.get('evaluacion_ados.observacion', '')
    evaluacion_ados_analisis = registro.get('evaluacion_ados.analisis', '')
    evaluacion_ados_conclusion = registro.get('evaluacion_ados.conclusion', '')
    evaluacion_ados_estado = registro.get('evaluacion_ados.estado', '')
    evaluacion_ados_estado_eva = registro.get('evaluacion_ados.estado_eva', '')
    evaluacion_ados_afesoc_com = registro.get('evaluacion_ados.afesoc_com', '')
    evaluacion_ados_afecsoc_inter = registro.get('evaluacion_ados.afecsoc_inter', '')
    evaluacion_ados_compor_res = registro.get('evaluacion_ados.compor_res', '')
    evaluacion_ados_punt_glob = registro.get('evaluacion_ados.punt_glob', '')
    evaluacion_ados_edad_crono = registro.get('evaluacion_ados.edad_crono', '')
    evaluacion_fonoaudio_id_eval_fonoaudio = registro.get('evaluacion_fonoaudio.id_eval_fonoaudio', '')
    evaluacion_fonoaudio_id_estudiante = registro.get('evaluacion_fonoaudio.id_estudiante', '')
    evaluacion_fonoaudio_rutdv = registro.get('evaluacion_fonoaudio.rutdv', '')
    evaluacion_fonoaudio_rut_evaluador = registro.get('evaluacion_fonoaudio.rut_evaluador', '')
    evaluacion_fonoaudio_gestion = registro.get('evaluacion_fonoaudio.gestion', '')
    evaluacion_fonoaudio_fecha_proceso = registro.get('evaluacion_fonoaudio.fecha_proceso', '')
    evaluacion_fonoaudio_semestre = registro.get('evaluacion_fonoaudio.semestre', '')
    evaluacion_fonoaudio_fecha_diagnostico = registro.get('evaluacion_fonoaudio.fecha_diagnostico', '')
    evaluacion_fonoaudio_tipoevaluacion = registro.get('evaluacion_fonoaudio.tipoevaluacion', '')
    evaluacion_fonoaudio_par_reev = registro.get('evaluacion_fonoaudio.par_reev', '')
    evaluacion_fonoaudio_par_teprosif = registro.get('evaluacion_fonoaudio.par_teprosif', '')
    evaluacion_fonoaudio_par_tecal = registro.get('evaluacion_fonoaudio.par_tecal', '')
    evaluacion_fonoaudio_par_stsgr = registro.get('evaluacion_fonoaudio.par_stsgr', '')
    evaluacion_fonoaudio_par_stsge = registro.get('evaluacion_fonoaudio.par_stsge', '')
    evaluacion_fonoaudio_par_idtel = registro.get('evaluacion_fonoaudio.par_idtel', '')
    evaluacion_fonoaudio_teprosif_infde = registro.get('evaluacion_fonoaudio.teprosif_infde', '')
    evaluacion_fonoaudio_teprosif_infpun = registro.get('evaluacion_fonoaudio.teprosif_infpun', '')
    evaluacion_fonoaudio_teprosif_infren = registro.get('evaluacion_fonoaudio.teprosif_infren', '')
    evaluacion_fonoaudio_tecal_global_infde = registro.get('evaluacion_fonoaudio.tecal_global_infde', '')
    evaluacion_fonoaudio_tecal_global_infpunt = registro.get('evaluacion_fonoaudio.tecal_global_infpunt', '')
    evaluacion_fonoaudio_tecal_global_infren = registro.get('evaluacion_fonoaudio.tecal_global_infren', '')
    evaluacion_fonoaudio_tecal_voc_infde = registro.get('evaluacion_fonoaudio.tecal_voc_infde', '')
    evaluacion_fonoaudio_tecal_voc_infpunt = registro.get('evaluacion_fonoaudio.tecal_voc_infpunt', '')
    evaluacion_fonoaudio_tecal_voc_infren = registro.get('evaluacion_fonoaudio.tecal_voc_infren', '')
    evaluacion_fonoaudio_tecal_morf_infde = registro.get('evaluacion_fonoaudio.tecal_morf_infde', '')
    evaluacion_fonoaudio_tecal_morf_infpunt = registro.get('evaluacion_fonoaudio.tecal_morf_infpunt', '')
    evaluacion_fonoaudio_tecal_morf_infren = registro.get('evaluacion_fonoaudio.tecal_morf_infren', '')
    evaluacion_fonoaudio_tecal_sint_infde = registro.get('evaluacion_fonoaudio.tecal_sint_infde', '')
    evaluacion_fonoaudio_tecal_sint_infpunt = registro.get('evaluacion_fonoaudio.tecal_sint_infpunt', '')
    evaluacion_fonoaudio_tecal_sint_infren = registro.get('evaluacion_fonoaudio.tecal_sint_infren', '')
    evaluacion_fonoaudio_stsgr_infde = registro.get('evaluacion_fonoaudio.stsgr_infde', '')
    evaluacion_fonoaudio_stsgr_infpunt = registro.get('evaluacion_fonoaudio.stsgr_infpunt', '')
    evaluacion_fonoaudio_stsgr_infper = registro.get('evaluacion_fonoaudio.stsgr_infper', '')
    evaluacion_fonoaudio_stsgr_infren = registro.get('evaluacion_fonoaudio.stsgr_infren', '')
    evaluacion_fonoaudio_stsge_infde = registro.get('evaluacion_fonoaudio.stsge_infde', '')
    evaluacion_fonoaudio_stsge_infpunt = registro.get('evaluacion_fonoaudio.stsge_infpunt', '')
    evaluacion_fonoaudio_stsge_infper = registro.get('evaluacion_fonoaudio.stsge_infper', '')
    evaluacion_fonoaudio_stsge_infren = registro.get('evaluacion_fonoaudio.stsge_infren', '')
    evaluacion_fonoaudio_idtel1f_infpunt = registro.get('evaluacion_fonoaudio.idtel1f_infpunt', '')
    evaluacion_fonoaudio_idtel1f_infcor = registro.get('evaluacion_fonoaudio.idtel1f_infcor', '')
    evaluacion_fonoaudio_idtel1m_infpunt = registro.get('evaluacion_fonoaudio.idtel1m_infpunt', '')
    evaluacion_fonoaudio_idtel1m_infcor = registro.get('evaluacion_fonoaudio.idtel1m_infcor', '')
    evaluacion_fonoaudio_idtel1s_infpunt = registro.get('evaluacion_fonoaudio.idtel1s_infpunt', '')
    evaluacion_fonoaudio_idtel1s_infcor = registro.get('evaluacion_fonoaudio.idtel1s_infcor', '')
    evaluacion_fonoaudio_idtel1p_infpunt = registro.get('evaluacion_fonoaudio.idtel1p_infpunt', '')
    evaluacion_fonoaudio_idtel1p_infcor = registro.get('evaluacion_fonoaudio.idtel1p_infcor', '')
    evaluacion_fonoaudio_idtel1t_infpunt = registro.get('evaluacion_fonoaudio.idtel1t_infpunt', '')
    evaluacion_fonoaudio_idtel1t_infcor = registro.get('evaluacion_fonoaudio.idtel1t_infcor', '')
    evaluacion_fonoaudio_idtel1rp_infpunt = registro.get('evaluacion_fonoaudio.idtel1rp_infpunt', '')
    evaluacion_fonoaudio_idtel1rp_infcor = registro.get('evaluacion_fonoaudio.idtel1rp_infcor', '')
    evaluacion_fonoaudio_idtel1sp_infpunt = registro.get('evaluacion_fonoaudio.idtel1sp_infpunt', '')
    evaluacion_fonoaudio_idtel1sp_infcor = registro.get('evaluacion_fonoaudio.idtel1sp_infcor', '')
    evaluacion_fonoaudio_idtel1sa_infpunt = registro.get('evaluacion_fonoaudio.idtel1sa_infpunt', '')
    evaluacion_fonoaudio_idtel1sa_infcor = registro.get('evaluacion_fonoaudio.idtel1sa_infcor', '')
    evaluacion_fonoaudio_idtel1rf_infpunt = registro.get('evaluacion_fonoaudio.idtel1rf_infpunt', '')
    evaluacion_fonoaudio_idtel1rf_infcor = registro.get('evaluacion_fonoaudio.idtel1rf_infcor', '')
    evaluacion_fonoaudio_idtel1rm_infpunt = registro.get('evaluacion_fonoaudio.idtel1rm_infpunt', '')
    evaluacion_fonoaudio_idtel1rm_infcor = registro.get('evaluacion_fonoaudio.idtel1rm_infcor', '')
    evaluacion_fonoaudio_idtel1rc_infpunt = registro.get('evaluacion_fonoaudio.idtel1rc_infpunt', '')
    evaluacion_fonoaudio_idtel1trc_infcor = registro.get('evaluacion_fonoaudio.idtel1trc_infcor', '')
    evaluacion_fonoaudio_idtel1fh_infpunt = registro.get('evaluacion_fonoaudio.idtel1fh_infpunt', '')
    evaluacion_fonoaudio_idtel1fh_infcor = registro.get('evaluacion_fonoaudio.idtel1fh_infcor', '')
    evaluacion_fonoaudio_idtel1tot_infpunt = registro.get('evaluacion_fonoaudio.idtel1tot_infpunt', '')
    evaluacion_fonoaudio_idtel1tot_infcor = registro.get('evaluacion_fonoaudio.idtel1tot_infcor', '')
    evaluacion_fonoaudio_idtel2f_infpunt = registro.get('evaluacion_fonoaudio.idtel2f_infpunt', '')
    evaluacion_fonoaudio_idtel2f_infcor = registro.get('evaluacion_fonoaudio.idtel2f_infcor', '')
    evaluacion_fonoaudio_idtel2m_infpunt = registro.get('evaluacion_fonoaudio.idtel2m_infpunt', '')
    evaluacion_fonoaudio_idtel2m_infcor = registro.get('evaluacion_fonoaudio.idtel2m_infcor', '')
    evaluacion_fonoaudio_idtel2s_infpunt = registro.get('evaluacion_fonoaudio.idtel2s_infpunt', '')
    evaluacion_fonoaudio_idtel2s_infcor = registro.get('evaluacion_fonoaudio.idtel2s_infcor', '')
    evaluacion_fonoaudio_idtel2p_infpunt = registro.get('evaluacion_fonoaudio.idtel2p_infpunt', '')
    evaluacion_fonoaudio_idtel2p_infcor = registro.get('evaluacion_fonoaudio.idtel2p_infcor', '')
    evaluacion_fonoaudio_idtel2t_infpunt = registro.get('evaluacion_fonoaudio.idtel2t_infpunt', '')
    evaluacion_fonoaudio_idtel2t_infcor = registro.get('evaluacion_fonoaudio.idtel2t_infcor', '')
    evaluacion_fonoaudio_idtel2rp_infpunt = registro.get('evaluacion_fonoaudio.idtel2rp_infpunt', '')
    evaluacion_fonoaudio_idtel2rp_infcor = registro.get('evaluacion_fonoaudio.idtel2rp_infcor', '')
    evaluacion_fonoaudio_idtel2sp_infpunt = registro.get('evaluacion_fonoaudio.idtel2sp_infpunt', '')
    evaluacion_fonoaudio_idtel2sp_infcor = registro.get('evaluacion_fonoaudio.idtel2sp_infcor', '')
    evaluacion_fonoaudio_idtel2sa_infpunt = registro.get('evaluacion_fonoaudio.idtel2sa_infpunt', '')
    evaluacion_fonoaudio_idtel2sa_infcor = registro.get('evaluacion_fonoaudio.idtel2sa_infcor', '')
    evaluacion_fonoaudio_idtel2rf_infpunt = registro.get('evaluacion_fonoaudio.idtel2rf_infpunt', '')
    evaluacion_fonoaudio_idtel2rf_infcor = registro.get('evaluacion_fonoaudio.idtel2rf_infcor', '')
    evaluacion_fonoaudio_idtel2rm_infpunt = registro.get('evaluacion_fonoaudio.idtel2rm_infpunt', '')
    evaluacion_fonoaudio_idtel2rm_infcor = registro.get('evaluacion_fonoaudio.idtel2rm_infcor', '')
    evaluacion_fonoaudio_idtel2rc_infpunt = registro.get('evaluacion_fonoaudio.idtel2rc_infpunt', '')
    evaluacion_fonoaudio_idtel2trc_infcor = registro.get('evaluacion_fonoaudio.idtel2trc_infcor', '')
    evaluacion_fonoaudio_idtel2fh_infpunt = registro.get('evaluacion_fonoaudio.idtel2fh_infpunt', '')
    evaluacion_fonoaudio_idtel2fh_infcor = registro.get('evaluacion_fonoaudio.idtel2fh_infcor', '')
    evaluacion_fonoaudio_idtel2tot_infpunt = registro.get('evaluacion_fonoaudio.idtel2tot_infpunt', '')
    evaluacion_fonoaudio_idtel2tot_infcor = registro.get('evaluacion_fonoaudio.idtel2tot_infcor', '')
    evaluacion_fonoaudio_pefes1ec_infpunt = registro.get('evaluacion_fonoaudio.pefes1ec_infpunt', '')
    evaluacion_fonoaudio_pefes1ec_infcor = registro.get('evaluacion_fonoaudio.pefes1ec_infcor', '')
    evaluacion_fonoaudio_pefes1rtu_infpunt = registro.get('evaluacion_fonoaudio.pefes1rtu_infpunt', '')
    evaluacion_fonoaudio_pefes1rtu_infcor = registro.get('evaluacion_fonoaudio.pefes1rtu_infcor', '')
    evaluacion_fonoaudio_pefes1d_infpunt = registro.get('evaluacion_fonoaudio.pefes1d_infpunt', '')
    evaluacion_fonoaudio_pefes1d_infcor = registro.get('evaluacion_fonoaudio.pefes1d_infcor', '')
    evaluacion_fonoaudio_pefes1sv_infpunt = registro.get('evaluacion_fonoaudio.pefes1sv_infpunt', '')
    evaluacion_fonoaudio_pefes1sv_infcor = registro.get('evaluacion_fonoaudio.pefes1sv_infcor', '')
    evaluacion_fonoaudio_pefes1aa_infpunt = registro.get('evaluacion_fonoaudio.pefes1aa_infpunt', '')
    evaluacion_fonoaudio_pefes1aa_infcor = registro.get('evaluacion_fonoaudio.pefes1aa_infcor', '')
    evaluacion_fonoaudio_pefes1sa_infpunt = registro.get('evaluacion_fonoaudio.pefes1sa_infpunt', '')
    evaluacion_fonoaudio_pefes1sa_infcor = registro.get('evaluacion_fonoaudio.pefes1sa_infcor', '')
    evaluacion_fonoaudio_pefes1clf_infpunt = registro.get('evaluacion_fonoaudio.pefes1clf_infpunt', '')
    evaluacion_fonoaudio_pefes1clf_infcor = registro.get('evaluacion_fonoaudio.pefes1clf_infcor', '')
    evaluacion_fonoaudio_pefes1tota_infpunt = registro.get('evaluacion_fonoaudio.pefes1tota_infpunt', '')
    evaluacion_fonoaudio_pefes1tota_infcor = registro.get('evaluacion_fonoaudio.pefes1tota_infcor', '')
    evaluacion_fonoaudio_pefem1co_infpunt = registro.get('evaluacion_fonoaudio.pefem1co_infpunt', '')
    evaluacion_fonoaudio_pefem1co_infcor = registro.get('evaluacion_fonoaudio.pefem1co_infcor', '')
    evaluacion_fonoaudio_pefem1com_infpunt = registro.get('evaluacion_fonoaudio.pefem1com_infpunt', '')
    evaluacion_fonoaudio_pefem1com_infcor = registro.get('evaluacion_fonoaudio.pefem1com_infcor', '')
    evaluacion_fonoaudio_pefem1n_infpunt = registro.get('evaluacion_fonoaudio.pefem1n_infpunt', '')
    evaluacion_fonoaudio_pefem1n_infcor = registro.get('evaluacion_fonoaudio.pefem1n_infcor', '')
    evaluacion_fonoaudio_pefem1desc_infpunt = registro.get('evaluacion_fonoaudio.pefem1desc_infpunt', '')
    evaluacion_fonoaudio_pefem1desc_infcor = registro.get('evaluacion_fonoaudio.pefem1desc_infcor', '')
    evaluacion_fonoaudio_pefem1arg_infpunt = registro.get('evaluacion_fonoaudio.pefem1arg_infpunt', '')
    evaluacion_fonoaudio_pefem1arg_infcor = registro.get('evaluacion_fonoaudio.pefem1arg_infcor', '')
    evaluacion_fonoaudio_pefem1totb_infpunt = registro.get('evaluacion_fonoaudio.pefem1totb_infpunt', '')
    evaluacion_fonoaudio_pefem1totb_infcor = registro.get('evaluacion_fonoaudio.pefem1totb_infcor', '')
    evaluacion_fonoaudio_pefe1totab_infpunt = registro.get('evaluacion_fonoaudio.pefe1totab_infpunt', '')
    evaluacion_fonoaudio_pefe1totab_infcor = registro.get('evaluacion_fonoaudio.pefe1totab_infcor', '')
    evaluacion_fonoaudio_pefe1ren_infpunt = registro.get('evaluacion_fonoaudio.pefe1ren_infpunt', '')
    evaluacion_fonoaudio_pefes2mv_infpunt = registro.get('evaluacion_fonoaudio.pefes2mv_infpunt', '')
    evaluacion_fonoaudio_pefes2mv_infcor = registro.get('evaluacion_fonoaudio.pefes2mv_infcor', '')
    evaluacion_fonoaudio_pefes2sa_infpunt = registro.get('evaluacion_fonoaudio.pefes2sa_infpunt', '')
    evaluacion_fonoaudio_pefes2sa_infcor = registro.get('evaluacion_fonoaudio.pefes2sa_infcor', '')
    evaluacion_fonoaudio_pefes2ec_infpunt = registro.get('evaluacion_fonoaudio.pefes2ec_infpunt', '')
    evaluacion_fonoaudio_pefes2ec_infcor = registro.get('evaluacion_fonoaudio.pefes2ec_infcor', '')
    evaluacion_fonoaudio_pefes2lf_infpunt = registro.get('evaluacion_fonoaudio.pefes2lf_infpunt', '')
    evaluacion_fonoaudio_pefes2lf_infcor = registro.get('evaluacion_fonoaudio.pefes2lf_infcor', '')
    evaluacion_fonoaudio_pefes2tota_infpunt = registro.get('evaluacion_fonoaudio.pefes2tota_infpunt', '')
    evaluacion_fonoaudio_pefes2tota_infcor = registro.get('evaluacion_fonoaudio.pefes2tota_infcor', '')
    evaluacion_fonoaudio_pefem2co_infpunt = registro.get('evaluacion_fonoaudio.pefem2co_infpunt', '')
    evaluacion_fonoaudio_pefem2co_infcor = registro.get('evaluacion_fonoaudio.pefem2co_infcor', '')
    evaluacion_fonoaudio_pefem2ucs_infpunt = registro.get('evaluacion_fonoaudio.pefem2ucs_infpunt', '')
    evaluacion_fonoaudio_pefem2ucs_infcor = registro.get('evaluacion_fonoaudio.pefem2ucs_infcor', '')
    evaluacion_fonoaudio_pefem2md_infpunt = registro.get('evaluacion_fonoaudio.pefem2md_infpunt', '')
    evaluacion_fonoaudio_pefem2md_infcor = registro.get('evaluacion_fonoaudio.pefem2md_infcor', '')
    evaluacion_fonoaudio_pefem2com_infpunt = registro.get('evaluacion_fonoaudio.pefem2com_infpunt', '')
    evaluacion_fonoaudio_pefem2com_infcor = registro.get('evaluacion_fonoaudio.pefem2com_infcor', '')
    evaluacion_fonoaudio_pefem2totb_infpunt = registro.get('evaluacion_fonoaudio.pefem2totb_infpunt', '')
    evaluacion_fonoaudio_pefem2totb_infcor = registro.get('evaluacion_fonoaudio.pefem2totb_infcor', '')
    evaluacion_fonoaudio_pefep2sit_infpunt = registro.get('evaluacion_fonoaudio.pefep2sit_infpunt', '')
    evaluacion_fonoaudio_pefep2sit_infcor = registro.get('evaluacion_fonoaudio.pefep2sit_infcor', '')
    evaluacion_fonoaudio_pefep2totc_infpunt = registro.get('evaluacion_fonoaudio.pefep2totc_infpunt', '')
    evaluacion_fonoaudio_pefep2totc_infcor = registro.get('evaluacion_fonoaudio.pefep2totc_infcor', '')
    evaluacion_fonoaudio_pefe2totabc_infpunt = registro.get('evaluacion_fonoaudio.pefe2totabc_infpunt', '')
    evaluacion_fonoaudio_pefe2totabc_infcor = registro.get('evaluacion_fonoaudio.pefe2totabc_infcor', '')
    evaluacion_fonoaudio_pefe2ren_infpunt = registro.get('evaluacion_fonoaudio.pefe2ren_infpunt', '')
    evaluacion_fonoaudio_predis_infpunt = registro.get('evaluacion_fonoaudio.predis_infpunt', '')
    evaluacion_fonoaudio_predis_infcor = registro.get('evaluacion_fonoaudio.predis_infcor', '')
    evaluacion_fonoaudio_predicl1_infpunt = registro.get('evaluacion_fonoaudio.predicl1_infpunt', '')
    evaluacion_fonoaudio_predicl1_infcor = registro.get('evaluacion_fonoaudio.predicl1_infcor', '')
    evaluacion_fonoaudio_predia_infpunt = registro.get('evaluacion_fonoaudio.predia_infpunt', '')
    evaluacion_fonoaudio_predia_infcor = registro.get('evaluacion_fonoaudio.predia_infcor', '')
    evaluacion_fonoaudio_predicl2_infpunt = registro.get('evaluacion_fonoaudio.predicl2_infpunt', '')
    evaluacion_fonoaudio_predicl2_infcor = registro.get('evaluacion_fonoaudio.predicl2_infcor', '')
    evaluacion_fonoaudio_prediinf_infpunt = registro.get('evaluacion_fonoaudio.prediinf_infpunt', '')
    evaluacion_fonoaudio_prediinf_infcor = registro.get('evaluacion_fonoaudio.prediinf_infcor', '')
    evaluacion_fonoaudio_preditota_infpunt = registro.get('evaluacion_fonoaudio.preditota_infpunt', '')
    evaluacion_fonoaudio_preditota_infcor = registro.get('evaluacion_fonoaudio.preditota_infcor', '')
    evaluacion_fonoaudio_prediptot_infpunt = registro.get('evaluacion_fonoaudio.prediptot_infpunt', '')
    evaluacion_fonoaudio_prediptot_infcor = registro.get('evaluacion_fonoaudio.prediptot_infcor', '')
    evaluacion_fonoaudio_predide_infpunt = registro.get('evaluacion_fonoaudio.predide_infpunt', '')
    evaluacion_fonoaudio_predide_infcor = registro.get('evaluacion_fonoaudio.predide_infcor', '')
    evaluacion_fonoaudio_predin_infpunt = registro.get('evaluacion_fonoaudio.predin_infpunt', '')
    evaluacion_fonoaudio_predin_infcor = registro.get('evaluacion_fonoaudio.predin_infcor', '')
    evaluacion_fonoaudio_preditotf_infpunt = registro.get('evaluacion_fonoaudio.preditotf_infpunt', '')
    evaluacion_fonoaudio_preditotf_infcor = registro.get('evaluacion_fonoaudio.preditotf_infcor', '')
    evaluacion_fonoaudio_predisitotc_infpunt = registro.get('evaluacion_fonoaudio.predisitotc_infpunt', '')
    evaluacion_fonoaudio_predisitotc_infcor = registro.get('evaluacion_fonoaudio.predisitotc_infcor', '')
    evaluacion_fonoaudio_predifpp = registro.get('evaluacion_fonoaudio.predifpp', '')
    evaluacion_fonoaudio_predife = registro.get('evaluacion_fonoaudio.predife', '')
    evaluacion_fonoaudio_predifom = registro.get('evaluacion_fonoaudio.predifom', '')
    evaluacion_fonoaudio_predifpm = registro.get('evaluacion_fonoaudio.predifpm', '')
    evaluacion_fonoaudio_predifm = registro.get('evaluacion_fonoaudio.predifm', '')
    evaluacion_fonoaudio_predifapp = registro.get('evaluacion_fonoaudio.predifapp', '')
    evaluacion_fonoaudio_predifcs = registro.get('evaluacion_fonoaudio.predifcs', '')
    evaluacion_fonoaudio_predinprep = registro.get('evaluacion_fonoaudio.predinprep', '')
    evaluacion_fonoaudio_predinnacc = registro.get('evaluacion_fonoaudio.predinnacc', '')
    evaluacion_fonoaudio_predinnobs = registro.get('evaluacion_fonoaudio.predinnobs', '')
    evaluacion_fonoaudio_predinres = registro.get('evaluacion_fonoaudio.predinres', '')
    evaluacion_fonoaudio_predinepc = registro.get('evaluacion_fonoaudio.predinepc', '')
    evaluacion_fonoaudio_predinfin = registro.get('evaluacion_fonoaudio.predinfin', '')
    evaluacion_fonoaudio_predincoms = registro.get('evaluacion_fonoaudio.predincoms', '')
    evaluacion_fonoaudio_predicte = registro.get('evaluacion_fonoaudio.predicte', '')
    evaluacion_fonoaudio_predicre = registro.get('evaluacion_fonoaudio.predicre', '')
    evaluacion_fonoaudio_predicrc = registro.get('evaluacion_fonoaudio.predicrc', '')
    evaluacion_fonoaudio_predictm = registro.get('evaluacion_fonoaudio.predictm', '')
    evaluacion_fonoaudio_predictd = registro.get('evaluacion_fonoaudio.predictd', '')
    evaluacion_fonoaudio_predictem = registro.get('evaluacion_fonoaudio.predictem', '')
    evaluacion_fonoaudio_predicrelt = registro.get('evaluacion_fonoaudio.predicrelt', '')
    evaluacion_fonoaudio_predicrelc = registro.get('evaluacion_fonoaudio.predicrelc', '')
    evaluacion_fonoaudio_predictipm = registro.get('evaluacion_fonoaudio.predictipm', '')
    evaluacion_fonoaudio_predicntotn = registro.get('evaluacion_fonoaudio.predicntotn', '')
    evaluacion_fonoaudio_habla = registro.get('evaluacion_fonoaudio.habla', '')
    evaluacion_fonoaudio_nivel_fonetico = registro.get('evaluacion_fonoaudio.nivel_fonetico', '')
    evaluacion_fonoaudio_nivel_semantico = registro.get('evaluacion_fonoaudio.nivel_semantico', '')
    evaluacion_fonoaudio_nivel_morfosin = registro.get('evaluacion_fonoaudio.nivel_morfosin', '')
    evaluacion_fonoaudio_nivel_pragmatico = registro.get('evaluacion_fonoaudio.nivel_pragmatico', '')
    evaluacion_fonoaudio_sugerencias = registro.get('evaluacion_fonoaudio.sugerencias', '')
    evaluacion_fonoaudio_fortalezas = registro.get('evaluacion_fonoaudio.fortalezas', '')
    evaluacion_fonoaudio_debilidades = registro.get('evaluacion_fonoaudio.debilidades', '')
    evaluacion_fonoaudio_par_eva_pai_comunicacional = registro.get('evaluacion_fonoaudio.par_eva_pai_comunicacional', '')
    evaluacion_fonoaudio_puntaje = registro.get('evaluacion_fonoaudio.puntaje', '')
    evaluacion_fonoaudio_estado = registro.get('evaluacion_fonoaudio.estado', '')
    evaluacion_fonoaudio_estado_eva = registro.get('evaluacion_fonoaudio.estado_eva', '')
    evaluacion_fonoaudio_stsge_de = registro.get('evaluacion_fonoaudio.stsge_de', '')
    evaluacion_fonoaudio_stsge_punt = registro.get('evaluacion_fonoaudio.stsge_punt', '')
    evaluacion_fonoaudio_stsge_per = registro.get('evaluacion_fonoaudio.stsge_per', '')
    evaluacion_fonoaudio_stsge_ren = registro.get('evaluacion_fonoaudio.stsge_ren', '')
    evaluacion_fonoaudio_idtel2p_invsil = registro.get('evaluacion_fonoaudio.idtel2p_invsil', '')
    evaluacion_fonoaudio_idtel2c_invsil = registro.get('evaluacion_fonoaudio.idtel2c_invsil', '')
    evaluacion_fonoaudio_idtel2p_unfon = registro.get('evaluacion_fonoaudio.idtel2p_unfon', '')
    evaluacion_fonoaudio_idtel2c_unfon = registro.get('evaluacion_fonoaudio.idtel2c_unfon', '')
    evaluacion_fonoaudio_intel2p_relat = registro.get('evaluacion_fonoaudio.intel2p_relat', '')
    evaluacion_fonoaudio_intel2c_relat = registro.get('evaluacion_fonoaudio.intel2c_relat', '')
    evaluacion_fonoaudio_intel2p_formcon = registro.get('evaluacion_fonoaudio.intel2p_formcon', '')
    evaluacion_fonoaudio_intel2c_formcon = registro.get('evaluacion_fonoaudio.intel2c_formcon', '')
    evaluacion_fonoaudio_intel2c_recon = registro.get('evaluacion_fonoaudio.intel2c_recon', '')
    evaluacion_fonoaudio_intel2p_resin = registro.get('evaluacion_fonoaudio.intel2p_resin', '')
    evaluacion_fonoaudio_pefe1sp_evcat = registro.get('evaluacion_fonoaudio.pefe1sp_evcat', '')
    evaluacion_fonoaudio_pefe1sc_evcat = registro.get('evaluacion_fonoaudio.pefe1sc_evcat', '')
    evaluacion_fonoaudio_pefe1sp_def = registro.get('evaluacion_fonoaudio.pefe1sp_def', '')
    evaluacion_fonoaudio_pefe1sc_def = registro.get('evaluacion_fonoaudio.pefe1sc_def', '')
    evaluacion_fonoaudio_pefe1sp_aud = registro.get('evaluacion_fonoaudio.pefe1sp_aud', '')
    evaluacion_fonoaudio_pefe1sc_aud = registro.get('evaluacion_fonoaudio.pefe1sc_aud', '')
    evaluacion_fonoaudio_pefe1sp_cont = registro.get('evaluacion_fonoaudio.pefe1sp_cont', '')
    evaluacion_fonoaudio_pefe1sc_cont = registro.get('evaluacion_fonoaudio.pefe1sc_cont', '')
    evaluacion_fonoaudio_pefe1sp_tota = registro.get('evaluacion_fonoaudio.pefe1sp_tota', '')
    evaluacion_fonoaudio_pefe1sc_tota = registro.get('evaluacion_fonoaudio.pefe1sc_tota', '')
    evaluacion_fonoaudio_pefe1mp_orext = registro.get('evaluacion_fonoaudio.pefe1mp_orext', '')
    evaluacion_fonoaudio_pefe1mc_orext = registro.get('evaluacion_fonoaudio.pefe1mc_orext', '')
    evaluacion_fonoaudio_pefe1mp_compor = registro.get('evaluacion_fonoaudio.pefe1mp_compor', '')
    evaluacion_fonoaudio_pefe1mc_compor = registro.get('evaluacion_fonoaudio.pefe1mc_compor', '')
    evaluacion_fonoaudio_pefe1mp_narr = registro.get('evaluacion_fonoaudio.pefe1mp_narr', '')
    evaluacion_fonoaudio_pefe1mc_narr = registro.get('evaluacion_fonoaudio.pefe1mc_narr', '')
    evaluacion_fonoaudio_pefe1mp_desc = registro.get('evaluacion_fonoaudio.pefe1mp_desc', '')
    evaluacion_fonoaudio_pefe1mc_desc = registro.get('evaluacion_fonoaudio.pefe1mc_desc', '')
    evaluacion_fonoaudio_pefe1mp_lenges = registro.get('evaluacion_fonoaudio.pefe1mp_lenges', '')
    evaluacion_fonoaudio_pefe1mc_lenges = registro.get('evaluacion_fonoaudio.pefe1mc_lenges', '')
    evaluacion_fonoaudio_pefe1mp_totb = registro.get('evaluacion_fonoaudio.pefe1mp_totb', '')
    evaluacion_fonoaudio_pefe1mc_totb = registro.get('evaluacion_fonoaudio.pefe1mc_totb', '')
    evaluacion_fonoaudio_pefe1cp_corel = registro.get('evaluacion_fonoaudio.pefe1cp_corel', '')
    evaluacion_fonoaudio_pefe1cc_corel = registro.get('evaluacion_fonoaudio.pefe1cc_corel', '')
    evaluacion_fonoaudio_pefe1cp_resit = registro.get('evaluacion_fonoaudio.pefe1cp_resit', '')
    evaluacion_fonoaudio_pefe1cc_resit = registro.get('evaluacion_fonoaudio.pefe1cc_resit', '')
    evaluacion_fonoaudio_pefe1cp_recab = registro.get('evaluacion_fonoaudio.pefe1cp_recab', '')
    evaluacion_fonoaudio_pefe1cc_recab = registro.get('evaluacion_fonoaudio.pefe1cc_recab', '')
    evaluacion_fonoaudio_pefe1cp_ejor = registro.get('evaluacion_fonoaudio.pefe1cp_ejor', '')
    evaluacion_fonoaudio_pefe1cc_ejor = registro.get('evaluacion_fonoaudio.pefe1cc_ejor', '')
    evaluacion_fonoaudio_pefe1cp_totc = registro.get('evaluacion_fonoaudio.pefe1cp_totc', '')
    evaluacion_fonoaudio_pefe1cc_totc = registro.get('evaluacion_fonoaudio.pefe1cc_totc', '')
    evaluacion_fonoaudio_pefe1cp_totabc = registro.get('evaluacion_fonoaudio.pefe1cp_totabc', '')
    evaluacion_fonoaudio_pefe1c_totcort = registro.get('evaluacion_fonoaudio.pefe1c_totcort', '')
    evaluacion_fonoaudio_pefe1_rend = registro.get('evaluacion_fonoaudio.pefe1_rend', '')
    evaluacion_fonoaudio_kelee1_conim = registro.get('evaluacion_fonoaudio.kelee1_conim', '')
    evaluacion_fonoaudio_kelee1_discau = registro.get('evaluacion_fonoaudio.kelee1_discau', '')
    evaluacion_fonoaudio_kelee1_idfon = registro.get('evaluacion_fonoaudio.kelee1_idfon', '')
    evaluacion_fonoaudio_kelee1_velden = registro.get('evaluacion_fonoaudio.kelee1_velden', '')
    evaluacion_fonoaudio_kelee1_consil = registro.get('evaluacion_fonoaudio.kelee1_consil', '')
    evaluacion_fonoaudio_kelee1_confon = registro.get('evaluacion_fonoaudio.kelee1_confon', '')
    evaluacion_fonoaudio_kelee1_voc = registro.get('evaluacion_fonoaudio.kelee1_voc', '')
    evaluacion_fonoaudio_kelee1_disc = registro.get('evaluacion_fonoaudio.kelee1_disc', '')
    evaluacion_fonoaudio_kelee1_leclog = registro.get('evaluacion_fonoaudio.kelee1_leclog', '')
    evaluacion_fonoaudio_kelee1_inf = registro.get('evaluacion_fonoaudio.kelee1_inf', '')
    evaluacion_fonoaudio_kelee1_prialf = registro.get('evaluacion_fonoaudio.kelee1_prialf', '')
    evaluacion_fonoaudio_kelee2_conlex = registro.get('evaluacion_fonoaudio.kelee2_conlex', '')
    evaluacion_fonoaudio_kelee2_confono = registro.get('evaluacion_fonoaudio.kelee2_confono', '')
    evaluacion_fonoaudio_kelee2_prialf = registro.get('evaluacion_fonoaudio.kelee2_prialf', '')
    evaluacion_fonoaudio_kelee2_deco = registro.get('evaluacion_fonoaudio.kelee2_deco', '')
    evaluacion_fonoaudio_kelee2_recvi = registro.get('evaluacion_fonoaudio.kelee2_recvi', '')
    evaluacion_fonoaudio_kelee2_conim = registro.get('evaluacion_fonoaudio.kelee2_conim', '')
    evaluacion_fonoaudio_kelee2_flulec = registro.get('evaluacion_fonoaudio.kelee2_flulec', '')
    evaluacion_fonoaudio_kelee2_vocab = registro.get('evaluacion_fonoaudio.kelee2_vocab', '')
    evaluacion_fonoaudio_kelee2_conmor = registro.get('evaluacion_fonoaudio.kelee2_conmor', '')
    evaluacion_fonoaudio_kelee2_contex = registro.get('evaluacion_fonoaudio.kelee2_contex', '')
    evaluacion_fonoaudio_kelee2_razver = registro.get('evaluacion_fonoaudio.kelee2_razver', '')
    evaluacion_fonoaudio_kelee2_sint = registro.get('evaluacion_fonoaudio.kelee2_sint', '')
    evaluacion_fonoaudio_kelee2_teomen = registro.get('evaluacion_fonoaudio.kelee2_teomen', '')
    evaluacion_fonoaudio_kelee2_motim = registro.get('evaluacion_fonoaudio.kelee2_motim', '')
    evaluacion_fonoaudio_kelee2_funej = registro.get('evaluacion_fonoaudio.kelee2_funej', '')
    evaluacion_fonoaudio_kelee2_habtra = registro.get('evaluacion_fonoaudio.kelee2_habtra', '')
    evaluacion_fonoaudio_kelee2_gentex = registro.get('evaluacion_fonoaudio.kelee2_gentex', '')
    evaluacion_fonoaudio_kelee2_etlec = registro.get('evaluacion_fonoaudio.kelee2_etlec', '')
    evaluacion_fonoaudio_kelee2_calec = registro.get('evaluacion_fonoaudio.kelee2_calec', '')
    evaluacion_fonoaudio_dsmiv_dsmv = registro.get('evaluacion_fonoaudio.dsmiv_dsmv', '')
    evaluacion_fonoaudio_fono_aula = registro.get('evaluacion_fonoaudio.fono_aula', '')
    evaluacion_fonoaudio_apoyo_comunicaional = registro.get('evaluacion_fonoaudio.apoyo_comunicaional', '')
    evaluacion_fonoaudio_avances_fonetico_fonologico = registro.get('evaluacion_fonoaudio.avances_fonetico_fonologico', '')
    evaluacion_fonoaudio_avances_semantico = registro.get('evaluacion_fonoaudio.avances_semantico', '')
    evaluacion_fonoaudio_avances_morfosintaxis = registro.get('evaluacion_fonoaudio.avances_morfosintaxis', '')
    evaluacion_fonoaudio_avances_pragmatica = registro.get('evaluacion_fonoaudio.avances_pragmatica', '')
    evaluacion_fonoaudio_equipo_transdisciplinario = registro.get('evaluacion_fonoaudio.equipo_transdisciplinario', '')
    evaluacion_fonoaudio_porcentaje_fono = registro.get('evaluacion_fonoaudio.porcentaje_fono', '')
    evaluacion_psico_id_eval_psico = registro.get('evaluacion_psico.id_eval_psico', '')
    evaluacion_psico_rutdv = registro.get('evaluacion_psico.rutdv', '')
    evaluacion_psico_gestion = registro.get('evaluacion_psico.gestion', '')
    evaluacion_psico_id_estudiante = registro.get('evaluacion_psico.id_estudiante', '')
    evaluacion_psico_semestre = registro.get('evaluacion_psico.semestre', '')
    evaluacion_psico_rut_evaluador = registro.get('evaluacion_psico.rut_evaluador', '')
    evaluacion_psico_fecha_evaluacion = registro.get('evaluacion_psico.fecha_evaluacion', '')
    evaluacion_psico_rut_proceso = registro.get('evaluacion_psico.rut_proceso', '')
    evaluacion_psico_fecha_proceso = registro.get('evaluacion_psico.fecha_proceso', '')
    evaluacion_psico_edad_social = registro.get('evaluacion_psico.edad_social', '')
    evaluacion_psico_edad_cronol = registro.get('evaluacion_psico.edad_cronol', '')
    evaluacion_psico_reev_w = registro.get('evaluacion_psico.reev_w', '')
    evaluacion_psico_psd_a = registro.get('evaluacion_psico.psd_a', '')
    evaluacion_psico_psd_b = registro.get('evaluacion_psico.psd_b', '')
    evaluacion_psico_pscca_a = registro.get('evaluacion_psico.pscca_a', '')
    evaluacion_psico_pscca_b = registro.get('evaluacion_psico.pscca_b', '')
    evaluacion_psico_psctda_a = registro.get('evaluacion_psico.psctda_a', '')
    evaluacion_psico_psctda_b = registro.get('evaluacion_psico.psctda_b', '')
    evaluacion_psico_pscoc_a = registro.get('evaluacion_psico.pscoc_a', '')
    evaluacion_psico_pscoc_b = registro.get('evaluacion_psico.pscoc_b', '')
    evaluacion_psico_cit_punt = registro.get('evaluacion_psico.cit_punt', '')
    evaluacion_psico_cit_per = registro.get('evaluacion_psico.cit_per', '')
    evaluacion_psico_cit_desc = registro.get('evaluacion_psico.cit_desc', '')
    evaluacion_psico_cit_diag = registro.get('evaluacion_psico.cit_diag', '')
    evaluacion_psico_cv_punt = registro.get('evaluacion_psico.cv_punt', '')
    evaluacion_psico_cv_per = registro.get('evaluacion_psico.cv_per', '')
    evaluacion_psico_cv_desc = registro.get('evaluacion_psico.cv_desc', '')
    evaluacion_psico_cv_diag = registro.get('evaluacion_psico.cv_diag', '')
    evaluacion_psico_ve_punt = registro.get('evaluacion_psico.ve_punt', '')
    evaluacion_psico_ve_per = registro.get('evaluacion_psico.ve_per', '')
    evaluacion_psico_ve_desc = registro.get('evaluacion_psico.ve_desc', '')
    evaluacion_psico_ve_diag = registro.get('evaluacion_psico.ve_diag', '')
    evaluacion_psico_rf_punt = registro.get('evaluacion_psico.rf_punt', '')
    evaluacion_psico_rf_per = registro.get('evaluacion_psico.rf_per', '')
    evaluacion_psico_rf_desc = registro.get('evaluacion_psico.rf_desc', '')
    evaluacion_psico_rf_diag = registro.get('evaluacion_psico.rf_diag', '')
    evaluacion_psico_mt_punt = registro.get('evaluacion_psico.mt_punt', '')
    evaluacion_psico_mt_per = registro.get('evaluacion_psico.mt_per', '')
    evaluacion_psico_mt_desc = registro.get('evaluacion_psico.mt_desc', '')
    evaluacion_psico_mt_diag = registro.get('evaluacion_psico.mt_diag', '')
    evaluacion_psico_vp_punt = registro.get('evaluacion_psico.vp_punt', '')
    evaluacion_psico_vp_per = registro.get('evaluacion_psico.vp_per', '')
    evaluacion_psico_vp_desc = registro.get('evaluacion_psico.vp_desc', '')
    evaluacion_psico_vp_diag = registro.get('evaluacion_psico.vp_diag', '')
    evaluacion_psico_ca_punt = registro.get('evaluacion_psico.ca_punt', '')
    evaluacion_psico_ca_per = registro.get('evaluacion_psico.ca_per', '')
    evaluacion_psico_ca_desc = registro.get('evaluacion_psico.ca_desc', '')
    evaluacion_psico_ca_diag = registro.get('evaluacion_psico.ca_diag', '')
    evaluacion_psico_cat = registro.get('evaluacion_psico.cat', '')
    evaluacion_psico_rp_punt = registro.get('evaluacion_psico.rp_punt', '')
    evaluacion_psico_rp_per = registro.get('evaluacion_psico.rp_per', '')
    evaluacion_psico_rp_desc = registro.get('evaluacion_psico.rp_desc', '')
    evaluacion_psico_rp_diag = registro.get('evaluacion_psico.rp_diag', '')
    evaluacion_psico_cc_punt = registro.get('evaluacion_psico.cc_punt', '')
    evaluacion_psico_cc_per = registro.get('evaluacion_psico.cc_per', '')
    evaluacion_psico_cc_desc = registro.get('evaluacion_psico.cc_desc', '')
    evaluacion_psico_cc_diag = registro.get('evaluacion_psico.cc_diag', '')
    evaluacion_psico_an_punt = registro.get('evaluacion_psico.an_punt', '')
    evaluacion_psico_an_per = registro.get('evaluacion_psico.an_per', '')
    evaluacion_psico_an_desc = registro.get('evaluacion_psico.an_desc', '')
    evaluacion_psico_an_diag = registro.get('evaluacion_psico.an_diag', '')
    evaluacion_psico_mr_punt = registro.get('evaluacion_psico.mr_punt', '')
    evaluacion_psico_mr_per = registro.get('evaluacion_psico.mr_per', '')
    evaluacion_psico_mr_desc = registro.get('evaluacion_psico.mr_desc', '')
    evaluacion_psico_mr_diag = registro.get('evaluacion_psico.mr_diag', '')
    evaluacion_psico_rd_punt = registro.get('evaluacion_psico.rd_punt', '')
    evaluacion_psico_rd_per = registro.get('evaluacion_psico.rd_per', '')
    evaluacion_psico_rd_desc = registro.get('evaluacion_psico.rd_desc', '')
    evaluacion_psico_rd_diag = registro.get('evaluacion_psico.rd_diag', '')
    evaluacion_psico_cl_punt = registro.get('evaluacion_psico.cl_punt', '')
    evaluacion_psico_cl_per = registro.get('evaluacion_psico.cl_per', '')
    evaluacion_psico_cl_desc = registro.get('evaluacion_psico.cl_desc', '')
    evaluacion_psico_cl_diag = registro.get('evaluacion_psico.cl_diag', '')
    evaluacion_psico_voc_punt = registro.get('evaluacion_psico.voc_punt', '')
    evaluacion_psico_voc_per = registro.get('evaluacion_psico.voc_per', '')
    evaluacion_psico_voc_desc = registro.get('evaluacion_psico.voc_desc', '')
    evaluacion_psico_voc_diag = registro.get('evaluacion_psico.voc_diag', '')
    evaluacion_psico_bal_punt = registro.get('evaluacion_psico.bal_punt', '')
    evaluacion_psico_bal_per = registro.get('evaluacion_psico.bal_per', '')
    evaluacion_psico_bal_desc = registro.get('evaluacion_psico.bal_desc', '')
    evaluacion_psico_bal_diag = registro.get('evaluacion_psico.bal_diag', '')
    evaluacion_psico_rv_punt = registro.get('evaluacion_psico.rv_punt', '')
    evaluacion_psico_rv_per = registro.get('evaluacion_psico.rv_per', '')
    evaluacion_psico_rv_desc = registro.get('evaluacion_psico.rv_desc', '')
    evaluacion_psico_rv_diag = registro.get('evaluacion_psico.rv_diag', '')
    evaluacion_psico_ri_punt = registro.get('evaluacion_psico.ri_punt', '')
    evaluacion_psico_ri_per = registro.get('evaluacion_psico.ri_per', '')
    evaluacion_psico_ri_desc = registro.get('evaluacion_psico.ri_desc', '')
    evaluacion_psico_ri_diag = registro.get('evaluacion_psico.ri_diag', '')
    evaluacion_psico_bs_punt = registro.get('evaluacion_psico.bs_punt', '')
    evaluacion_psico_bs_per = registro.get('evaluacion_psico.bs_per', '')
    evaluacion_psico_bs_desc = registro.get('evaluacion_psico.bs_desc', '')
    evaluacion_psico_bs_diag = registro.get('evaluacion_psico.bs_diag', '')
    evaluacion_psico_ari_punt = registro.get('evaluacion_psico.ari_punt', '')
    evaluacion_psico_ari_per = registro.get('evaluacion_psico.ari_per', '')
    evaluacion_psico_ari_desc = registro.get('evaluacion_psico.ari_desc', '')
    evaluacion_psico_ari_diag = registro.get('evaluacion_psico.ari_diag', '')
    evaluacion_psico_inf_punt = registro.get('evaluacion_psico.inf_punt', '')
    evaluacion_psico_inf_per = registro.get('evaluacion_psico.inf_per', '')
    evaluacion_psico_inf_desc = registro.get('evaluacion_psico.inf_desc', '')
    evaluacion_psico_inf_diag = registro.get('evaluacion_psico.inf_diag', '')
    evaluacion_psico_hab_con = registro.get('evaluacion_psico.hab_con', '')
    evaluacion_psico_hab_soc = registro.get('evaluacion_psico.hab_soc', '')
    evaluacion_psico_hab_pra = registro.get('evaluacion_psico.hab_pra', '')
    evaluacion_psico_icapmot_punt = registro.get('evaluacion_psico.icapmot_punt', '')
    evaluacion_psico_icapmot_desc = registro.get('evaluacion_psico.icapmot_desc', '')
    evaluacion_psico_icapsoc_punt = registro.get('evaluacion_psico.icapsoc_punt', '')
    evaluacion_psico_icapsoc_desc = registro.get('evaluacion_psico.icapsoc_desc', '')
    evaluacion_psico_icapper_punt = registro.get('evaluacion_psico.icapper_punt', '')
    evaluacion_psico_icapper_desc = registro.get('evaluacion_psico.icapper_desc', '')
    evaluacion_psico_icapdia_punt = registro.get('evaluacion_psico.icapdia_punt', '')
    evaluacion_psico_icapdia_desc = registro.get('evaluacion_psico.icapdia_desc', '')
    evaluacion_psico_psicotda = registro.get('evaluacion_psico.psicotda', '')
    evaluacion_psico_evtda = registro.get('evaluacion_psico.evtda', '')
    evaluacion_psico_tr_punt = registro.get('evaluacion_psico.tr_punt', '')
    evaluacion_psico_tr_comp = registro.get('evaluacion_psico.tr_comp', '')
    evaluacion_psico_ta_punt = registro.get('evaluacion_psico.ta_punt', '')
    evaluacion_psico_ta_comp = registro.get('evaluacion_psico.ta_comp', '')
    evaluacion_psico_o_punt = registro.get('evaluacion_psico.o_punt', '')
    evaluacion_psico_o_desc = registro.get('evaluacion_psico.o_desc', '')
    evaluacion_psico_o_comp = registro.get('evaluacion_psico.o_comp', '')
    evaluacion_psico_c_desc = registro.get('evaluacion_psico.c_desc', '')
    evaluacion_psico_c_punt = registro.get('evaluacion_psico.c_punt', '')
    evaluacion_psico_c_comp = registro.get('evaluacion_psico.c_comp', '')
    evaluacion_psico_tot_punt = registro.get('evaluacion_psico.tot_punt', '')
    evaluacion_psico_tot_desc = registro.get('evaluacion_psico.tot_desc', '')
    evaluacion_psico_tot_comp = registro.get('evaluacion_psico.tot_comp', '')
    evaluacion_psico_con_desc = registro.get('evaluacion_psico.con_desc', '')
    evaluacion_psico_con_punt = registro.get('evaluacion_psico.con_punt', '')
    evaluacion_psico_con_comp = registro.get('evaluacion_psico.con_comp', '')
    evaluacion_psico_var_comp = registro.get('evaluacion_psico.var_comp', '')
    evaluacion_psico_var_desc = registro.get('evaluacion_psico.var_desc', '')
    evaluacion_psico_var_punt = registro.get('evaluacion_psico.var_punt', '')
    evaluacion_psico_tmta_desc = registro.get('evaluacion_psico.tmta_desc', '')
    evaluacion_psico_tmta_time = registro.get('evaluacion_psico.tmta_time', '')
    evaluacion_psico_tmtb_desc = registro.get('evaluacion_psico.tmtb_desc', '')
    evaluacion_psico_tmtb_time = registro.get('evaluacion_psico.tmtb_time', '')
    evaluacion_psico_obser_psi = registro.get('evaluacion_psico.obser_psi', '')
    evaluacion_psico_tda = registro.get('evaluacion_psico.tda', '')
    evaluacion_psico_tipologia = registro.get('evaluacion_psico.tipologia', '')
    evaluacion_psico_fortalezas = registro.get('evaluacion_psico.fortalezas', '')
    evaluacion_psico_debilidades = registro.get('evaluacion_psico.debilidades', '')
    evaluacion_psico_fun_pie = registro.get('evaluacion_psico.fun_pie', '')
    evaluacion_psico_sugerencia = registro.get('evaluacion_psico.sugerencia', '')
    evaluacion_psico_evapaicog = registro.get('evaluacion_psico.evapaicog', '')
    evaluacion_psico_puntaje = registro.get('evaluacion_psico.puntaje', '')
    evaluacion_psico_estado = registro.get('evaluacion_psico.estado', '')
    evaluacion_psico_estado_eva = registro.get('evaluacion_psico.estado_eva', '')
    evaluacion_psico_errores_tmta = registro.get('evaluacion_psico.errores_tmta', '')
    evaluacion_psico_errores_tmtb = registro.get('evaluacion_psico.errores_tmtb', '')
    evaluacion_psico_porcentaje_psico = registro.get('evaluacion_psico.porcentaje_psico', '')
    evaluacion_psicope_id_eval_psicope = registro.get('evaluacion_psicope.id_eval_psicope', '')
    evaluacion_psicope_gestion = registro.get('evaluacion_psicope.gestion', '')
    evaluacion_psicope_id_estudiante = registro.get('evaluacion_psicope.id_estudiante', '')
    evaluacion_psicope_semestre = registro.get('evaluacion_psicope.semestre', '')
    evaluacion_psicope_rutdv = registro.get('evaluacion_psicope.rutdv', '')
    evaluacion_psicope_rut_evaluador = registro.get('evaluacion_psicope.rut_evaluador', '')
    evaluacion_psicope_fecha_evaluacion = registro.get('evaluacion_psicope.fecha_evaluacion', '')
    evaluacion_psicope_fecha_proceso = registro.get('evaluacion_psicope.fecha_proceso', '')
    evaluacion_psicope_par_reev = registro.get('evaluacion_psicope.par_reev', '')
    evaluacion_psicope_pspd_eval = registro.get('evaluacion_psicope.pspd_eval', '')
    evaluacion_psicope_pspd_tabdea = registro.get('evaluacion_psicope.pspd_tabdea', '')
    evaluacion_psicope_pspd_dea = registro.get('evaluacion_psicope.pspd_dea', '')
    evaluacion_psicope_discrepancias = registro.get('evaluacion_psicope.discrepancias', '')
    evaluacion_psicope_pspd_igc = registro.get('evaluacion_psicope.pspd_igc', '')
    evaluacion_psicope_pspd_igl = registro.get('evaluacion_psicope.pspd_igl', '')
    evaluacion_psicope_pspd_iige = registro.get('evaluacion_psicope.pspd_iige', '')
    evaluacion_psicope_pspd_igm = registro.get('evaluacion_psicope.pspd_igm', '')
    evaluacion_psicope_pspd_iprom = registro.get('evaluacion_psicope.pspd_iprom', '')
    evaluacion_psicope_pspd_criterio = registro.get('evaluacion_psicope.pspd_criterio', '')
    evaluacion_psicope_pse2023a_fi = registro.get('evaluacion_psicope.pse2023a_fi', '')
    evaluacion_psicope_pse2023a_fe = registro.get('evaluacion_psicope.pse2023a_fe', '')
    evaluacion_psicope_pse2023a_fo = registro.get('evaluacion_psicope.pse2023a_fo', '')
    evaluacion_psicope_pse2023a_pap = registro.get('evaluacion_psicope.pse2023a_pap', '')
    evaluacion_psicope_pse2023a_criterio = registro.get('evaluacion_psicope.pse2023a_criterio', '')
    evaluacion_psicope_pse2024b_feb = registro.get('evaluacion_psicope.pse2024b_feb', '')
    evaluacion_psicope_pse2024b_criterio = registro.get('evaluacion_psicope.pse2024b_criterio', '')
    evaluacion_psicope_fortalezas = registro.get('evaluacion_psicope.fortalezas', '')
    evaluacion_psicope_debilidades = registro.get('evaluacion_psicope.debilidades', '')
    evaluacion_psicope_sugerencias = registro.get('evaluacion_psicope.sugerencias', '')
    evaluacion_psicope_predominio_lateralidad = registro.get('evaluacion_psicope.predominio_lateralidad', '')
    evaluacion_psicope_predominio_hemisferio = registro.get('evaluacion_psicope.predominio_hemisferio', '')
    evaluacion_psicope_conducta = registro.get('evaluacion_psicope.conducta', '')
    evaluacion_psicope_intereses = registro.get('evaluacion_psicope.intereses', '')
    evaluacion_psicope_puntaje = registro.get('evaluacion_psicope.puntaje', '')
    evaluacion_psicope_logro = registro.get('evaluacion_psicope.logro', '')
    evaluacion_psicope_estado = registro.get('evaluacion_psicope.estado', '')
    evaluacion_psicope_estado_eva = registro.get('evaluacion_psicope.estado_eva', '')
    evaluacion_psicope_porcentaje_psicope = registro.get('evaluacion_psicope.porcentaje_psicope ', '')
    evaluacion_tocup_id_eval_tocup = registro.get('evaluacion_tocup.id_eval_tocup', '')
    evaluacion_tocup_gestion = registro.get('evaluacion_tocup.gestion', '')
    evaluacion_tocup_id_estudiante = registro.get('evaluacion_tocup.id_estudiante', '')
    evaluacion_tocup_semestre = registro.get('evaluacion_tocup.semestre', '')
    evaluacion_tocup_rutdv = registro.get('evaluacion_tocup.rutdv', '')
    evaluacion_tocup_rut_evaluador = registro.get('evaluacion_tocup.rut_evaluador', '')
    evaluacion_tocup_fecha_evaluacion = registro.get('evaluacion_tocup.fecha_evaluacion', '')
    evaluacion_tocup_par_reev = registro.get('evaluacion_tocup.par_reev', '')
    evaluacion_tocup_fortalezas = registro.get('evaluacion_tocup.fortalezas', '')
    evaluacion_tocup_debilidades = registro.get('evaluacion_tocup.debilidades', '')
    evaluacion_tocup_par_eva_pai_psicomotor = registro.get('evaluacion_tocup.par_eva_pai_psicomotor', '')
    evaluacion_tocup_puntaje = registro.get('evaluacion_tocup.puntaje', '')
    evaluacion_tocup_Perf_senso_n1 = registro.get('evaluacion_tocup.Perf_senso_n1', '')
    evaluacion_tocup_Perf_senso_n2 = registro.get('evaluacion_tocup.Perf_senso_n2', '')
    evaluacion_tocup_Perf_senso_n3 = registro.get('evaluacion_tocup.Perf_senso_n3', '')
    evaluacion_tocup_Perf_senso_n4 = registro.get('evaluacion_tocup.Perf_senso_n4', '')
    evaluacion_tocup_Perf_senso_ja1 = registro.get('evaluacion_tocup.Perf_senso_ja1', '')
    evaluacion_tocup_Perf_senso_ja2 = registro.get('evaluacion_tocup.Perf_senso_ja2', '')
    evaluacion_tocup_Perf_senso_ja3 = registro.get('evaluacion_tocup.Perf_senso_ja3', '')
    evaluacion_tocup_Perf_senso_ja4 = registro.get('evaluacion_tocup.Perf_senso_ja4', '')
    evaluacion_tocup_estado = registro.get('evaluacion_tocup.estado', '')
    evaluacion_tocup_estado_eva = registro.get('evaluacion_tocup.estado_eva', '')
    evaluacion_tocup_porcentaje_tocup = registro.get('evaluacion_tocup.porcentaje_tocup', '')
    familia_id_familia = registro.get('familia.id_familia', '')
    familia_id_estudiante = registro.get('familia.id_estudiante', '')
    familia_nomapoderado1 = registro.get('familia.nomapoderado1', '')
    familia_nomapoderado2 = registro.get('familia.nomapoderado2', '')
    familia_gestion = registro.get('familia.gestion', '')
    familia_participacion = registro.get('familia.participacion', '')
    familia_puntuacion = registro.get('familia.puntuacion', '')
    familia_aspectoimportante = registro.get('familia.aspectoimportante', '')
    familia_aspectopaternal = registro.get('familia.aspectopaternal', '')
    familia_evpaipsico = registro.get('familia.evpaipsico', '')
    familia_puntaje = registro.get('familia.puntaje', '')
    pda_id_pda = registro.get('pda.id_pda', '')
    pda_id_estudiante = registro.get('pda.id_estudiante', '')
    pda_gestion = registro.get('pda.gestion', '')
    pda_semestre = registro.get('pda.semestre', '')
    pda_profesor_jefe = registro.get('pda.profesor_jefe', '')
    pda_profesion1 = registro.get('pda.profesion1', '')
    pda_asistente_aula = registro.get('pda.asistente_aula', '')
    pda_profesion2 = registro.get('pda.profesion2', '')
    pda_educador_diferencial = registro.get('pda.educador_diferencial', '')
    pda_horario_aula = registro.get('pda.horario_aula', '')
    pda_horario_recursos = registro.get('pda.horario_recursos', '')
    pda_tipo_apoyo = registro.get('pda.tipo_apoyo', '')
    pda_psicologo = registro.get('pda.psicologo', '')
    pda_horariopsi = registro.get('pda.horariopsi', '')
    pda_tipo_apoyo_psi = registro.get('pda.tipo_apoyo_psi', '')
    pda_fonoaudiologo = registro.get('pda.fonoaudiologo', '')
    pda_horariofono = registro.get('pda.horariofono', '')
    pda_tipo_apoyo_fono = registro.get('pda.tipo_apoyo_fono', '')
    pda_tocupacional = registro.get('pda.tocupacional', '')
    pda_horariotocup = registro.get('pda.horariotocup', '')
    pda_tipo_apoyo_tocup = registro.get('pda.tipo_apoyo_tocup', '')
    pda_pre_informacion = registro.get('pda.pre_informacion', '')
    pda_forma_respuesta = registro.get('pda.forma_respuesta', '')
    pda_entorno = registro.get('pda.entorno', '')
    pda_org_th = registro.get('pda.org_th', '')
    pda_grad_niv_comp = registro.get('pda.grad_niv_comp', '')
    pda_prio_obj = registro.get('pda.prio_obj', '')
    pda_temporalizacion = registro.get('pda.temporalizacion', '')
    pda_enriquecimiento = registro.get('pda.enriquecimiento', '')
    pda_eliminacion = registro.get('pda.eliminacion', '')
    pda_puntaje = registro.get('pda.puntaje', '')
    pda_nomenclatura = registro.get('pda.nomenclatura', '')
    pda_estado = registro.get('pda.estado', '')
    registro_id_registro = registro.get('registro.id_registro', '')
    registro_gestion = registro.get('registro.gestion', '')
    registro_id_estudiante = registro.get('registro.id_estudiante', '')
    registro_rut = registro.get('registro.rut', '')
    registro_id_curso = registro.get('registro.id_curso', '')
    registro_fecautorizacion = registro.get('registro.fecautorizacion', '')
    registro_estado = registro.get('registro.estado', '')
    registro_id_establecimiento = registro.get('registro.id_establecimiento', '')
    valoracion_id_valoracion = registro.get('valoracion.id_valoracion', '')
    valoracion_gestion = registro.get('valoracion.gestion', '')
    valoracion_id_estudiante = registro.get('valoracion.id_estudiante', '')
    valoracion_rut = registro.get('valoracion.rut', '')
    valoracion_valorvs = registro.get('valoracion.valorvs', '')
    valoracion_valorvsc = registro.get('valoracion.valorvsc', '')
    valoracion_valorvsd = registro.get('valoracion.valorvsd', '')
    valoracion_fecvaloracion = registro.get('valoracion.fecvaloracion', '')
    valoracion_rut_doctor = registro.get('valoracion.rut_doctor', '')
    valoracion_gestion_reev = registro.get('valoracion.gestion_reev', '')
    valoracion_comorbilidad = registro.get('valoracion.comorbilidad', '')
    valoracion_farmacos = registro.get('valoracion.farmacos', '')
    valoracion_oc = registro.get('valoracion.oc', '')
    valoracion_otras_atenciones = registro.get('valoracion.otras_atenciones', '')
    valoracion_especialidad = registro.get('valoracion.especialidad', '')
    valoracion_quienderiva = registro.get('valoracion.quienderiva', '')
    valoracion_antecedentes_der = registro.get('valoracion.antecedentes_der', '')
    valoracion_estado = registro.get('valoracion.estado', '')


    codigo= data['codigoinforme']
    nombre_informe= data['nombre_informe']
    if (codigo =='INF1' and nombre_informe=='Plan de Apoyo'):
        contexto = {
            'fecha_articulacion': data['fecha_articulacion'],
            'fecha_ajuste': data['fecha_ajuste'],
            'fecha_analisis': data['fecha_analisis'],
            'fecha_duracion': data['fecha_duracion'],      
            'antecedentes_id_antecedentes': antecedentes_id_antecedentes,
            'antecedentes_gestion': antecedentes_gestion,
            'antecedentes_id_estudiante': antecedentes_id_estudiante,
            'antecedentes_rut': antecedentes_rut,
            'antecedentes_cn': antecedentes_cn,
            'antecedentes_fecautorizacion': antecedentes_fecautorizacion,
            'antecedentes_fecanamnesis': antecedentes_fecanamnesis,
            'antecedentes_anamnesis': antecedentes_anamnesis,
            'antecedentes_estado': antecedentes_estado,
            'curso_id_curso': curso_id_curso,
            'curso_sigla': curso_sigla,
            'curso_descripcion': curso_descripcion,
            'curso_id_establecimiento': curso_id_establecimiento,
            'curso_responsable': curso_responsable,
            'curso_fcreacion': curso_fcreacion,
            'curso_finicio': curso_finicio,
            'curso_usuarioregistro': curso_usuarioregistro,
            'establecimiento_id_establecimiento': establecimiento_id_establecimiento,
            'establecimiento_nombre': establecimiento_nombre,
            'establecimiento_direccion': establecimiento_direccion,
            'establecimiento_comuna': establecimiento_comuna,
            'establecimiento_rut': establecimiento_rut,
            'establecimiento_email': establecimiento_email,
            'establecimiento_numcelular': establecimiento_numcelular,
            'establecimiento_representante': establecimiento_representante,
            'establecimiento_feccreacion': establecimiento_feccreacion,
            'establecimiento_rbd': establecimiento_rbd,
            'establecimiento_par_estado': establecimiento_par_estado,
            'estudiante_id_estudiante': estudiante_id_estudiante,
            'estudiante_nombre_completo': estudiante_nombre_completo,
            'estudiante_nombre': estudiante_nombre,
            'estudiante_rut': estudiante_rut,
            'estudiante_rutdv': estudiante_rutdv,
            'estudiante_fecnacimiento': estudiante_fecnacimiento,
            'estudiante_nee': estudiante_nee,
            'estudiante_repitencia': estudiante_repitencia,
            'estudiante_foto': estudiante_foto,
            'estudiante_email': estudiante_email,
            'estudiante_numcelular': estudiante_numcelular,
            'estudiante_feccreacion': estudiante_feccreacion,
            'estudiante_nacionalidad': estudiante_nacionalidad,
            'estudiante_junaeb': estudiante_junaeb,
            'estudiante_estado': estudiante_estado,
            'evaluacion_adir_id_adir': evaluacion_adir_id_adir,
            'evaluacion_adir_id_estudiante': evaluacion_adir_id_estudiante,
            'evaluacion_adir_gestion': evaluacion_adir_gestion,
            'evaluacion_adir_semestre': evaluacion_adir_semestre,
            'evaluacion_adir_rutdv': evaluacion_adir_rutdv,
            'evaluacion_adir_rut_evaluador': evaluacion_adir_rut_evaluador,
            'evaluacion_adir_fecha_evaluacion': evaluacion_adir_fecha_evaluacion,
            'evaluacion_adir_resultado': evaluacion_adir_resultado,
            'evaluacion_adir_observacion': evaluacion_adir_observacion,
            'evaluacion_adir_analisis': evaluacion_adir_analisis,
            'evaluacion_adir_conclusion': evaluacion_adir_conclusion,
            'evaluacion_adir_estado': evaluacion_adir_estado,
            'evaluacion_adir_estado_eva': evaluacion_adir_estado_eva,
            'evaluacion_adir_corte_int': evaluacion_adir_corte_int,
            'evaluacion_adir_algor_int': evaluacion_adir_algor_int,
            'evaluacion_adir_corte_com': evaluacion_adir_corte_com,
            'evaluacion_adir_algor_com': evaluacion_adir_algor_com,
            'evaluacion_adir_corte_con': evaluacion_adir_corte_con,
            'evaluacion_adir_algor_con': evaluacion_adir_algor_con,
            'evaluacion_adir_corte_alt': evaluacion_adir_corte_alt,
            'evaluacion_adir_algor_alt': evaluacion_adir_algor_alt,
            'evaluacion_ados_id_ados': evaluacion_ados_id_ados,
            'evaluacion_ados_gestion': evaluacion_ados_gestion,
            'evaluacion_ados_id_estudiante': evaluacion_ados_id_estudiante,
            'evaluacion_ados_semestre': evaluacion_ados_semestre,
            'evaluacion_ados_rutdv': evaluacion_ados_rutdv,
            'evaluacion_ados_rut_evaluador': evaluacion_ados_rut_evaluador,
            'evaluacion_ados_fecha_evaluacion': evaluacion_ados_fecha_evaluacion,
            'evaluacion_ados_resultado': evaluacion_ados_resultado,
            'evaluacion_ados_observacion': evaluacion_ados_observacion,
            'evaluacion_ados_analisis': evaluacion_ados_analisis,
            'evaluacion_ados_conclusion': evaluacion_ados_conclusion,
            'evaluacion_ados_estado': evaluacion_ados_estado,
            'evaluacion_ados_estado_eva': evaluacion_ados_estado_eva,
            'evaluacion_ados_afesoc_com': evaluacion_ados_afesoc_com,
            'evaluacion_ados_afecsoc_inter': evaluacion_ados_afecsoc_inter,
            'evaluacion_ados_compor_res': evaluacion_ados_compor_res,
            'evaluacion_ados_punt_glob': evaluacion_ados_punt_glob,
            'evaluacion_ados_edad_crono': evaluacion_ados_edad_crono,
            'evaluacion_fonoaudio_id_eval_fonoaudio': evaluacion_fonoaudio_id_eval_fonoaudio,
            'evaluacion_fonoaudio_id_estudiante': evaluacion_fonoaudio_id_estudiante,
            'evaluacion_fonoaudio_rutdv': evaluacion_fonoaudio_rutdv,
            'evaluacion_fonoaudio_rut_evaluador': evaluacion_fonoaudio_rut_evaluador,
            'evaluacion_fonoaudio_gestion': evaluacion_fonoaudio_gestion,
            'evaluacion_fonoaudio_fecha_proceso': evaluacion_fonoaudio_fecha_proceso,
            'evaluacion_fonoaudio_semestre': evaluacion_fonoaudio_semestre,
            'evaluacion_fonoaudio_fecha_diagnostico': evaluacion_fonoaudio_fecha_diagnostico,
            'evaluacion_fonoaudio_tipoevaluacion': evaluacion_fonoaudio_tipoevaluacion,
            'evaluacion_fonoaudio_par_reev': evaluacion_fonoaudio_par_reev,
            'evaluacion_fonoaudio_par_teprosif': evaluacion_fonoaudio_par_teprosif,
            'evaluacion_fonoaudio_par_tecal': evaluacion_fonoaudio_par_tecal,
            'evaluacion_fonoaudio_par_stsgr': evaluacion_fonoaudio_par_stsgr,
            'evaluacion_fonoaudio_par_stsge': evaluacion_fonoaudio_par_stsge,
            'evaluacion_fonoaudio_par_idtel': evaluacion_fonoaudio_par_idtel,
            'evaluacion_fonoaudio_teprosif_infde': evaluacion_fonoaudio_teprosif_infde,
            'evaluacion_fonoaudio_teprosif_infpun': evaluacion_fonoaudio_teprosif_infpun,
            'evaluacion_fonoaudio_teprosif_infren': evaluacion_fonoaudio_teprosif_infren,
            'evaluacion_fonoaudio_tecal_global_infde': evaluacion_fonoaudio_tecal_global_infde,
            'evaluacion_fonoaudio_tecal_global_infpunt': evaluacion_fonoaudio_tecal_global_infpunt,
            'evaluacion_fonoaudio_tecal_global_infren': evaluacion_fonoaudio_tecal_global_infren,
            'evaluacion_fonoaudio_tecal_voc_infde': evaluacion_fonoaudio_tecal_voc_infde,
            'evaluacion_fonoaudio_tecal_voc_infpunt': evaluacion_fonoaudio_tecal_voc_infpunt,
            'evaluacion_fonoaudio_tecal_voc_infren': evaluacion_fonoaudio_tecal_voc_infren,
            'evaluacion_fonoaudio_tecal_morf_infde': evaluacion_fonoaudio_tecal_morf_infde,
            'evaluacion_fonoaudio_tecal_morf_infpunt': evaluacion_fonoaudio_tecal_morf_infpunt,
            'evaluacion_fonoaudio_tecal_morf_infren': evaluacion_fonoaudio_tecal_morf_infren,
            'evaluacion_fonoaudio_tecal_sint_infde': evaluacion_fonoaudio_tecal_sint_infde,
            'evaluacion_fonoaudio_tecal_sint_infpunt': evaluacion_fonoaudio_tecal_sint_infpunt,
            'evaluacion_fonoaudio_tecal_sint_infren': evaluacion_fonoaudio_tecal_sint_infren,
            'evaluacion_fonoaudio_stsgr_infde': evaluacion_fonoaudio_stsgr_infde,
            'evaluacion_fonoaudio_stsgr_infpunt': evaluacion_fonoaudio_stsgr_infpunt,
            'evaluacion_fonoaudio_stsgr_infper': evaluacion_fonoaudio_stsgr_infper,
            'evaluacion_fonoaudio_stsgr_infren': evaluacion_fonoaudio_stsgr_infren,
            'evaluacion_fonoaudio_stsge_infde': evaluacion_fonoaudio_stsge_infde,
            'evaluacion_fonoaudio_stsge_infpunt': evaluacion_fonoaudio_stsge_infpunt,
            'evaluacion_fonoaudio_stsge_infper': evaluacion_fonoaudio_stsge_infper,
            'evaluacion_fonoaudio_stsge_infren': evaluacion_fonoaudio_stsge_infren,
            'evaluacion_fonoaudio_idtel1f_infpunt': evaluacion_fonoaudio_idtel1f_infpunt,
            'evaluacion_fonoaudio_idtel1f_infcor': evaluacion_fonoaudio_idtel1f_infcor,
            'evaluacion_fonoaudio_idtel1m_infpunt': evaluacion_fonoaudio_idtel1m_infpunt,
            'evaluacion_fonoaudio_idtel1m_infcor': evaluacion_fonoaudio_idtel1m_infcor,
            'evaluacion_fonoaudio_idtel1s_infpunt': evaluacion_fonoaudio_idtel1s_infpunt,
            'evaluacion_fonoaudio_idtel1s_infcor': evaluacion_fonoaudio_idtel1s_infcor,
            'evaluacion_fonoaudio_idtel1p_infpunt': evaluacion_fonoaudio_idtel1p_infpunt,
            'evaluacion_fonoaudio_idtel1p_infcor': evaluacion_fonoaudio_idtel1p_infcor,
            'evaluacion_fonoaudio_idtel1t_infpunt': evaluacion_fonoaudio_idtel1t_infpunt,
            'evaluacion_fonoaudio_idtel1t_infcor': evaluacion_fonoaudio_idtel1t_infcor,
            'evaluacion_fonoaudio_idtel1rp_infpunt': evaluacion_fonoaudio_idtel1rp_infpunt,
            'evaluacion_fonoaudio_idtel1rp_infcor': evaluacion_fonoaudio_idtel1rp_infcor,
            'evaluacion_fonoaudio_idtel1sp_infpunt': evaluacion_fonoaudio_idtel1sp_infpunt,
            'evaluacion_fonoaudio_idtel1sp_infcor': evaluacion_fonoaudio_idtel1sp_infcor,
            'evaluacion_fonoaudio_idtel1sa_infpunt': evaluacion_fonoaudio_idtel1sa_infpunt,
            'evaluacion_fonoaudio_idtel1sa_infcor': evaluacion_fonoaudio_idtel1sa_infcor,
            'evaluacion_fonoaudio_idtel1rf_infpunt': evaluacion_fonoaudio_idtel1rf_infpunt,
            'evaluacion_fonoaudio_idtel1rf_infcor': evaluacion_fonoaudio_idtel1rf_infcor,
            'evaluacion_fonoaudio_idtel1rm_infpunt': evaluacion_fonoaudio_idtel1rm_infpunt,
            'evaluacion_fonoaudio_idtel1rm_infcor': evaluacion_fonoaudio_idtel1rm_infcor,
            'evaluacion_fonoaudio_idtel1rc_infpunt': evaluacion_fonoaudio_idtel1rc_infpunt,
            'evaluacion_fonoaudio_idtel1trc_infcor': evaluacion_fonoaudio_idtel1trc_infcor,
            'evaluacion_fonoaudio_idtel1fh_infpunt': evaluacion_fonoaudio_idtel1fh_infpunt,
            'evaluacion_fonoaudio_idtel1fh_infcor': evaluacion_fonoaudio_idtel1fh_infcor,
            'evaluacion_fonoaudio_idtel1tot_infpunt': evaluacion_fonoaudio_idtel1tot_infpunt,
            'evaluacion_fonoaudio_idtel1tot_infcor': evaluacion_fonoaudio_idtel1tot_infcor,
            'evaluacion_fonoaudio_idtel2f_infpunt': evaluacion_fonoaudio_idtel2f_infpunt,
            'evaluacion_fonoaudio_idtel2f_infcor': evaluacion_fonoaudio_idtel2f_infcor,
            'evaluacion_fonoaudio_idtel2m_infpunt': evaluacion_fonoaudio_idtel2m_infpunt,
            'evaluacion_fonoaudio_idtel2m_infcor': evaluacion_fonoaudio_idtel2m_infcor,
            'evaluacion_fonoaudio_idtel2s_infpunt': evaluacion_fonoaudio_idtel2s_infpunt,
            'evaluacion_fonoaudio_idtel2s_infcor': evaluacion_fonoaudio_idtel2s_infcor,
            'evaluacion_fonoaudio_idtel2p_infpunt': evaluacion_fonoaudio_idtel2p_infpunt,
            'evaluacion_fonoaudio_idtel2p_infcor': evaluacion_fonoaudio_idtel2p_infcor,
            'evaluacion_fonoaudio_idtel2t_infpunt': evaluacion_fonoaudio_idtel2t_infpunt,
            'evaluacion_fonoaudio_idtel2t_infcor': evaluacion_fonoaudio_idtel2t_infcor,
            'evaluacion_fonoaudio_idtel2rp_infpunt': evaluacion_fonoaudio_idtel2rp_infpunt,
            'evaluacion_fonoaudio_idtel2rp_infcor': evaluacion_fonoaudio_idtel2rp_infcor,
            'evaluacion_fonoaudio_idtel2sp_infpunt': evaluacion_fonoaudio_idtel2sp_infpunt,
            'evaluacion_fonoaudio_idtel2sp_infcor': evaluacion_fonoaudio_idtel2sp_infcor,
            'evaluacion_fonoaudio_idtel2sa_infpunt': evaluacion_fonoaudio_idtel2sa_infpunt,
            'evaluacion_fonoaudio_idtel2sa_infcor': evaluacion_fonoaudio_idtel2sa_infcor,
            'evaluacion_fonoaudio_idtel2rf_infpunt': evaluacion_fonoaudio_idtel2rf_infpunt,
            'evaluacion_fonoaudio_idtel2rf_infcor': evaluacion_fonoaudio_idtel2rf_infcor,
            'evaluacion_fonoaudio_idtel2rm_infpunt': evaluacion_fonoaudio_idtel2rm_infpunt,
            'evaluacion_fonoaudio_idtel2rm_infcor': evaluacion_fonoaudio_idtel2rm_infcor,
            'evaluacion_fonoaudio_idtel2rc_infpunt': evaluacion_fonoaudio_idtel2rc_infpunt,
            'evaluacion_fonoaudio_idtel2trc_infcor': evaluacion_fonoaudio_idtel2trc_infcor,
            'evaluacion_fonoaudio_idtel2fh_infpunt': evaluacion_fonoaudio_idtel2fh_infpunt,
            'evaluacion_fonoaudio_idtel2fh_infcor': evaluacion_fonoaudio_idtel2fh_infcor,
            'evaluacion_fonoaudio_idtel2tot_infpunt': evaluacion_fonoaudio_idtel2tot_infpunt,
            'evaluacion_fonoaudio_idtel2tot_infcor': evaluacion_fonoaudio_idtel2tot_infcor,
            'evaluacion_fonoaudio_pefes1ec_infpunt': evaluacion_fonoaudio_pefes1ec_infpunt,
            'evaluacion_fonoaudio_pefes1ec_infcor': evaluacion_fonoaudio_pefes1ec_infcor,
            'evaluacion_fonoaudio_pefes1rtu_infpunt': evaluacion_fonoaudio_pefes1rtu_infpunt,
            'evaluacion_fonoaudio_pefes1rtu_infcor': evaluacion_fonoaudio_pefes1rtu_infcor,
            'evaluacion_fonoaudio_pefes1d_infpunt': evaluacion_fonoaudio_pefes1d_infpunt,
            'evaluacion_fonoaudio_pefes1d_infcor': evaluacion_fonoaudio_pefes1d_infcor,
            'evaluacion_fonoaudio_pefes1sv_infpunt': evaluacion_fonoaudio_pefes1sv_infpunt,
            'evaluacion_fonoaudio_pefes1sv_infcor': evaluacion_fonoaudio_pefes1sv_infcor,
            'evaluacion_fonoaudio_pefes1aa_infpunt': evaluacion_fonoaudio_pefes1aa_infpunt,
            'evaluacion_fonoaudio_pefes1aa_infcor': evaluacion_fonoaudio_pefes1aa_infcor,
            'evaluacion_fonoaudio_pefes1sa_infpunt': evaluacion_fonoaudio_pefes1sa_infpunt,
            'evaluacion_fonoaudio_pefes1sa_infcor': evaluacion_fonoaudio_pefes1sa_infcor,
            'evaluacion_fonoaudio_pefes1clf_infpunt': evaluacion_fonoaudio_pefes1clf_infpunt,
            'evaluacion_fonoaudio_pefes1clf_infcor': evaluacion_fonoaudio_pefes1clf_infcor,
            'evaluacion_fonoaudio_pefes1tota_infpunt': evaluacion_fonoaudio_pefes1tota_infpunt,
            'evaluacion_fonoaudio_pefes1tota_infcor': evaluacion_fonoaudio_pefes1tota_infcor,
            'evaluacion_fonoaudio_pefem1co_infpunt': evaluacion_fonoaudio_pefem1co_infpunt,
            'evaluacion_fonoaudio_pefem1co_infcor': evaluacion_fonoaudio_pefem1co_infcor,
            'evaluacion_fonoaudio_pefem1com_infpunt': evaluacion_fonoaudio_pefem1com_infpunt,
            'evaluacion_fonoaudio_pefem1com_infcor': evaluacion_fonoaudio_pefem1com_infcor,
            'evaluacion_fonoaudio_pefem1n_infpunt': evaluacion_fonoaudio_pefem1n_infpunt,
            'evaluacion_fonoaudio_pefem1n_infcor': evaluacion_fonoaudio_pefem1n_infcor,
            'evaluacion_fonoaudio_pefem1desc_infpunt': evaluacion_fonoaudio_pefem1desc_infpunt,
            'evaluacion_fonoaudio_pefem1desc_infcor': evaluacion_fonoaudio_pefem1desc_infcor,
            'evaluacion_fonoaudio_pefem1arg_infpunt': evaluacion_fonoaudio_pefem1arg_infpunt,
            'evaluacion_fonoaudio_pefem1arg_infcor': evaluacion_fonoaudio_pefem1arg_infcor,
            'evaluacion_fonoaudio_pefem1totb_infpunt': evaluacion_fonoaudio_pefem1totb_infpunt,
            'evaluacion_fonoaudio_pefem1totb_infcor': evaluacion_fonoaudio_pefem1totb_infcor,
            'evaluacion_fonoaudio_pefe1totab_infpunt': evaluacion_fonoaudio_pefe1totab_infpunt,
            'evaluacion_fonoaudio_pefe1totab_infcor': evaluacion_fonoaudio_pefe1totab_infcor,
            'evaluacion_fonoaudio_pefe1ren_infpunt': evaluacion_fonoaudio_pefe1ren_infpunt,
            'evaluacion_fonoaudio_pefes2mv_infpunt': evaluacion_fonoaudio_pefes2mv_infpunt,
            'evaluacion_fonoaudio_pefes2mv_infcor': evaluacion_fonoaudio_pefes2mv_infcor,
            'evaluacion_fonoaudio_pefes2sa_infpunt': evaluacion_fonoaudio_pefes2sa_infpunt,
            'evaluacion_fonoaudio_pefes2sa_infcor': evaluacion_fonoaudio_pefes2sa_infcor,
            'evaluacion_fonoaudio_pefes2ec_infpunt': evaluacion_fonoaudio_pefes2ec_infpunt,
            'evaluacion_fonoaudio_pefes2ec_infcor': evaluacion_fonoaudio_pefes2ec_infcor,
            'evaluacion_fonoaudio_pefes2lf_infpunt': evaluacion_fonoaudio_pefes2lf_infpunt,
            'evaluacion_fonoaudio_pefes2lf_infcor': evaluacion_fonoaudio_pefes2lf_infcor,
            'evaluacion_fonoaudio_pefes2tota_infpunt': evaluacion_fonoaudio_pefes2tota_infpunt,
            'evaluacion_fonoaudio_pefes2tota_infcor': evaluacion_fonoaudio_pefes2tota_infcor,
            'evaluacion_fonoaudio_pefem2co_infpunt': evaluacion_fonoaudio_pefem2co_infpunt,
            'evaluacion_fonoaudio_pefem2co_infcor': evaluacion_fonoaudio_pefem2co_infcor,
            'evaluacion_fonoaudio_pefem2ucs_infpunt': evaluacion_fonoaudio_pefem2ucs_infpunt,
            'evaluacion_fonoaudio_pefem2ucs_infcor': evaluacion_fonoaudio_pefem2ucs_infcor,
            'evaluacion_fonoaudio_pefem2md_infpunt': evaluacion_fonoaudio_pefem2md_infpunt,
            'evaluacion_fonoaudio_pefem2md_infcor': evaluacion_fonoaudio_pefem2md_infcor,
            'evaluacion_fonoaudio_pefem2com_infpunt': evaluacion_fonoaudio_pefem2com_infpunt,
            'evaluacion_fonoaudio_pefem2com_infcor': evaluacion_fonoaudio_pefem2com_infcor,
            'evaluacion_fonoaudio_pefem2totb_infpunt': evaluacion_fonoaudio_pefem2totb_infpunt,
            'evaluacion_fonoaudio_pefem2totb_infcor': evaluacion_fonoaudio_pefem2totb_infcor,
            'evaluacion_fonoaudio_pefep2sit_infpunt': evaluacion_fonoaudio_pefep2sit_infpunt,
            'evaluacion_fonoaudio_pefep2sit_infcor': evaluacion_fonoaudio_pefep2sit_infcor,
            'evaluacion_fonoaudio_pefep2totc_infpunt': evaluacion_fonoaudio_pefep2totc_infpunt,
            'evaluacion_fonoaudio_pefep2totc_infcor': evaluacion_fonoaudio_pefep2totc_infcor,
            'evaluacion_fonoaudio_pefe2totabc_infpunt': evaluacion_fonoaudio_pefe2totabc_infpunt,
            'evaluacion_fonoaudio_pefe2totabc_infcor': evaluacion_fonoaudio_pefe2totabc_infcor,
            'evaluacion_fonoaudio_pefe2ren_infpunt': evaluacion_fonoaudio_pefe2ren_infpunt,
            'evaluacion_fonoaudio_predis_infpunt': evaluacion_fonoaudio_predis_infpunt,
            'evaluacion_fonoaudio_predis_infcor': evaluacion_fonoaudio_predis_infcor,
            'evaluacion_fonoaudio_predicl1_infpunt': evaluacion_fonoaudio_predicl1_infpunt,
            'evaluacion_fonoaudio_predicl1_infcor': evaluacion_fonoaudio_predicl1_infcor,
            'evaluacion_fonoaudio_predia_infpunt': evaluacion_fonoaudio_predia_infpunt,
            'evaluacion_fonoaudio_predia_infcor': evaluacion_fonoaudio_predia_infcor,
            'evaluacion_fonoaudio_predicl2_infpunt': evaluacion_fonoaudio_predicl2_infpunt,
            'evaluacion_fonoaudio_predicl2_infcor': evaluacion_fonoaudio_predicl2_infcor,
            'evaluacion_fonoaudio_prediinf_infpunt': evaluacion_fonoaudio_prediinf_infpunt,
            'evaluacion_fonoaudio_prediinf_infcor': evaluacion_fonoaudio_prediinf_infcor,
            'evaluacion_fonoaudio_preditota_infpunt': evaluacion_fonoaudio_preditota_infpunt,
            'evaluacion_fonoaudio_preditota_infcor': evaluacion_fonoaudio_preditota_infcor,
            'evaluacion_fonoaudio_prediptot_infpunt': evaluacion_fonoaudio_prediptot_infpunt,
            'evaluacion_fonoaudio_prediptot_infcor': evaluacion_fonoaudio_prediptot_infcor,
            'evaluacion_fonoaudio_predide_infpunt': evaluacion_fonoaudio_predide_infpunt,
            'evaluacion_fonoaudio_predide_infcor': evaluacion_fonoaudio_predide_infcor,
            'evaluacion_fonoaudio_predin_infpunt': evaluacion_fonoaudio_predin_infpunt,
            'evaluacion_fonoaudio_predin_infcor': evaluacion_fonoaudio_predin_infcor,
            'evaluacion_fonoaudio_preditotf_infpunt': evaluacion_fonoaudio_preditotf_infpunt,
            'evaluacion_fonoaudio_preditotf_infcor': evaluacion_fonoaudio_preditotf_infcor,
            'evaluacion_fonoaudio_predisitotc_infpunt': evaluacion_fonoaudio_predisitotc_infpunt,
            'evaluacion_fonoaudio_predisitotc_infcor': evaluacion_fonoaudio_predisitotc_infcor,
            'evaluacion_fonoaudio_predifpp': evaluacion_fonoaudio_predifpp,
            'evaluacion_fonoaudio_predife': evaluacion_fonoaudio_predife,
            'evaluacion_fonoaudio_predifom': evaluacion_fonoaudio_predifom,
            'evaluacion_fonoaudio_predifpm': evaluacion_fonoaudio_predifpm,
            'evaluacion_fonoaudio_predifm': evaluacion_fonoaudio_predifm,
            'evaluacion_fonoaudio_predifapp': evaluacion_fonoaudio_predifapp,
            'evaluacion_fonoaudio_predifcs': evaluacion_fonoaudio_predifcs,
            'evaluacion_fonoaudio_predinprep': evaluacion_fonoaudio_predinprep,
            'evaluacion_fonoaudio_predinnacc': evaluacion_fonoaudio_predinnacc,
            'evaluacion_fonoaudio_predinnobs': evaluacion_fonoaudio_predinnobs,
            'evaluacion_fonoaudio_predinres': evaluacion_fonoaudio_predinres,
            'evaluacion_fonoaudio_predinepc': evaluacion_fonoaudio_predinepc,
            'evaluacion_fonoaudio_predinfin': evaluacion_fonoaudio_predinfin,
            'evaluacion_fonoaudio_predincoms': evaluacion_fonoaudio_predincoms,
            'evaluacion_fonoaudio_predicte': evaluacion_fonoaudio_predicte,
            'evaluacion_fonoaudio_predicre': evaluacion_fonoaudio_predicre,
            'evaluacion_fonoaudio_predicrc': evaluacion_fonoaudio_predicrc,
            'evaluacion_fonoaudio_predictm': evaluacion_fonoaudio_predictm,
            'evaluacion_fonoaudio_predictd': evaluacion_fonoaudio_predictd,
            'evaluacion_fonoaudio_predictem': evaluacion_fonoaudio_predictem,
            'evaluacion_fonoaudio_predicrelt': evaluacion_fonoaudio_predicrelt,
            'evaluacion_fonoaudio_predicrelc': evaluacion_fonoaudio_predicrelc,
            'evaluacion_fonoaudio_predictipm': evaluacion_fonoaudio_predictipm,
            'evaluacion_fonoaudio_predicntotn': evaluacion_fonoaudio_predicntotn,
            'evaluacion_fonoaudio_habla': evaluacion_fonoaudio_habla,
            'evaluacion_fonoaudio_nivel_fonetico': evaluacion_fonoaudio_nivel_fonetico,
            'evaluacion_fonoaudio_nivel_semantico': evaluacion_fonoaudio_nivel_semantico,
            'evaluacion_fonoaudio_nivel_morfosin': evaluacion_fonoaudio_nivel_morfosin,
            'evaluacion_fonoaudio_nivel_pragmatico': evaluacion_fonoaudio_nivel_pragmatico,
            'evaluacion_fonoaudio_sugerencias': evaluacion_fonoaudio_sugerencias,
            'evaluacion_fonoaudio_fortalezas': evaluacion_fonoaudio_fortalezas,
            'evaluacion_fonoaudio_debilidades': evaluacion_fonoaudio_debilidades,
            'evaluacion_fonoaudio_par_eva_pai_comunicacional': evaluacion_fonoaudio_par_eva_pai_comunicacional,
            'evaluacion_fonoaudio_puntaje': evaluacion_fonoaudio_puntaje,
            'evaluacion_fonoaudio_estado': evaluacion_fonoaudio_estado,
            'evaluacion_fonoaudio_estado_eva': evaluacion_fonoaudio_estado_eva,
            'evaluacion_fonoaudio_stsge_de': evaluacion_fonoaudio_stsge_de,
            'evaluacion_fonoaudio_stsge_punt': evaluacion_fonoaudio_stsge_punt,
            'evaluacion_fonoaudio_stsge_per': evaluacion_fonoaudio_stsge_per,
            'evaluacion_fonoaudio_stsge_ren': evaluacion_fonoaudio_stsge_ren,
            'evaluacion_fonoaudio_idtel2p_invsil': evaluacion_fonoaudio_idtel2p_invsil,
            'evaluacion_fonoaudio_idtel2c_invsil': evaluacion_fonoaudio_idtel2c_invsil,
            'evaluacion_fonoaudio_idtel2p_unfon': evaluacion_fonoaudio_idtel2p_unfon,
            'evaluacion_fonoaudio_idtel2c_unfon': evaluacion_fonoaudio_idtel2c_unfon,
            'evaluacion_fonoaudio_intel2p_relat': evaluacion_fonoaudio_intel2p_relat,
            'evaluacion_fonoaudio_intel2c_relat': evaluacion_fonoaudio_intel2c_relat,
            'evaluacion_fonoaudio_intel2p_formcon': evaluacion_fonoaudio_intel2p_formcon,
            'evaluacion_fonoaudio_intel2c_formcon': evaluacion_fonoaudio_intel2c_formcon,
            'evaluacion_fonoaudio_intel2c_recon': evaluacion_fonoaudio_intel2c_recon,
            'evaluacion_fonoaudio_intel2p_resin': evaluacion_fonoaudio_intel2p_resin,
            'evaluacion_fonoaudio_pefe1sp_evcat': evaluacion_fonoaudio_pefe1sp_evcat,
            'evaluacion_fonoaudio_pefe1sc_evcat': evaluacion_fonoaudio_pefe1sc_evcat,
            'evaluacion_fonoaudio_pefe1sp_def': evaluacion_fonoaudio_pefe1sp_def,
            'evaluacion_fonoaudio_pefe1sc_def': evaluacion_fonoaudio_pefe1sc_def,
            'evaluacion_fonoaudio_pefe1sp_aud': evaluacion_fonoaudio_pefe1sp_aud,
            'evaluacion_fonoaudio_pefe1sc_aud': evaluacion_fonoaudio_pefe1sc_aud,
            'evaluacion_fonoaudio_pefe1sp_cont': evaluacion_fonoaudio_pefe1sp_cont,
            'evaluacion_fonoaudio_pefe1sc_cont': evaluacion_fonoaudio_pefe1sc_cont,
            'evaluacion_fonoaudio_pefe1sp_tota': evaluacion_fonoaudio_pefe1sp_tota,
            'evaluacion_fonoaudio_pefe1sc_tota': evaluacion_fonoaudio_pefe1sc_tota,
            'evaluacion_fonoaudio_pefe1mp_orext': evaluacion_fonoaudio_pefe1mp_orext,
            'evaluacion_fonoaudio_pefe1mc_orext': evaluacion_fonoaudio_pefe1mc_orext,
            'evaluacion_fonoaudio_pefe1mp_compor': evaluacion_fonoaudio_pefe1mp_compor,
            'evaluacion_fonoaudio_pefe1mc_compor': evaluacion_fonoaudio_pefe1mc_compor,
            'evaluacion_fonoaudio_pefe1mp_narr': evaluacion_fonoaudio_pefe1mp_narr,
            'evaluacion_fonoaudio_pefe1mc_narr': evaluacion_fonoaudio_pefe1mc_narr,
            'evaluacion_fonoaudio_pefe1mp_desc': evaluacion_fonoaudio_pefe1mp_desc,
            'evaluacion_fonoaudio_pefe1mc_desc': evaluacion_fonoaudio_pefe1mc_desc,
            'evaluacion_fonoaudio_pefe1mp_lenges': evaluacion_fonoaudio_pefe1mp_lenges,
            'evaluacion_fonoaudio_pefe1mc_lenges': evaluacion_fonoaudio_pefe1mc_lenges,
            'evaluacion_fonoaudio_pefe1mp_totb': evaluacion_fonoaudio_pefe1mp_totb,
            'evaluacion_fonoaudio_pefe1mc_totb': evaluacion_fonoaudio_pefe1mc_totb,
            'evaluacion_fonoaudio_pefe1cp_corel': evaluacion_fonoaudio_pefe1cp_corel,
            'evaluacion_fonoaudio_pefe1cc_corel': evaluacion_fonoaudio_pefe1cc_corel,
            'evaluacion_fonoaudio_pefe1cp_resit': evaluacion_fonoaudio_pefe1cp_resit,
            'evaluacion_fonoaudio_pefe1cc_resit': evaluacion_fonoaudio_pefe1cc_resit,
            'evaluacion_fonoaudio_pefe1cp_recab': evaluacion_fonoaudio_pefe1cp_recab,
            'evaluacion_fonoaudio_pefe1cc_recab': evaluacion_fonoaudio_pefe1cc_recab,
            'evaluacion_fonoaudio_pefe1cp_ejor': evaluacion_fonoaudio_pefe1cp_ejor,
            'evaluacion_fonoaudio_pefe1cc_ejor': evaluacion_fonoaudio_pefe1cc_ejor,
            'evaluacion_fonoaudio_pefe1cp_totc': evaluacion_fonoaudio_pefe1cp_totc,
            'evaluacion_fonoaudio_pefe1cc_totc': evaluacion_fonoaudio_pefe1cc_totc,
            'evaluacion_fonoaudio_pefe1cp_totabc': evaluacion_fonoaudio_pefe1cp_totabc,
            'evaluacion_fonoaudio_pefe1c_totcort': evaluacion_fonoaudio_pefe1c_totcort,
            'evaluacion_fonoaudio_pefe1_rend': evaluacion_fonoaudio_pefe1_rend,
            'evaluacion_fonoaudio_kelee1_conim': evaluacion_fonoaudio_kelee1_conim,
            'evaluacion_fonoaudio_kelee1_discau': evaluacion_fonoaudio_kelee1_discau,
            'evaluacion_fonoaudio_kelee1_idfon': evaluacion_fonoaudio_kelee1_idfon,
            'evaluacion_fonoaudio_kelee1_velden': evaluacion_fonoaudio_kelee1_velden,
            'evaluacion_fonoaudio_kelee1_consil': evaluacion_fonoaudio_kelee1_consil,
            'evaluacion_fonoaudio_kelee1_confon': evaluacion_fonoaudio_kelee1_confon,
            'evaluacion_fonoaudio_kelee1_voc': evaluacion_fonoaudio_kelee1_voc,
            'evaluacion_fonoaudio_kelee1_disc': evaluacion_fonoaudio_kelee1_disc,
            'evaluacion_fonoaudio_kelee1_leclog': evaluacion_fonoaudio_kelee1_leclog,
            'evaluacion_fonoaudio_kelee1_inf': evaluacion_fonoaudio_kelee1_inf,
            'evaluacion_fonoaudio_kelee1_prialf': evaluacion_fonoaudio_kelee1_prialf,
            'evaluacion_fonoaudio_kelee2_conlex': evaluacion_fonoaudio_kelee2_conlex,
            'evaluacion_fonoaudio_kelee2_confono': evaluacion_fonoaudio_kelee2_confono,
            'evaluacion_fonoaudio_kelee2_prialf': evaluacion_fonoaudio_kelee2_prialf,
            'evaluacion_fonoaudio_kelee2_deco': evaluacion_fonoaudio_kelee2_deco,
            'evaluacion_fonoaudio_kelee2_recvi': evaluacion_fonoaudio_kelee2_recvi,
            'evaluacion_fonoaudio_kelee2_conim': evaluacion_fonoaudio_kelee2_conim,
            'evaluacion_fonoaudio_kelee2_flulec': evaluacion_fonoaudio_kelee2_flulec,
            'evaluacion_fonoaudio_kelee2_vocab': evaluacion_fonoaudio_kelee2_vocab,
            'evaluacion_fonoaudio_kelee2_conmor': evaluacion_fonoaudio_kelee2_conmor,
            'evaluacion_fonoaudio_kelee2_contex': evaluacion_fonoaudio_kelee2_contex,
            'evaluacion_fonoaudio_kelee2_razver': evaluacion_fonoaudio_kelee2_razver,
            'evaluacion_fonoaudio_kelee2_sint': evaluacion_fonoaudio_kelee2_sint,
            'evaluacion_fonoaudio_kelee2_teomen': evaluacion_fonoaudio_kelee2_teomen,
            'evaluacion_fonoaudio_kelee2_motim': evaluacion_fonoaudio_kelee2_motim,
            'evaluacion_fonoaudio_kelee2_funej': evaluacion_fonoaudio_kelee2_funej,
            'evaluacion_fonoaudio_kelee2_habtra': evaluacion_fonoaudio_kelee2_habtra,
            'evaluacion_fonoaudio_kelee2_gentex': evaluacion_fonoaudio_kelee2_gentex,
            'evaluacion_fonoaudio_kelee2_etlec': evaluacion_fonoaudio_kelee2_etlec,
            'evaluacion_fonoaudio_kelee2_calec': evaluacion_fonoaudio_kelee2_calec,
            'evaluacion_fonoaudio_dsmiv_dsmv': evaluacion_fonoaudio_dsmiv_dsmv,
            'evaluacion_fonoaudio_fono_aula': evaluacion_fonoaudio_fono_aula,
            'evaluacion_fonoaudio_apoyo_comunicaional': evaluacion_fonoaudio_apoyo_comunicaional,
            'evaluacion_fonoaudio_avances_fonetico_fonologico': evaluacion_fonoaudio_avances_fonetico_fonologico,
            'evaluacion_fonoaudio_avances_semantico': evaluacion_fonoaudio_avances_semantico,
            'evaluacion_fonoaudio_avances_morfosintaxis': evaluacion_fonoaudio_avances_morfosintaxis,
            'evaluacion_fonoaudio_avances_pragmatica': evaluacion_fonoaudio_avances_pragmatica,
            'evaluacion_fonoaudio_equipo_transdisciplinario': evaluacion_fonoaudio_equipo_transdisciplinario,
            'evaluacion_fonoaudio_porcentaje_fono': evaluacion_fonoaudio_porcentaje_fono,
            'evaluacion_psico_id_eval_psico': evaluacion_psico_id_eval_psico,
            'evaluacion_psico_rutdv': evaluacion_psico_rutdv,
            'evaluacion_psico_gestion': evaluacion_psico_gestion,
            'evaluacion_psico_id_estudiante': evaluacion_psico_id_estudiante,
            'evaluacion_psico_semestre': evaluacion_psico_semestre,
            'evaluacion_psico_rut_evaluador': evaluacion_psico_rut_evaluador,
            'evaluacion_psico_fecha_evaluacion': evaluacion_psico_fecha_evaluacion,
            'evaluacion_psico_rut_proceso': evaluacion_psico_rut_proceso,
            'evaluacion_psico_fecha_proceso': evaluacion_psico_fecha_proceso,
            'evaluacion_psico_edad_social': evaluacion_psico_edad_social,
            'evaluacion_psico_edad_cronol': evaluacion_psico_edad_cronol,
            'evaluacion_psico_reev_w': evaluacion_psico_reev_w,
            'evaluacion_psico_psd_a': evaluacion_psico_psd_a,
            'evaluacion_psico_psd_b': evaluacion_psico_psd_b,
            'evaluacion_psico_pscca_a': evaluacion_psico_pscca_a,
            'evaluacion_psico_pscca_b': evaluacion_psico_pscca_b,
            'evaluacion_psico_psctda_a': evaluacion_psico_psctda_a,
            'evaluacion_psico_psctda_b': evaluacion_psico_psctda_b,
            'evaluacion_psico_pscoc_a': evaluacion_psico_pscoc_a,
            'evaluacion_psico_pscoc_b': evaluacion_psico_pscoc_b,
            'evaluacion_psico_cit_punt': evaluacion_psico_cit_punt,
            'evaluacion_psico_cit_per': evaluacion_psico_cit_per,
            'evaluacion_psico_cit_desc': evaluacion_psico_cit_desc,
            'evaluacion_psico_cit_diag': evaluacion_psico_cit_diag,
            'evaluacion_psico_cv_punt': evaluacion_psico_cv_punt,
            'evaluacion_psico_cv_per': evaluacion_psico_cv_per,
            'evaluacion_psico_cv_desc': evaluacion_psico_cv_desc,
            'evaluacion_psico_cv_diag': evaluacion_psico_cv_diag,
            'evaluacion_psico_ve_punt': evaluacion_psico_ve_punt,
            'evaluacion_psico_ve_per': evaluacion_psico_ve_per,
            'evaluacion_psico_ve_desc': evaluacion_psico_ve_desc,
            'evaluacion_psico_ve_diag': evaluacion_psico_ve_diag,
            'evaluacion_psico_rf_punt': evaluacion_psico_rf_punt,
            'evaluacion_psico_rf_per': evaluacion_psico_rf_per,
            'evaluacion_psico_rf_desc': evaluacion_psico_rf_desc,
            'evaluacion_psico_rf_diag': evaluacion_psico_rf_diag,
            'evaluacion_psico_mt_punt': evaluacion_psico_mt_punt,
            'evaluacion_psico_mt_per': evaluacion_psico_mt_per,
            'evaluacion_psico_mt_desc': evaluacion_psico_mt_desc,
            'evaluacion_psico_mt_diag': evaluacion_psico_mt_diag,
            'evaluacion_psico_vp_punt': evaluacion_psico_vp_punt,
            'evaluacion_psico_vp_per': evaluacion_psico_vp_per,
            'evaluacion_psico_vp_desc': evaluacion_psico_vp_desc,
            'evaluacion_psico_vp_diag': evaluacion_psico_vp_diag,
            'evaluacion_psico_ca_punt': evaluacion_psico_ca_punt,
            'evaluacion_psico_ca_per': evaluacion_psico_ca_per,
            'evaluacion_psico_ca_desc': evaluacion_psico_ca_desc,
            'evaluacion_psico_ca_diag': evaluacion_psico_ca_diag,
            'evaluacion_psico_cat': evaluacion_psico_cat,
            'evaluacion_psico_rp_punt': evaluacion_psico_rp_punt,
            'evaluacion_psico_rp_per': evaluacion_psico_rp_per,
            'evaluacion_psico_rp_desc': evaluacion_psico_rp_desc,
            'evaluacion_psico_rp_diag': evaluacion_psico_rp_diag,
            'evaluacion_psico_cc_punt': evaluacion_psico_cc_punt,
            'evaluacion_psico_cc_per': evaluacion_psico_cc_per,
            'evaluacion_psico_cc_desc': evaluacion_psico_cc_desc,
            'evaluacion_psico_cc_diag': evaluacion_psico_cc_diag,
            'evaluacion_psico_an_punt': evaluacion_psico_an_punt,
            'evaluacion_psico_an_per': evaluacion_psico_an_per,
            'evaluacion_psico_an_desc': evaluacion_psico_an_desc,
            'evaluacion_psico_an_diag': evaluacion_psico_an_diag,
            'evaluacion_psico_mr_punt': evaluacion_psico_mr_punt,
            'evaluacion_psico_mr_per': evaluacion_psico_mr_per,
            'evaluacion_psico_mr_desc': evaluacion_psico_mr_desc,
            'evaluacion_psico_mr_diag': evaluacion_psico_mr_diag,
            'evaluacion_psico_rd_punt': evaluacion_psico_rd_punt,
            'evaluacion_psico_rd_per': evaluacion_psico_rd_per,
            'evaluacion_psico_rd_desc': evaluacion_psico_rd_desc,
            'evaluacion_psico_rd_diag': evaluacion_psico_rd_diag,
            'evaluacion_psico_cl_punt': evaluacion_psico_cl_punt,
            'evaluacion_psico_cl_per': evaluacion_psico_cl_per,
            'evaluacion_psico_cl_desc': evaluacion_psico_cl_desc,
            'evaluacion_psico_cl_diag': evaluacion_psico_cl_diag,
            'evaluacion_psico_voc_punt': evaluacion_psico_voc_punt,
            'evaluacion_psico_voc_per': evaluacion_psico_voc_per,
            'evaluacion_psico_voc_desc': evaluacion_psico_voc_desc,
            'evaluacion_psico_voc_diag': evaluacion_psico_voc_diag,
            'evaluacion_psico_bal_punt': evaluacion_psico_bal_punt,
            'evaluacion_psico_bal_per': evaluacion_psico_bal_per,
            'evaluacion_psico_bal_desc': evaluacion_psico_bal_desc,
            'evaluacion_psico_bal_diag': evaluacion_psico_bal_diag,
            'evaluacion_psico_rv_punt': evaluacion_psico_rv_punt,
            'evaluacion_psico_rv_per': evaluacion_psico_rv_per,
            'evaluacion_psico_rv_desc': evaluacion_psico_rv_desc,
            'evaluacion_psico_rv_diag': evaluacion_psico_rv_diag,
            'evaluacion_psico_ri_punt': evaluacion_psico_ri_punt,
            'evaluacion_psico_ri_per': evaluacion_psico_ri_per,
            'evaluacion_psico_ri_desc': evaluacion_psico_ri_desc,
            'evaluacion_psico_ri_diag': evaluacion_psico_ri_diag,
            'evaluacion_psico_bs_punt': evaluacion_psico_bs_punt,
            'evaluacion_psico_bs_per': evaluacion_psico_bs_per,
            'evaluacion_psico_bs_desc': evaluacion_psico_bs_desc,
            'evaluacion_psico_bs_diag': evaluacion_psico_bs_diag,
            'evaluacion_psico_ari_punt': evaluacion_psico_ari_punt,
            'evaluacion_psico_ari_per': evaluacion_psico_ari_per,
            'evaluacion_psico_ari_desc': evaluacion_psico_ari_desc,
            'evaluacion_psico_ari_diag': evaluacion_psico_ari_diag,
            'evaluacion_psico_inf_punt': evaluacion_psico_inf_punt,
            'evaluacion_psico_inf_per': evaluacion_psico_inf_per,
            'evaluacion_psico_inf_desc': evaluacion_psico_inf_desc,
            'evaluacion_psico_inf_diag': evaluacion_psico_inf_diag,
            'evaluacion_psico_hab_con': evaluacion_psico_hab_con,
            'evaluacion_psico_hab_soc': evaluacion_psico_hab_soc,
            'evaluacion_psico_hab_pra': evaluacion_psico_hab_pra,
            'evaluacion_psico_icapmot_punt': evaluacion_psico_icapmot_punt,
            'evaluacion_psico_icapmot_desc': evaluacion_psico_icapmot_desc,
            'evaluacion_psico_icapsoc_punt': evaluacion_psico_icapsoc_punt,
            'evaluacion_psico_icapsoc_desc': evaluacion_psico_icapsoc_desc,
            'evaluacion_psico_icapper_punt': evaluacion_psico_icapper_punt,
            'evaluacion_psico_icapper_desc': evaluacion_psico_icapper_desc,
            'evaluacion_psico_icapdia_punt': evaluacion_psico_icapdia_punt,
            'evaluacion_psico_icapdia_desc': evaluacion_psico_icapdia_desc,
            'evaluacion_psico_psicotda': evaluacion_psico_psicotda,
            'evaluacion_psico_evtda': evaluacion_psico_evtda,
            'evaluacion_psico_tr_punt': evaluacion_psico_tr_punt,
            'evaluacion_psico_tr_comp': evaluacion_psico_tr_comp,
            'evaluacion_psico_ta_punt': evaluacion_psico_ta_punt,
            'evaluacion_psico_ta_comp': evaluacion_psico_ta_comp,
            'evaluacion_psico_o_punt': evaluacion_psico_o_punt,
            'evaluacion_psico_o_desc': evaluacion_psico_o_desc,
            'evaluacion_psico_o_comp': evaluacion_psico_o_comp,
            'evaluacion_psico_c_desc': evaluacion_psico_c_desc,
            'evaluacion_psico_c_punt': evaluacion_psico_c_punt,
            'evaluacion_psico_c_comp': evaluacion_psico_c_comp,
            'evaluacion_psico_tot_punt': evaluacion_psico_tot_punt,
            'evaluacion_psico_tot_desc': evaluacion_psico_tot_desc,
            'evaluacion_psico_tot_comp': evaluacion_psico_tot_comp,
            'evaluacion_psico_con_desc': evaluacion_psico_con_desc,
            'evaluacion_psico_con_punt': evaluacion_psico_con_punt,
            'evaluacion_psico_con_comp': evaluacion_psico_con_comp,
            'evaluacion_psico_var_comp': evaluacion_psico_var_comp,
            'evaluacion_psico_var_desc': evaluacion_psico_var_desc,
            'evaluacion_psico_var_punt': evaluacion_psico_var_punt,
            'evaluacion_psico_tmta_desc': evaluacion_psico_tmta_desc,
            'evaluacion_psico_tmta_time': evaluacion_psico_tmta_time,
            'evaluacion_psico_tmtb_desc': evaluacion_psico_tmtb_desc,
            'evaluacion_psico_tmtb_time': evaluacion_psico_tmtb_time,
            'evaluacion_psico_obser_psi': evaluacion_psico_obser_psi,
            'evaluacion_psico_tda': evaluacion_psico_tda,
            'evaluacion_psico_tipologia': evaluacion_psico_tipologia,
            'evaluacion_psico_fortalezas': evaluacion_psico_fortalezas,
            'evaluacion_psico_debilidades': evaluacion_psico_debilidades,
            'evaluacion_psico_fun_pie': evaluacion_psico_fun_pie,
            'evaluacion_psico_sugerencia': evaluacion_psico_sugerencia,
            'evaluacion_psico_evapaicog': evaluacion_psico_evapaicog,
            'evaluacion_psico_puntaje': evaluacion_psico_puntaje,
            'evaluacion_psico_estado': evaluacion_psico_estado,
            'evaluacion_psico_estado_eva': evaluacion_psico_estado_eva,
            'evaluacion_psico_errores_tmta': evaluacion_psico_errores_tmta,
            'evaluacion_psico_errores_tmtb': evaluacion_psico_errores_tmtb,
            'evaluacion_psico_porcentaje_psico': evaluacion_psico_porcentaje_psico,
            'evaluacion_psicope_id_eval_psicope': evaluacion_psicope_id_eval_psicope,
            'evaluacion_psicope_gestion': evaluacion_psicope_gestion,
            'evaluacion_psicope_id_estudiante': evaluacion_psicope_id_estudiante,
            'evaluacion_psicope_semestre': evaluacion_psicope_semestre,
            'evaluacion_psicope_rutdv': evaluacion_psicope_rutdv,
            'evaluacion_psicope_rut_evaluador': evaluacion_psicope_rut_evaluador,
            'evaluacion_psicope_fecha_evaluacion': evaluacion_psicope_fecha_evaluacion,
            'evaluacion_psicope_fecha_proceso': evaluacion_psicope_fecha_proceso,
            'evaluacion_psicope_par_reev': evaluacion_psicope_par_reev,
            'evaluacion_psicope_pspd_eval': evaluacion_psicope_pspd_eval,
            'evaluacion_psicope_pspd_tabdea': evaluacion_psicope_pspd_tabdea,
            'evaluacion_psicope_pspd_dea': evaluacion_psicope_pspd_dea,
            'evaluacion_psicope_discrepancias': evaluacion_psicope_discrepancias,
            'evaluacion_psicope_pspd_igc': evaluacion_psicope_pspd_igc,
            'evaluacion_psicope_pspd_igl': evaluacion_psicope_pspd_igl,
            'evaluacion_psicope_pspd_iige': evaluacion_psicope_pspd_iige,
            'evaluacion_psicope_pspd_igm': evaluacion_psicope_pspd_igm,
            'evaluacion_psicope_pspd_iprom': evaluacion_psicope_pspd_iprom,
            'evaluacion_psicope_pspd_criterio': evaluacion_psicope_pspd_criterio,
            'evaluacion_psicope_pse2023a_fi': evaluacion_psicope_pse2023a_fi,
            'evaluacion_psicope_pse2023a_fe': evaluacion_psicope_pse2023a_fe,
            'evaluacion_psicope_pse2023a_fo': evaluacion_psicope_pse2023a_fo,
            'evaluacion_psicope_pse2023a_pap': evaluacion_psicope_pse2023a_pap,
            'evaluacion_psicope_pse2023a_criterio': evaluacion_psicope_pse2023a_criterio,
            'evaluacion_psicope_pse2024b_feb': evaluacion_psicope_pse2024b_feb,
            'evaluacion_psicope_pse2024b_criterio': evaluacion_psicope_pse2024b_criterio,
            'evaluacion_psicope_fortalezas': evaluacion_psicope_fortalezas,
            'evaluacion_psicope_debilidades': evaluacion_psicope_debilidades,
            'evaluacion_psicope_sugerencias': evaluacion_psicope_sugerencias,
            'evaluacion_psicope_predominio_lateralidad': evaluacion_psicope_predominio_lateralidad,
            'evaluacion_psicope_predominio_hemisferio': evaluacion_psicope_predominio_hemisferio,
            'evaluacion_psicope_conducta': evaluacion_psicope_conducta,
            'evaluacion_psicope_intereses': evaluacion_psicope_intereses,
            'evaluacion_psicope_puntaje': evaluacion_psicope_puntaje,
            'evaluacion_psicope_logro': evaluacion_psicope_logro,
            'evaluacion_psicope_estado': evaluacion_psicope_estado,
            'evaluacion_psicope_estado_eva': evaluacion_psicope_estado_eva,
            'evaluacion_psicope_porcentaje_psicope': evaluacion_psicope_porcentaje_psicope,
            'evaluacion_tocup_id_eval_tocup': evaluacion_tocup_id_eval_tocup,
            'evaluacion_tocup_gestion': evaluacion_tocup_gestion,
            'evaluacion_tocup_id_estudiante': evaluacion_tocup_id_estudiante,
            'evaluacion_tocup_semestre': evaluacion_tocup_semestre,
            'evaluacion_tocup_rutdv': evaluacion_tocup_rutdv,
            'evaluacion_tocup_rut_evaluador': evaluacion_tocup_rut_evaluador,
            'evaluacion_tocup_fecha_evaluacion': evaluacion_tocup_fecha_evaluacion,
            'evaluacion_tocup_par_reev': evaluacion_tocup_par_reev,
            'evaluacion_tocup_fortalezas': evaluacion_tocup_fortalezas,
            'evaluacion_tocup_debilidades': evaluacion_tocup_debilidades,
            'evaluacion_tocup_par_eva_pai_psicomotor': evaluacion_tocup_par_eva_pai_psicomotor,
            'evaluacion_tocup_puntaje': evaluacion_tocup_puntaje,
            'evaluacion_tocup_Perf_senso_n1': evaluacion_tocup_Perf_senso_n1,
            'evaluacion_tocup_Perf_senso_n2': evaluacion_tocup_Perf_senso_n2,
            'evaluacion_tocup_Perf_senso_n3': evaluacion_tocup_Perf_senso_n3,
            'evaluacion_tocup_Perf_senso_n4': evaluacion_tocup_Perf_senso_n4,
            'evaluacion_tocup_Perf_senso_ja1': evaluacion_tocup_Perf_senso_ja1,
            'evaluacion_tocup_Perf_senso_ja2': evaluacion_tocup_Perf_senso_ja2,
            'evaluacion_tocup_Perf_senso_ja3': evaluacion_tocup_Perf_senso_ja3,
            'evaluacion_tocup_Perf_senso_ja4': evaluacion_tocup_Perf_senso_ja4,
            'evaluacion_tocup_estado': evaluacion_tocup_estado,
            'evaluacion_tocup_estado_eva': evaluacion_tocup_estado_eva,
            'evaluacion_tocup_porcentaje_tocup': evaluacion_tocup_porcentaje_tocup,
            'familia_id_familia': familia_id_familia,
            'familia_id_estudiante': familia_id_estudiante,
            'familia_nomapoderado1': familia_nomapoderado1,
            'familia_nomapoderado2': familia_nomapoderado2,
            'familia_gestion': familia_gestion,
            'familia_participacion': familia_participacion,
            'familia_puntuacion': familia_puntuacion,
            'familia_aspectoimportante': familia_aspectoimportante,
            'familia_aspectopaternal': familia_aspectopaternal,
            'familia_evpaipsico': familia_evpaipsico,
            'familia_puntaje': familia_puntaje,
            'pda_id_pda': pda_id_pda,
            'pda_id_estudiante': pda_id_estudiante,
            'pda_gestion': pda_gestion,
            'pda_semestre': pda_semestre,
            'pda_profesor_jefe': pda_profesor_jefe,
            'pda_profesion1': pda_profesion1,
            'pda_asistente_aula': pda_asistente_aula,
            'pda_profesion2': pda_profesion2,
            'pda_educador_diferencial': pda_educador_diferencial,
            'pda_horario_aula': pda_horario_aula,
            'pda_horario_recursos': pda_horario_recursos,
            'pda_tipo_apoyo': pda_tipo_apoyo,
            'pda_psicologo': pda_psicologo,
            'pda_horariopsi': pda_horariopsi,
            'pda_tipo_apoyo_psi': pda_tipo_apoyo_psi,
            'pda_fonoaudiologo': pda_fonoaudiologo,
            'pda_horariofono': pda_horariofono,
            'pda_tipo_apoyo_fono': pda_tipo_apoyo_fono,
            'pda_tocupacional': pda_tocupacional,
            'pda_horariotocup': pda_horariotocup,
            'pda_tipo_apoyo_tocup': pda_tipo_apoyo_tocup,
            'pda_pre_informacion': pda_pre_informacion,
            'pda_forma_respuesta': pda_forma_respuesta,
            'pda_entorno': pda_entorno,
            'pda_org_th': pda_org_th,
            'pda_grad_niv_comp': pda_grad_niv_comp,
            'pda_prio_obj': pda_prio_obj,
            'pda_temporalizacion': pda_temporalizacion,
            'pda_enriquecimiento': pda_enriquecimiento,
            'pda_eliminacion': pda_eliminacion,
            'pda_puntaje': pda_puntaje,
            'pda_nomenclatura': pda_nomenclatura,
            'pda_estado': pda_estado,
            'registro_id_registro': registro_id_registro,
            'registro_gestion': registro_gestion,
            'registro_id_estudiante': registro_id_estudiante,
            'registro_rut': registro_rut,
            'registro_id_curso': registro_id_curso,
            'registro_fecautorizacion': registro_fecautorizacion,
            'registro_estado': registro_estado,
            'registro_id_establecimiento': registro_id_establecimiento,
            'valoracion_id_valoracion': valoracion_id_valoracion,
            'valoracion_gestion': valoracion_gestion,
            'valoracion_id_estudiante': valoracion_id_estudiante,
            'valoracion_rut': valoracion_rut,
            'valoracion_valorvs': valoracion_valorvs,
            'valoracion_valorvsc': valoracion_valorvsc,
            'valoracion_valorvsd': valoracion_valorvsd,
            'valoracion_fecvaloracion': valoracion_fecvaloracion,
            'valoracion_rut_doctor': valoracion_rut_doctor,
            'valoracion_gestion_reev': valoracion_gestion_reev,
            'valoracion_comorbilidad': valoracion_comorbilidad,
            'valoracion_farmacos': valoracion_farmacos,
            'valoracion_oc': valoracion_oc,
            'valoracion_otras_atenciones': valoracion_otras_atenciones,
            'valoracion_especialidad': valoracion_especialidad,
            'valoracion_quienderiva': valoracion_quienderiva,
            'valoracion_antecedentes_der': valoracion_antecedentes_der,
            'valoracion_estado': valoracion_estado,


        }
    else:
         contexto = {
            'antecedentes_id_antecedentes': antecedentes_id_antecedentes,
            'antecedentes_gestion': antecedentes_gestion,
            'antecedentes_id_estudiante': antecedentes_id_estudiante,
            'antecedentes_rut': antecedentes_rut,
            'antecedentes_cn': antecedentes_cn,
            'antecedentes_fecautorizacion': antecedentes_fecautorizacion,
            'antecedentes_fecanamnesis': antecedentes_fecanamnesis,
            'antecedentes_anamnesis': antecedentes_anamnesis,
            'antecedentes_estado': antecedentes_estado,
            'curso_id_curso': curso_id_curso,
            'curso_sigla': curso_sigla,
            'curso_descripcion': curso_descripcion,
            'curso_id_establecimiento': curso_id_establecimiento,
            'curso_responsable': curso_responsable,
            'curso_fcreacion': curso_fcreacion,
            'curso_finicio': curso_finicio,
            'curso_usuarioregistro': curso_usuarioregistro,
            'establecimiento_id_establecimiento': establecimiento_id_establecimiento,
            'establecimiento_nombre': establecimiento_nombre,
            'establecimiento_direccion': establecimiento_direccion,
            'establecimiento_comuna': establecimiento_comuna,
            'establecimiento_rut': establecimiento_rut,
            'establecimiento_email': establecimiento_email,
            'establecimiento_numcelular': establecimiento_numcelular,
            'establecimiento_representante': establecimiento_representante,
            'establecimiento_feccreacion': establecimiento_feccreacion,
            'establecimiento_rbd': establecimiento_rbd,
            'establecimiento_par_estado': establecimiento_par_estado,
            'estudiante_id_estudiante': estudiante_id_estudiante,
            'estudiante_nombre_completo': estudiante_nombre_completo,
            'estudiante_nombre': estudiante_nombre,
            'estudiante_rut': estudiante_rut,
            'estudiante_rutdv': estudiante_rutdv,
            'estudiante_fecnacimiento': estudiante_fecnacimiento,
            'estudiante_nee': estudiante_nee,
            'estudiante_repitencia': estudiante_repitencia,
            'estudiante_foto': estudiante_foto,
            'estudiante_email': estudiante_email,
            'estudiante_numcelular': estudiante_numcelular,
            'estudiante_feccreacion': estudiante_feccreacion,
            'estudiante_nacionalidad': estudiante_nacionalidad,
            'estudiante_junaeb': estudiante_junaeb,
            'estudiante_estado': estudiante_estado,
            'evaluacion_adir_id_adir': evaluacion_adir_id_adir,
            'evaluacion_adir_id_estudiante': evaluacion_adir_id_estudiante,
            'evaluacion_adir_gestion': evaluacion_adir_gestion,
            'evaluacion_adir_semestre': evaluacion_adir_semestre,
            'evaluacion_adir_rutdv': evaluacion_adir_rutdv,
            'evaluacion_adir_rut_evaluador': evaluacion_adir_rut_evaluador,
            'evaluacion_adir_fecha_evaluacion': evaluacion_adir_fecha_evaluacion,
            'evaluacion_adir_resultado': evaluacion_adir_resultado,
            'evaluacion_adir_observacion': evaluacion_adir_observacion,
            'evaluacion_adir_analisis': evaluacion_adir_analisis,
            'evaluacion_adir_conclusion': evaluacion_adir_conclusion,
            'evaluacion_adir_estado': evaluacion_adir_estado,
            'evaluacion_adir_estado_eva': evaluacion_adir_estado_eva,
            'evaluacion_adir_corte_int': evaluacion_adir_corte_int,
            'evaluacion_adir_algor_int': evaluacion_adir_algor_int,
            'evaluacion_adir_corte_com': evaluacion_adir_corte_com,
            'evaluacion_adir_algor_com': evaluacion_adir_algor_com,
            'evaluacion_adir_corte_con': evaluacion_adir_corte_con,
            'evaluacion_adir_algor_con': evaluacion_adir_algor_con,
            'evaluacion_adir_corte_alt': evaluacion_adir_corte_alt,
            'evaluacion_adir_algor_alt': evaluacion_adir_algor_alt,
            'evaluacion_ados_id_ados': evaluacion_ados_id_ados,
            'evaluacion_ados_gestion': evaluacion_ados_gestion,
            'evaluacion_ados_id_estudiante': evaluacion_ados_id_estudiante,
            'evaluacion_ados_semestre': evaluacion_ados_semestre,
            'evaluacion_ados_rutdv': evaluacion_ados_rutdv,
            'evaluacion_ados_rut_evaluador': evaluacion_ados_rut_evaluador,
            'evaluacion_ados_fecha_evaluacion': evaluacion_ados_fecha_evaluacion,
            'evaluacion_ados_resultado': evaluacion_ados_resultado,
            'evaluacion_ados_observacion': evaluacion_ados_observacion,
            'evaluacion_ados_analisis': evaluacion_ados_analisis,
            'evaluacion_ados_conclusion': evaluacion_ados_conclusion,
            'evaluacion_ados_estado': evaluacion_ados_estado,
            'evaluacion_ados_estado_eva': evaluacion_ados_estado_eva,
            'evaluacion_ados_afesoc_com': evaluacion_ados_afesoc_com,
            'evaluacion_ados_afecsoc_inter': evaluacion_ados_afecsoc_inter,
            'evaluacion_ados_compor_res': evaluacion_ados_compor_res,
            'evaluacion_ados_punt_glob': evaluacion_ados_punt_glob,
            'evaluacion_ados_edad_crono': evaluacion_ados_edad_crono,
            'evaluacion_fonoaudio_id_eval_fonoaudio': evaluacion_fonoaudio_id_eval_fonoaudio,
            'evaluacion_fonoaudio_id_estudiante': evaluacion_fonoaudio_id_estudiante,
            'evaluacion_fonoaudio_rutdv': evaluacion_fonoaudio_rutdv,
            'evaluacion_fonoaudio_rut_evaluador': evaluacion_fonoaudio_rut_evaluador,
            'evaluacion_fonoaudio_gestion': evaluacion_fonoaudio_gestion,
            'evaluacion_fonoaudio_fecha_proceso': evaluacion_fonoaudio_fecha_proceso,
            'evaluacion_fonoaudio_semestre': evaluacion_fonoaudio_semestre,
            'evaluacion_fonoaudio_fecha_diagnostico': evaluacion_fonoaudio_fecha_diagnostico,
            'evaluacion_fonoaudio_tipoevaluacion': evaluacion_fonoaudio_tipoevaluacion,
            'evaluacion_fonoaudio_par_reev': evaluacion_fonoaudio_par_reev,
            'evaluacion_fonoaudio_par_teprosif': evaluacion_fonoaudio_par_teprosif,
            'evaluacion_fonoaudio_par_tecal': evaluacion_fonoaudio_par_tecal,
            'evaluacion_fonoaudio_par_stsgr': evaluacion_fonoaudio_par_stsgr,
            'evaluacion_fonoaudio_par_stsge': evaluacion_fonoaudio_par_stsge,
            'evaluacion_fonoaudio_par_idtel': evaluacion_fonoaudio_par_idtel,
            'evaluacion_fonoaudio_teprosif_infde': evaluacion_fonoaudio_teprosif_infde,
            'evaluacion_fonoaudio_teprosif_infpun': evaluacion_fonoaudio_teprosif_infpun,
            'evaluacion_fonoaudio_teprosif_infren': evaluacion_fonoaudio_teprosif_infren,
            'evaluacion_fonoaudio_tecal_global_infde': evaluacion_fonoaudio_tecal_global_infde,
            'evaluacion_fonoaudio_tecal_global_infpunt': evaluacion_fonoaudio_tecal_global_infpunt,
            'evaluacion_fonoaudio_tecal_global_infren': evaluacion_fonoaudio_tecal_global_infren,
            'evaluacion_fonoaudio_tecal_voc_infde': evaluacion_fonoaudio_tecal_voc_infde,
            'evaluacion_fonoaudio_tecal_voc_infpunt': evaluacion_fonoaudio_tecal_voc_infpunt,
            'evaluacion_fonoaudio_tecal_voc_infren': evaluacion_fonoaudio_tecal_voc_infren,
            'evaluacion_fonoaudio_tecal_morf_infde': evaluacion_fonoaudio_tecal_morf_infde,
            'evaluacion_fonoaudio_tecal_morf_infpunt': evaluacion_fonoaudio_tecal_morf_infpunt,
            'evaluacion_fonoaudio_tecal_morf_infren': evaluacion_fonoaudio_tecal_morf_infren,
            'evaluacion_fonoaudio_tecal_sint_infde': evaluacion_fonoaudio_tecal_sint_infde,
            'evaluacion_fonoaudio_tecal_sint_infpunt': evaluacion_fonoaudio_tecal_sint_infpunt,
            'evaluacion_fonoaudio_tecal_sint_infren': evaluacion_fonoaudio_tecal_sint_infren,
            'evaluacion_fonoaudio_stsgr_infde': evaluacion_fonoaudio_stsgr_infde,
            'evaluacion_fonoaudio_stsgr_infpunt': evaluacion_fonoaudio_stsgr_infpunt,
            'evaluacion_fonoaudio_stsgr_infper': evaluacion_fonoaudio_stsgr_infper,
            'evaluacion_fonoaudio_stsgr_infren': evaluacion_fonoaudio_stsgr_infren,
            'evaluacion_fonoaudio_stsge_infde': evaluacion_fonoaudio_stsge_infde,
            'evaluacion_fonoaudio_stsge_infpunt': evaluacion_fonoaudio_stsge_infpunt,
            'evaluacion_fonoaudio_stsge_infper': evaluacion_fonoaudio_stsge_infper,
            'evaluacion_fonoaudio_stsge_infren': evaluacion_fonoaudio_stsge_infren,
            'evaluacion_fonoaudio_idtel1f_infpunt': evaluacion_fonoaudio_idtel1f_infpunt,
            'evaluacion_fonoaudio_idtel1f_infcor': evaluacion_fonoaudio_idtel1f_infcor,
            'evaluacion_fonoaudio_idtel1m_infpunt': evaluacion_fonoaudio_idtel1m_infpunt,
            'evaluacion_fonoaudio_idtel1m_infcor': evaluacion_fonoaudio_idtel1m_infcor,
            'evaluacion_fonoaudio_idtel1s_infpunt': evaluacion_fonoaudio_idtel1s_infpunt,
            'evaluacion_fonoaudio_idtel1s_infcor': evaluacion_fonoaudio_idtel1s_infcor,
            'evaluacion_fonoaudio_idtel1p_infpunt': evaluacion_fonoaudio_idtel1p_infpunt,
            'evaluacion_fonoaudio_idtel1p_infcor': evaluacion_fonoaudio_idtel1p_infcor,
            'evaluacion_fonoaudio_idtel1t_infpunt': evaluacion_fonoaudio_idtel1t_infpunt,
            'evaluacion_fonoaudio_idtel1t_infcor': evaluacion_fonoaudio_idtel1t_infcor,
            'evaluacion_fonoaudio_idtel1rp_infpunt': evaluacion_fonoaudio_idtel1rp_infpunt,
            'evaluacion_fonoaudio_idtel1rp_infcor': evaluacion_fonoaudio_idtel1rp_infcor,
            'evaluacion_fonoaudio_idtel1sp_infpunt': evaluacion_fonoaudio_idtel1sp_infpunt,
            'evaluacion_fonoaudio_idtel1sp_infcor': evaluacion_fonoaudio_idtel1sp_infcor,
            'evaluacion_fonoaudio_idtel1sa_infpunt': evaluacion_fonoaudio_idtel1sa_infpunt,
            'evaluacion_fonoaudio_idtel1sa_infcor': evaluacion_fonoaudio_idtel1sa_infcor,
            'evaluacion_fonoaudio_idtel1rf_infpunt': evaluacion_fonoaudio_idtel1rf_infpunt,
            'evaluacion_fonoaudio_idtel1rf_infcor': evaluacion_fonoaudio_idtel1rf_infcor,
            'evaluacion_fonoaudio_idtel1rm_infpunt': evaluacion_fonoaudio_idtel1rm_infpunt,
            'evaluacion_fonoaudio_idtel1rm_infcor': evaluacion_fonoaudio_idtel1rm_infcor,
            'evaluacion_fonoaudio_idtel1rc_infpunt': evaluacion_fonoaudio_idtel1rc_infpunt,
            'evaluacion_fonoaudio_idtel1trc_infcor': evaluacion_fonoaudio_idtel1trc_infcor,
            'evaluacion_fonoaudio_idtel1fh_infpunt': evaluacion_fonoaudio_idtel1fh_infpunt,
            'evaluacion_fonoaudio_idtel1fh_infcor': evaluacion_fonoaudio_idtel1fh_infcor,
            'evaluacion_fonoaudio_idtel1tot_infpunt': evaluacion_fonoaudio_idtel1tot_infpunt,
            'evaluacion_fonoaudio_idtel1tot_infcor': evaluacion_fonoaudio_idtel1tot_infcor,
            'evaluacion_fonoaudio_idtel2f_infpunt': evaluacion_fonoaudio_idtel2f_infpunt,
            'evaluacion_fonoaudio_idtel2f_infcor': evaluacion_fonoaudio_idtel2f_infcor,
            'evaluacion_fonoaudio_idtel2m_infpunt': evaluacion_fonoaudio_idtel2m_infpunt,
            'evaluacion_fonoaudio_idtel2m_infcor': evaluacion_fonoaudio_idtel2m_infcor,
            'evaluacion_fonoaudio_idtel2s_infpunt': evaluacion_fonoaudio_idtel2s_infpunt,
            'evaluacion_fonoaudio_idtel2s_infcor': evaluacion_fonoaudio_idtel2s_infcor,
            'evaluacion_fonoaudio_idtel2p_infpunt': evaluacion_fonoaudio_idtel2p_infpunt,
            'evaluacion_fonoaudio_idtel2p_infcor': evaluacion_fonoaudio_idtel2p_infcor,
            'evaluacion_fonoaudio_idtel2t_infpunt': evaluacion_fonoaudio_idtel2t_infpunt,
            'evaluacion_fonoaudio_idtel2t_infcor': evaluacion_fonoaudio_idtel2t_infcor,
            'evaluacion_fonoaudio_idtel2rp_infpunt': evaluacion_fonoaudio_idtel2rp_infpunt,
            'evaluacion_fonoaudio_idtel2rp_infcor': evaluacion_fonoaudio_idtel2rp_infcor,
            'evaluacion_fonoaudio_idtel2sp_infpunt': evaluacion_fonoaudio_idtel2sp_infpunt,
            'evaluacion_fonoaudio_idtel2sp_infcor': evaluacion_fonoaudio_idtel2sp_infcor,
            'evaluacion_fonoaudio_idtel2sa_infpunt': evaluacion_fonoaudio_idtel2sa_infpunt,
            'evaluacion_fonoaudio_idtel2sa_infcor': evaluacion_fonoaudio_idtel2sa_infcor,
            'evaluacion_fonoaudio_idtel2rf_infpunt': evaluacion_fonoaudio_idtel2rf_infpunt,
            'evaluacion_fonoaudio_idtel2rf_infcor': evaluacion_fonoaudio_idtel2rf_infcor,
            'evaluacion_fonoaudio_idtel2rm_infpunt': evaluacion_fonoaudio_idtel2rm_infpunt,
            'evaluacion_fonoaudio_idtel2rm_infcor': evaluacion_fonoaudio_idtel2rm_infcor,
            'evaluacion_fonoaudio_idtel2rc_infpunt': evaluacion_fonoaudio_idtel2rc_infpunt,
            'evaluacion_fonoaudio_idtel2trc_infcor': evaluacion_fonoaudio_idtel2trc_infcor,
            'evaluacion_fonoaudio_idtel2fh_infpunt': evaluacion_fonoaudio_idtel2fh_infpunt,
            'evaluacion_fonoaudio_idtel2fh_infcor': evaluacion_fonoaudio_idtel2fh_infcor,
            'evaluacion_fonoaudio_idtel2tot_infpunt': evaluacion_fonoaudio_idtel2tot_infpunt,
            'evaluacion_fonoaudio_idtel2tot_infcor': evaluacion_fonoaudio_idtel2tot_infcor,
            'evaluacion_fonoaudio_pefes1ec_infpunt': evaluacion_fonoaudio_pefes1ec_infpunt,
            'evaluacion_fonoaudio_pefes1ec_infcor': evaluacion_fonoaudio_pefes1ec_infcor,
            'evaluacion_fonoaudio_pefes1rtu_infpunt': evaluacion_fonoaudio_pefes1rtu_infpunt,
            'evaluacion_fonoaudio_pefes1rtu_infcor': evaluacion_fonoaudio_pefes1rtu_infcor,
            'evaluacion_fonoaudio_pefes1d_infpunt': evaluacion_fonoaudio_pefes1d_infpunt,
            'evaluacion_fonoaudio_pefes1d_infcor': evaluacion_fonoaudio_pefes1d_infcor,
            'evaluacion_fonoaudio_pefes1sv_infpunt': evaluacion_fonoaudio_pefes1sv_infpunt,
            'evaluacion_fonoaudio_pefes1sv_infcor': evaluacion_fonoaudio_pefes1sv_infcor,
            'evaluacion_fonoaudio_pefes1aa_infpunt': evaluacion_fonoaudio_pefes1aa_infpunt,
            'evaluacion_fonoaudio_pefes1aa_infcor': evaluacion_fonoaudio_pefes1aa_infcor,
            'evaluacion_fonoaudio_pefes1sa_infpunt': evaluacion_fonoaudio_pefes1sa_infpunt,
            'evaluacion_fonoaudio_pefes1sa_infcor': evaluacion_fonoaudio_pefes1sa_infcor,
            'evaluacion_fonoaudio_pefes1clf_infpunt': evaluacion_fonoaudio_pefes1clf_infpunt,
            'evaluacion_fonoaudio_pefes1clf_infcor': evaluacion_fonoaudio_pefes1clf_infcor,
            'evaluacion_fonoaudio_pefes1tota_infpunt': evaluacion_fonoaudio_pefes1tota_infpunt,
            'evaluacion_fonoaudio_pefes1tota_infcor': evaluacion_fonoaudio_pefes1tota_infcor,
            'evaluacion_fonoaudio_pefem1co_infpunt': evaluacion_fonoaudio_pefem1co_infpunt,
            'evaluacion_fonoaudio_pefem1co_infcor': evaluacion_fonoaudio_pefem1co_infcor,
            'evaluacion_fonoaudio_pefem1com_infpunt': evaluacion_fonoaudio_pefem1com_infpunt,
            'evaluacion_fonoaudio_pefem1com_infcor': evaluacion_fonoaudio_pefem1com_infcor,
            'evaluacion_fonoaudio_pefem1n_infpunt': evaluacion_fonoaudio_pefem1n_infpunt,
            'evaluacion_fonoaudio_pefem1n_infcor': evaluacion_fonoaudio_pefem1n_infcor,
            'evaluacion_fonoaudio_pefem1desc_infpunt': evaluacion_fonoaudio_pefem1desc_infpunt,
            'evaluacion_fonoaudio_pefem1desc_infcor': evaluacion_fonoaudio_pefem1desc_infcor,
            'evaluacion_fonoaudio_pefem1arg_infpunt': evaluacion_fonoaudio_pefem1arg_infpunt,
            'evaluacion_fonoaudio_pefem1arg_infcor': evaluacion_fonoaudio_pefem1arg_infcor,
            'evaluacion_fonoaudio_pefem1totb_infpunt': evaluacion_fonoaudio_pefem1totb_infpunt,
            'evaluacion_fonoaudio_pefem1totb_infcor': evaluacion_fonoaudio_pefem1totb_infcor,
            'evaluacion_fonoaudio_pefe1totab_infpunt': evaluacion_fonoaudio_pefe1totab_infpunt,
            'evaluacion_fonoaudio_pefe1totab_infcor': evaluacion_fonoaudio_pefe1totab_infcor,
            'evaluacion_fonoaudio_pefe1ren_infpunt': evaluacion_fonoaudio_pefe1ren_infpunt,
            'evaluacion_fonoaudio_pefes2mv_infpunt': evaluacion_fonoaudio_pefes2mv_infpunt,
            'evaluacion_fonoaudio_pefes2mv_infcor': evaluacion_fonoaudio_pefes2mv_infcor,
            'evaluacion_fonoaudio_pefes2sa_infpunt': evaluacion_fonoaudio_pefes2sa_infpunt,
            'evaluacion_fonoaudio_pefes2sa_infcor': evaluacion_fonoaudio_pefes2sa_infcor,
            'evaluacion_fonoaudio_pefes2ec_infpunt': evaluacion_fonoaudio_pefes2ec_infpunt,
            'evaluacion_fonoaudio_pefes2ec_infcor': evaluacion_fonoaudio_pefes2ec_infcor,
            'evaluacion_fonoaudio_pefes2lf_infpunt': evaluacion_fonoaudio_pefes2lf_infpunt,
            'evaluacion_fonoaudio_pefes2lf_infcor': evaluacion_fonoaudio_pefes2lf_infcor,
            'evaluacion_fonoaudio_pefes2tota_infpunt': evaluacion_fonoaudio_pefes2tota_infpunt,
            'evaluacion_fonoaudio_pefes2tota_infcor': evaluacion_fonoaudio_pefes2tota_infcor,
            'evaluacion_fonoaudio_pefem2co_infpunt': evaluacion_fonoaudio_pefem2co_infpunt,
            'evaluacion_fonoaudio_pefem2co_infcor': evaluacion_fonoaudio_pefem2co_infcor,
            'evaluacion_fonoaudio_pefem2ucs_infpunt': evaluacion_fonoaudio_pefem2ucs_infpunt,
            'evaluacion_fonoaudio_pefem2ucs_infcor': evaluacion_fonoaudio_pefem2ucs_infcor,
            'evaluacion_fonoaudio_pefem2md_infpunt': evaluacion_fonoaudio_pefem2md_infpunt,
            'evaluacion_fonoaudio_pefem2md_infcor': evaluacion_fonoaudio_pefem2md_infcor,
            'evaluacion_fonoaudio_pefem2com_infpunt': evaluacion_fonoaudio_pefem2com_infpunt,
            'evaluacion_fonoaudio_pefem2com_infcor': evaluacion_fonoaudio_pefem2com_infcor,
            'evaluacion_fonoaudio_pefem2totb_infpunt': evaluacion_fonoaudio_pefem2totb_infpunt,
            'evaluacion_fonoaudio_pefem2totb_infcor': evaluacion_fonoaudio_pefem2totb_infcor,
            'evaluacion_fonoaudio_pefep2sit_infpunt': evaluacion_fonoaudio_pefep2sit_infpunt,
            'evaluacion_fonoaudio_pefep2sit_infcor': evaluacion_fonoaudio_pefep2sit_infcor,
            'evaluacion_fonoaudio_pefep2totc_infpunt': evaluacion_fonoaudio_pefep2totc_infpunt,
            'evaluacion_fonoaudio_pefep2totc_infcor': evaluacion_fonoaudio_pefep2totc_infcor,
            'evaluacion_fonoaudio_pefe2totabc_infpunt': evaluacion_fonoaudio_pefe2totabc_infpunt,
            'evaluacion_fonoaudio_pefe2totabc_infcor': evaluacion_fonoaudio_pefe2totabc_infcor,
            'evaluacion_fonoaudio_pefe2ren_infpunt': evaluacion_fonoaudio_pefe2ren_infpunt,
            'evaluacion_fonoaudio_predis_infpunt': evaluacion_fonoaudio_predis_infpunt,
            'evaluacion_fonoaudio_predis_infcor': evaluacion_fonoaudio_predis_infcor,
            'evaluacion_fonoaudio_predicl1_infpunt': evaluacion_fonoaudio_predicl1_infpunt,
            'evaluacion_fonoaudio_predicl1_infcor': evaluacion_fonoaudio_predicl1_infcor,
            'evaluacion_fonoaudio_predia_infpunt': evaluacion_fonoaudio_predia_infpunt,
            'evaluacion_fonoaudio_predia_infcor': evaluacion_fonoaudio_predia_infcor,
            'evaluacion_fonoaudio_predicl2_infpunt': evaluacion_fonoaudio_predicl2_infpunt,
            'evaluacion_fonoaudio_predicl2_infcor': evaluacion_fonoaudio_predicl2_infcor,
            'evaluacion_fonoaudio_prediinf_infpunt': evaluacion_fonoaudio_prediinf_infpunt,
            'evaluacion_fonoaudio_prediinf_infcor': evaluacion_fonoaudio_prediinf_infcor,
            'evaluacion_fonoaudio_preditota_infpunt': evaluacion_fonoaudio_preditota_infpunt,
            'evaluacion_fonoaudio_preditota_infcor': evaluacion_fonoaudio_preditota_infcor,
            'evaluacion_fonoaudio_prediptot_infpunt': evaluacion_fonoaudio_prediptot_infpunt,
            'evaluacion_fonoaudio_prediptot_infcor': evaluacion_fonoaudio_prediptot_infcor,
            'evaluacion_fonoaudio_predide_infpunt': evaluacion_fonoaudio_predide_infpunt,
            'evaluacion_fonoaudio_predide_infcor': evaluacion_fonoaudio_predide_infcor,
            'evaluacion_fonoaudio_predin_infpunt': evaluacion_fonoaudio_predin_infpunt,
            'evaluacion_fonoaudio_predin_infcor': evaluacion_fonoaudio_predin_infcor,
            'evaluacion_fonoaudio_preditotf_infpunt': evaluacion_fonoaudio_preditotf_infpunt,
            'evaluacion_fonoaudio_preditotf_infcor': evaluacion_fonoaudio_preditotf_infcor,
            'evaluacion_fonoaudio_predisitotc_infpunt': evaluacion_fonoaudio_predisitotc_infpunt,
            'evaluacion_fonoaudio_predisitotc_infcor': evaluacion_fonoaudio_predisitotc_infcor,
            'evaluacion_fonoaudio_predifpp': evaluacion_fonoaudio_predifpp,
            'evaluacion_fonoaudio_predife': evaluacion_fonoaudio_predife,
            'evaluacion_fonoaudio_predifom': evaluacion_fonoaudio_predifom,
            'evaluacion_fonoaudio_predifpm': evaluacion_fonoaudio_predifpm,
            'evaluacion_fonoaudio_predifm': evaluacion_fonoaudio_predifm,
            'evaluacion_fonoaudio_predifapp': evaluacion_fonoaudio_predifapp,
            'evaluacion_fonoaudio_predifcs': evaluacion_fonoaudio_predifcs,
            'evaluacion_fonoaudio_predinprep': evaluacion_fonoaudio_predinprep,
            'evaluacion_fonoaudio_predinnacc': evaluacion_fonoaudio_predinnacc,
            'evaluacion_fonoaudio_predinnobs': evaluacion_fonoaudio_predinnobs,
            'evaluacion_fonoaudio_predinres': evaluacion_fonoaudio_predinres,
            'evaluacion_fonoaudio_predinepc': evaluacion_fonoaudio_predinepc,
            'evaluacion_fonoaudio_predinfin': evaluacion_fonoaudio_predinfin,
            'evaluacion_fonoaudio_predincoms': evaluacion_fonoaudio_predincoms,
            'evaluacion_fonoaudio_predicte': evaluacion_fonoaudio_predicte,
            'evaluacion_fonoaudio_predicre': evaluacion_fonoaudio_predicre,
            'evaluacion_fonoaudio_predicrc': evaluacion_fonoaudio_predicrc,
            'evaluacion_fonoaudio_predictm': evaluacion_fonoaudio_predictm,
            'evaluacion_fonoaudio_predictd': evaluacion_fonoaudio_predictd,
            'evaluacion_fonoaudio_predictem': evaluacion_fonoaudio_predictem,
            'evaluacion_fonoaudio_predicrelt': evaluacion_fonoaudio_predicrelt,
            'evaluacion_fonoaudio_predicrelc': evaluacion_fonoaudio_predicrelc,
            'evaluacion_fonoaudio_predictipm': evaluacion_fonoaudio_predictipm,
            'evaluacion_fonoaudio_predicntotn': evaluacion_fonoaudio_predicntotn,
            'evaluacion_fonoaudio_habla': evaluacion_fonoaudio_habla,
            'evaluacion_fonoaudio_nivel_fonetico': evaluacion_fonoaudio_nivel_fonetico,
            'evaluacion_fonoaudio_nivel_semantico': evaluacion_fonoaudio_nivel_semantico,
            'evaluacion_fonoaudio_nivel_morfosin': evaluacion_fonoaudio_nivel_morfosin,
            'evaluacion_fonoaudio_nivel_pragmatico': evaluacion_fonoaudio_nivel_pragmatico,
            'evaluacion_fonoaudio_sugerencias': evaluacion_fonoaudio_sugerencias,
            'evaluacion_fonoaudio_fortalezas': evaluacion_fonoaudio_fortalezas,
            'evaluacion_fonoaudio_debilidades': evaluacion_fonoaudio_debilidades,
            'evaluacion_fonoaudio_par_eva_pai_comunicacional': evaluacion_fonoaudio_par_eva_pai_comunicacional,
            'evaluacion_fonoaudio_puntaje': evaluacion_fonoaudio_puntaje,
            'evaluacion_fonoaudio_estado': evaluacion_fonoaudio_estado,
            'evaluacion_fonoaudio_estado_eva': evaluacion_fonoaudio_estado_eva,
            'evaluacion_fonoaudio_stsge_de': evaluacion_fonoaudio_stsge_de,
            'evaluacion_fonoaudio_stsge_punt': evaluacion_fonoaudio_stsge_punt,
            'evaluacion_fonoaudio_stsge_per': evaluacion_fonoaudio_stsge_per,
            'evaluacion_fonoaudio_stsge_ren': evaluacion_fonoaudio_stsge_ren,
            'evaluacion_fonoaudio_idtel2p_invsil': evaluacion_fonoaudio_idtel2p_invsil,
            'evaluacion_fonoaudio_idtel2c_invsil': evaluacion_fonoaudio_idtel2c_invsil,
            'evaluacion_fonoaudio_idtel2p_unfon': evaluacion_fonoaudio_idtel2p_unfon,
            'evaluacion_fonoaudio_idtel2c_unfon': evaluacion_fonoaudio_idtel2c_unfon,
            'evaluacion_fonoaudio_intel2p_relat': evaluacion_fonoaudio_intel2p_relat,
            'evaluacion_fonoaudio_intel2c_relat': evaluacion_fonoaudio_intel2c_relat,
            'evaluacion_fonoaudio_intel2p_formcon': evaluacion_fonoaudio_intel2p_formcon,
            'evaluacion_fonoaudio_intel2c_formcon': evaluacion_fonoaudio_intel2c_formcon,
            'evaluacion_fonoaudio_intel2c_recon': evaluacion_fonoaudio_intel2c_recon,
            'evaluacion_fonoaudio_intel2p_resin': evaluacion_fonoaudio_intel2p_resin,
            'evaluacion_fonoaudio_pefe1sp_evcat': evaluacion_fonoaudio_pefe1sp_evcat,
            'evaluacion_fonoaudio_pefe1sc_evcat': evaluacion_fonoaudio_pefe1sc_evcat,
            'evaluacion_fonoaudio_pefe1sp_def': evaluacion_fonoaudio_pefe1sp_def,
            'evaluacion_fonoaudio_pefe1sc_def': evaluacion_fonoaudio_pefe1sc_def,
            'evaluacion_fonoaudio_pefe1sp_aud': evaluacion_fonoaudio_pefe1sp_aud,
            'evaluacion_fonoaudio_pefe1sc_aud': evaluacion_fonoaudio_pefe1sc_aud,
            'evaluacion_fonoaudio_pefe1sp_cont': evaluacion_fonoaudio_pefe1sp_cont,
            'evaluacion_fonoaudio_pefe1sc_cont': evaluacion_fonoaudio_pefe1sc_cont,
            'evaluacion_fonoaudio_pefe1sp_tota': evaluacion_fonoaudio_pefe1sp_tota,
            'evaluacion_fonoaudio_pefe1sc_tota': evaluacion_fonoaudio_pefe1sc_tota,
            'evaluacion_fonoaudio_pefe1mp_orext': evaluacion_fonoaudio_pefe1mp_orext,
            'evaluacion_fonoaudio_pefe1mc_orext': evaluacion_fonoaudio_pefe1mc_orext,
            'evaluacion_fonoaudio_pefe1mp_compor': evaluacion_fonoaudio_pefe1mp_compor,
            'evaluacion_fonoaudio_pefe1mc_compor': evaluacion_fonoaudio_pefe1mc_compor,
            'evaluacion_fonoaudio_pefe1mp_narr': evaluacion_fonoaudio_pefe1mp_narr,
            'evaluacion_fonoaudio_pefe1mc_narr': evaluacion_fonoaudio_pefe1mc_narr,
            'evaluacion_fonoaudio_pefe1mp_desc': evaluacion_fonoaudio_pefe1mp_desc,
            'evaluacion_fonoaudio_pefe1mc_desc': evaluacion_fonoaudio_pefe1mc_desc,
            'evaluacion_fonoaudio_pefe1mp_lenges': evaluacion_fonoaudio_pefe1mp_lenges,
            'evaluacion_fonoaudio_pefe1mc_lenges': evaluacion_fonoaudio_pefe1mc_lenges,
            'evaluacion_fonoaudio_pefe1mp_totb': evaluacion_fonoaudio_pefe1mp_totb,
            'evaluacion_fonoaudio_pefe1mc_totb': evaluacion_fonoaudio_pefe1mc_totb,
            'evaluacion_fonoaudio_pefe1cp_corel': evaluacion_fonoaudio_pefe1cp_corel,
            'evaluacion_fonoaudio_pefe1cc_corel': evaluacion_fonoaudio_pefe1cc_corel,
            'evaluacion_fonoaudio_pefe1cp_resit': evaluacion_fonoaudio_pefe1cp_resit,
            'evaluacion_fonoaudio_pefe1cc_resit': evaluacion_fonoaudio_pefe1cc_resit,
            'evaluacion_fonoaudio_pefe1cp_recab': evaluacion_fonoaudio_pefe1cp_recab,
            'evaluacion_fonoaudio_pefe1cc_recab': evaluacion_fonoaudio_pefe1cc_recab,
            'evaluacion_fonoaudio_pefe1cp_ejor': evaluacion_fonoaudio_pefe1cp_ejor,
            'evaluacion_fonoaudio_pefe1cc_ejor': evaluacion_fonoaudio_pefe1cc_ejor,
            'evaluacion_fonoaudio_pefe1cp_totc': evaluacion_fonoaudio_pefe1cp_totc,
            'evaluacion_fonoaudio_pefe1cc_totc': evaluacion_fonoaudio_pefe1cc_totc,
            'evaluacion_fonoaudio_pefe1cp_totabc': evaluacion_fonoaudio_pefe1cp_totabc,
            'evaluacion_fonoaudio_pefe1c_totcort': evaluacion_fonoaudio_pefe1c_totcort,
            'evaluacion_fonoaudio_pefe1_rend': evaluacion_fonoaudio_pefe1_rend,
            'evaluacion_fonoaudio_kelee1_conim': evaluacion_fonoaudio_kelee1_conim,
            'evaluacion_fonoaudio_kelee1_discau': evaluacion_fonoaudio_kelee1_discau,
            'evaluacion_fonoaudio_kelee1_idfon': evaluacion_fonoaudio_kelee1_idfon,
            'evaluacion_fonoaudio_kelee1_velden': evaluacion_fonoaudio_kelee1_velden,
            'evaluacion_fonoaudio_kelee1_consil': evaluacion_fonoaudio_kelee1_consil,
            'evaluacion_fonoaudio_kelee1_confon': evaluacion_fonoaudio_kelee1_confon,
            'evaluacion_fonoaudio_kelee1_voc': evaluacion_fonoaudio_kelee1_voc,
            'evaluacion_fonoaudio_kelee1_disc': evaluacion_fonoaudio_kelee1_disc,
            'evaluacion_fonoaudio_kelee1_leclog': evaluacion_fonoaudio_kelee1_leclog,
            'evaluacion_fonoaudio_kelee1_inf': evaluacion_fonoaudio_kelee1_inf,
            'evaluacion_fonoaudio_kelee1_prialf': evaluacion_fonoaudio_kelee1_prialf,
            'evaluacion_fonoaudio_kelee2_conlex': evaluacion_fonoaudio_kelee2_conlex,
            'evaluacion_fonoaudio_kelee2_confono': evaluacion_fonoaudio_kelee2_confono,
            'evaluacion_fonoaudio_kelee2_prialf': evaluacion_fonoaudio_kelee2_prialf,
            'evaluacion_fonoaudio_kelee2_deco': evaluacion_fonoaudio_kelee2_deco,
            'evaluacion_fonoaudio_kelee2_recvi': evaluacion_fonoaudio_kelee2_recvi,
            'evaluacion_fonoaudio_kelee2_conim': evaluacion_fonoaudio_kelee2_conim,
            'evaluacion_fonoaudio_kelee2_flulec': evaluacion_fonoaudio_kelee2_flulec,
            'evaluacion_fonoaudio_kelee2_vocab': evaluacion_fonoaudio_kelee2_vocab,
            'evaluacion_fonoaudio_kelee2_conmor': evaluacion_fonoaudio_kelee2_conmor,
            'evaluacion_fonoaudio_kelee2_contex': evaluacion_fonoaudio_kelee2_contex,
            'evaluacion_fonoaudio_kelee2_razver': evaluacion_fonoaudio_kelee2_razver,
            'evaluacion_fonoaudio_kelee2_sint': evaluacion_fonoaudio_kelee2_sint,
            'evaluacion_fonoaudio_kelee2_teomen': evaluacion_fonoaudio_kelee2_teomen,
            'evaluacion_fonoaudio_kelee2_motim': evaluacion_fonoaudio_kelee2_motim,
            'evaluacion_fonoaudio_kelee2_funej': evaluacion_fonoaudio_kelee2_funej,
            'evaluacion_fonoaudio_kelee2_habtra': evaluacion_fonoaudio_kelee2_habtra,
            'evaluacion_fonoaudio_kelee2_gentex': evaluacion_fonoaudio_kelee2_gentex,
            'evaluacion_fonoaudio_kelee2_etlec': evaluacion_fonoaudio_kelee2_etlec,
            'evaluacion_fonoaudio_kelee2_calec': evaluacion_fonoaudio_kelee2_calec,
            'evaluacion_fonoaudio_dsmiv_dsmv': evaluacion_fonoaudio_dsmiv_dsmv,
            'evaluacion_fonoaudio_fono_aula': evaluacion_fonoaudio_fono_aula,
            'evaluacion_fonoaudio_apoyo_comunicaional': evaluacion_fonoaudio_apoyo_comunicaional,
            'evaluacion_fonoaudio_avances_fonetico_fonologico': evaluacion_fonoaudio_avances_fonetico_fonologico,
            'evaluacion_fonoaudio_avances_semantico': evaluacion_fonoaudio_avances_semantico,
            'evaluacion_fonoaudio_avances_morfosintaxis': evaluacion_fonoaudio_avances_morfosintaxis,
            'evaluacion_fonoaudio_avances_pragmatica': evaluacion_fonoaudio_avances_pragmatica,
            'evaluacion_fonoaudio_equipo_transdisciplinario': evaluacion_fonoaudio_equipo_transdisciplinario,
            'evaluacion_fonoaudio_porcentaje_fono': evaluacion_fonoaudio_porcentaje_fono,
            'evaluacion_psico_id_eval_psico': evaluacion_psico_id_eval_psico,
            'evaluacion_psico_rutdv': evaluacion_psico_rutdv,
            'evaluacion_psico_gestion': evaluacion_psico_gestion,
            'evaluacion_psico_id_estudiante': evaluacion_psico_id_estudiante,
            'evaluacion_psico_semestre': evaluacion_psico_semestre,
            'evaluacion_psico_rut_evaluador': evaluacion_psico_rut_evaluador,
            'evaluacion_psico_fecha_evaluacion': evaluacion_psico_fecha_evaluacion,
            'evaluacion_psico_rut_proceso': evaluacion_psico_rut_proceso,
            'evaluacion_psico_fecha_proceso': evaluacion_psico_fecha_proceso,
            'evaluacion_psico_edad_social': evaluacion_psico_edad_social,
            'evaluacion_psico_edad_cronol': evaluacion_psico_edad_cronol,
            'evaluacion_psico_reev_w': evaluacion_psico_reev_w,
            'evaluacion_psico_psd_a': evaluacion_psico_psd_a,
            'evaluacion_psico_psd_b': evaluacion_psico_psd_b,
            'evaluacion_psico_pscca_a': evaluacion_psico_pscca_a,
            'evaluacion_psico_pscca_b': evaluacion_psico_pscca_b,
            'evaluacion_psico_psctda_a': evaluacion_psico_psctda_a,
            'evaluacion_psico_psctda_b': evaluacion_psico_psctda_b,
            'evaluacion_psico_pscoc_a': evaluacion_psico_pscoc_a,
            'evaluacion_psico_pscoc_b': evaluacion_psico_pscoc_b,
            'evaluacion_psico_cit_punt': evaluacion_psico_cit_punt,
            'evaluacion_psico_cit_per': evaluacion_psico_cit_per,
            'evaluacion_psico_cit_desc': evaluacion_psico_cit_desc,
            'evaluacion_psico_cit_diag': evaluacion_psico_cit_diag,
            'evaluacion_psico_cv_punt': evaluacion_psico_cv_punt,
            'evaluacion_psico_cv_per': evaluacion_psico_cv_per,
            'evaluacion_psico_cv_desc': evaluacion_psico_cv_desc,
            'evaluacion_psico_cv_diag': evaluacion_psico_cv_diag,
            'evaluacion_psico_ve_punt': evaluacion_psico_ve_punt,
            'evaluacion_psico_ve_per': evaluacion_psico_ve_per,
            'evaluacion_psico_ve_desc': evaluacion_psico_ve_desc,
            'evaluacion_psico_ve_diag': evaluacion_psico_ve_diag,
            'evaluacion_psico_rf_punt': evaluacion_psico_rf_punt,
            'evaluacion_psico_rf_per': evaluacion_psico_rf_per,
            'evaluacion_psico_rf_desc': evaluacion_psico_rf_desc,
            'evaluacion_psico_rf_diag': evaluacion_psico_rf_diag,
            'evaluacion_psico_mt_punt': evaluacion_psico_mt_punt,
            'evaluacion_psico_mt_per': evaluacion_psico_mt_per,
            'evaluacion_psico_mt_desc': evaluacion_psico_mt_desc,
            'evaluacion_psico_mt_diag': evaluacion_psico_mt_diag,
            'evaluacion_psico_vp_punt': evaluacion_psico_vp_punt,
            'evaluacion_psico_vp_per': evaluacion_psico_vp_per,
            'evaluacion_psico_vp_desc': evaluacion_psico_vp_desc,
            'evaluacion_psico_vp_diag': evaluacion_psico_vp_diag,
            'evaluacion_psico_ca_punt': evaluacion_psico_ca_punt,
            'evaluacion_psico_ca_per': evaluacion_psico_ca_per,
            'evaluacion_psico_ca_desc': evaluacion_psico_ca_desc,
            'evaluacion_psico_ca_diag': evaluacion_psico_ca_diag,
            'evaluacion_psico_cat': evaluacion_psico_cat,
            'evaluacion_psico_rp_punt': evaluacion_psico_rp_punt,
            'evaluacion_psico_rp_per': evaluacion_psico_rp_per,
            'evaluacion_psico_rp_desc': evaluacion_psico_rp_desc,
            'evaluacion_psico_rp_diag': evaluacion_psico_rp_diag,
            'evaluacion_psico_cc_punt': evaluacion_psico_cc_punt,
            'evaluacion_psico_cc_per': evaluacion_psico_cc_per,
            'evaluacion_psico_cc_desc': evaluacion_psico_cc_desc,
            'evaluacion_psico_cc_diag': evaluacion_psico_cc_diag,
            'evaluacion_psico_an_punt': evaluacion_psico_an_punt,
            'evaluacion_psico_an_per': evaluacion_psico_an_per,
            'evaluacion_psico_an_desc': evaluacion_psico_an_desc,
            'evaluacion_psico_an_diag': evaluacion_psico_an_diag,
            'evaluacion_psico_mr_punt': evaluacion_psico_mr_punt,
            'evaluacion_psico_mr_per': evaluacion_psico_mr_per,
            'evaluacion_psico_mr_desc': evaluacion_psico_mr_desc,
            'evaluacion_psico_mr_diag': evaluacion_psico_mr_diag,
            'evaluacion_psico_rd_punt': evaluacion_psico_rd_punt,
            'evaluacion_psico_rd_per': evaluacion_psico_rd_per,
            'evaluacion_psico_rd_desc': evaluacion_psico_rd_desc,
            'evaluacion_psico_rd_diag': evaluacion_psico_rd_diag,
            'evaluacion_psico_cl_punt': evaluacion_psico_cl_punt,
            'evaluacion_psico_cl_per': evaluacion_psico_cl_per,
            'evaluacion_psico_cl_desc': evaluacion_psico_cl_desc,
            'evaluacion_psico_cl_diag': evaluacion_psico_cl_diag,
            'evaluacion_psico_voc_punt': evaluacion_psico_voc_punt,
            'evaluacion_psico_voc_per': evaluacion_psico_voc_per,
            'evaluacion_psico_voc_desc': evaluacion_psico_voc_desc,
            'evaluacion_psico_voc_diag': evaluacion_psico_voc_diag,
            'evaluacion_psico_bal_punt': evaluacion_psico_bal_punt,
            'evaluacion_psico_bal_per': evaluacion_psico_bal_per,
            'evaluacion_psico_bal_desc': evaluacion_psico_bal_desc,
            'evaluacion_psico_bal_diag': evaluacion_psico_bal_diag,
            'evaluacion_psico_rv_punt': evaluacion_psico_rv_punt,
            'evaluacion_psico_rv_per': evaluacion_psico_rv_per,
            'evaluacion_psico_rv_desc': evaluacion_psico_rv_desc,
            'evaluacion_psico_rv_diag': evaluacion_psico_rv_diag,
            'evaluacion_psico_ri_punt': evaluacion_psico_ri_punt,
            'evaluacion_psico_ri_per': evaluacion_psico_ri_per,
            'evaluacion_psico_ri_desc': evaluacion_psico_ri_desc,
            'evaluacion_psico_ri_diag': evaluacion_psico_ri_diag,
            'evaluacion_psico_bs_punt': evaluacion_psico_bs_punt,
            'evaluacion_psico_bs_per': evaluacion_psico_bs_per,
            'evaluacion_psico_bs_desc': evaluacion_psico_bs_desc,
            'evaluacion_psico_bs_diag': evaluacion_psico_bs_diag,
            'evaluacion_psico_ari_punt': evaluacion_psico_ari_punt,
            'evaluacion_psico_ari_per': evaluacion_psico_ari_per,
            'evaluacion_psico_ari_desc': evaluacion_psico_ari_desc,
            'evaluacion_psico_ari_diag': evaluacion_psico_ari_diag,
            'evaluacion_psico_inf_punt': evaluacion_psico_inf_punt,
            'evaluacion_psico_inf_per': evaluacion_psico_inf_per,
            'evaluacion_psico_inf_desc': evaluacion_psico_inf_desc,
            'evaluacion_psico_inf_diag': evaluacion_psico_inf_diag,
            'evaluacion_psico_hab_con': evaluacion_psico_hab_con,
            'evaluacion_psico_hab_soc': evaluacion_psico_hab_soc,
            'evaluacion_psico_hab_pra': evaluacion_psico_hab_pra,
            'evaluacion_psico_icapmot_punt': evaluacion_psico_icapmot_punt,
            'evaluacion_psico_icapmot_desc': evaluacion_psico_icapmot_desc,
            'evaluacion_psico_icapsoc_punt': evaluacion_psico_icapsoc_punt,
            'evaluacion_psico_icapsoc_desc': evaluacion_psico_icapsoc_desc,
            'evaluacion_psico_icapper_punt': evaluacion_psico_icapper_punt,
            'evaluacion_psico_icapper_desc': evaluacion_psico_icapper_desc,
            'evaluacion_psico_icapdia_punt': evaluacion_psico_icapdia_punt,
            'evaluacion_psico_icapdia_desc': evaluacion_psico_icapdia_desc,
            'evaluacion_psico_psicotda': evaluacion_psico_psicotda,
            'evaluacion_psico_evtda': evaluacion_psico_evtda,
            'evaluacion_psico_tr_punt': evaluacion_psico_tr_punt,
            'evaluacion_psico_tr_comp': evaluacion_psico_tr_comp,
            'evaluacion_psico_ta_punt': evaluacion_psico_ta_punt,
            'evaluacion_psico_ta_comp': evaluacion_psico_ta_comp,
            'evaluacion_psico_o_punt': evaluacion_psico_o_punt,
            'evaluacion_psico_o_desc': evaluacion_psico_o_desc,
            'evaluacion_psico_o_comp': evaluacion_psico_o_comp,
            'evaluacion_psico_c_desc': evaluacion_psico_c_desc,
            'evaluacion_psico_c_punt': evaluacion_psico_c_punt,
            'evaluacion_psico_c_comp': evaluacion_psico_c_comp,
            'evaluacion_psico_tot_punt': evaluacion_psico_tot_punt,
            'evaluacion_psico_tot_desc': evaluacion_psico_tot_desc,
            'evaluacion_psico_tot_comp': evaluacion_psico_tot_comp,
            'evaluacion_psico_con_desc': evaluacion_psico_con_desc,
            'evaluacion_psico_con_punt': evaluacion_psico_con_punt,
            'evaluacion_psico_con_comp': evaluacion_psico_con_comp,
            'evaluacion_psico_var_comp': evaluacion_psico_var_comp,
            'evaluacion_psico_var_desc': evaluacion_psico_var_desc,
            'evaluacion_psico_var_punt': evaluacion_psico_var_punt,
            'evaluacion_psico_tmta_desc': evaluacion_psico_tmta_desc,
            'evaluacion_psico_tmta_time': evaluacion_psico_tmta_time,
            'evaluacion_psico_tmtb_desc': evaluacion_psico_tmtb_desc,
            'evaluacion_psico_tmtb_time': evaluacion_psico_tmtb_time,
            'evaluacion_psico_obser_psi': evaluacion_psico_obser_psi,
            'evaluacion_psico_tda': evaluacion_psico_tda,
            'evaluacion_psico_tipologia': evaluacion_psico_tipologia,
            'evaluacion_psico_fortalezas': evaluacion_psico_fortalezas,
            'evaluacion_psico_debilidades': evaluacion_psico_debilidades,
            'evaluacion_psico_fun_pie': evaluacion_psico_fun_pie,
            'evaluacion_psico_sugerencia': evaluacion_psico_sugerencia,
            'evaluacion_psico_evapaicog': evaluacion_psico_evapaicog,
            'evaluacion_psico_puntaje': evaluacion_psico_puntaje,
            'evaluacion_psico_estado': evaluacion_psico_estado,
            'evaluacion_psico_estado_eva': evaluacion_psico_estado_eva,
            'evaluacion_psico_errores_tmta': evaluacion_psico_errores_tmta,
            'evaluacion_psico_errores_tmtb': evaluacion_psico_errores_tmtb,
            'evaluacion_psico_porcentaje_psico': evaluacion_psico_porcentaje_psico,
            'evaluacion_psicope_id_eval_psicope': evaluacion_psicope_id_eval_psicope,
            'evaluacion_psicope_gestion': evaluacion_psicope_gestion,
            'evaluacion_psicope_id_estudiante': evaluacion_psicope_id_estudiante,
            'evaluacion_psicope_semestre': evaluacion_psicope_semestre,
            'evaluacion_psicope_rutdv': evaluacion_psicope_rutdv,
            'evaluacion_psicope_rut_evaluador': evaluacion_psicope_rut_evaluador,
            'evaluacion_psicope_fecha_evaluacion': evaluacion_psicope_fecha_evaluacion,
            'evaluacion_psicope_fecha_proceso': evaluacion_psicope_fecha_proceso,
            'evaluacion_psicope_par_reev': evaluacion_psicope_par_reev,
            'evaluacion_psicope_pspd_eval': evaluacion_psicope_pspd_eval,
            'evaluacion_psicope_pspd_tabdea': evaluacion_psicope_pspd_tabdea,
            'evaluacion_psicope_pspd_dea': evaluacion_psicope_pspd_dea,
            'evaluacion_psicope_discrepancias': evaluacion_psicope_discrepancias,
            'evaluacion_psicope_pspd_igc': evaluacion_psicope_pspd_igc,
            'evaluacion_psicope_pspd_igl': evaluacion_psicope_pspd_igl,
            'evaluacion_psicope_pspd_iige': evaluacion_psicope_pspd_iige,
            'evaluacion_psicope_pspd_igm': evaluacion_psicope_pspd_igm,
            'evaluacion_psicope_pspd_iprom': evaluacion_psicope_pspd_iprom,
            'evaluacion_psicope_pspd_criterio': evaluacion_psicope_pspd_criterio,
            'evaluacion_psicope_pse2023a_fi': evaluacion_psicope_pse2023a_fi,
            'evaluacion_psicope_pse2023a_fe': evaluacion_psicope_pse2023a_fe,
            'evaluacion_psicope_pse2023a_fo': evaluacion_psicope_pse2023a_fo,
            'evaluacion_psicope_pse2023a_pap': evaluacion_psicope_pse2023a_pap,
            'evaluacion_psicope_pse2023a_criterio': evaluacion_psicope_pse2023a_criterio,
            'evaluacion_psicope_pse2024b_feb': evaluacion_psicope_pse2024b_feb,
            'evaluacion_psicope_pse2024b_criterio': evaluacion_psicope_pse2024b_criterio,
            'evaluacion_psicope_fortalezas': evaluacion_psicope_fortalezas,
            'evaluacion_psicope_debilidades': evaluacion_psicope_debilidades,
            'evaluacion_psicope_sugerencias': evaluacion_psicope_sugerencias,
            'evaluacion_psicope_predominio_lateralidad': evaluacion_psicope_predominio_lateralidad,
            'evaluacion_psicope_predominio_hemisferio': evaluacion_psicope_predominio_hemisferio,
            'evaluacion_psicope_conducta': evaluacion_psicope_conducta,
            'evaluacion_psicope_intereses': evaluacion_psicope_intereses,
            'evaluacion_psicope_puntaje': evaluacion_psicope_puntaje,
            'evaluacion_psicope_logro': evaluacion_psicope_logro,
            'evaluacion_psicope_estado': evaluacion_psicope_estado,
            'evaluacion_psicope_estado_eva': evaluacion_psicope_estado_eva,
            'evaluacion_psicope_porcentaje_psicope': evaluacion_psicope_porcentaje_psicope,
            'evaluacion_tocup_id_eval_tocup': evaluacion_tocup_id_eval_tocup,
            'evaluacion_tocup_gestion': evaluacion_tocup_gestion,
            'evaluacion_tocup_id_estudiante': evaluacion_tocup_id_estudiante,
            'evaluacion_tocup_semestre': evaluacion_tocup_semestre,
            'evaluacion_tocup_rutdv': evaluacion_tocup_rutdv,
            'evaluacion_tocup_rut_evaluador': evaluacion_tocup_rut_evaluador,
            'evaluacion_tocup_fecha_evaluacion': evaluacion_tocup_fecha_evaluacion,
            'evaluacion_tocup_par_reev': evaluacion_tocup_par_reev,
            'evaluacion_tocup_fortalezas': evaluacion_tocup_fortalezas,
            'evaluacion_tocup_debilidades': evaluacion_tocup_debilidades,
            'evaluacion_tocup_par_eva_pai_psicomotor': evaluacion_tocup_par_eva_pai_psicomotor,
            'evaluacion_tocup_puntaje': evaluacion_tocup_puntaje,
            'evaluacion_tocup_Perf_senso_n1': evaluacion_tocup_Perf_senso_n1,
            'evaluacion_tocup_Perf_senso_n2': evaluacion_tocup_Perf_senso_n2,
            'evaluacion_tocup_Perf_senso_n3': evaluacion_tocup_Perf_senso_n3,
            'evaluacion_tocup_Perf_senso_n4': evaluacion_tocup_Perf_senso_n4,
            'evaluacion_tocup_Perf_senso_ja1': evaluacion_tocup_Perf_senso_ja1,
            'evaluacion_tocup_Perf_senso_ja2': evaluacion_tocup_Perf_senso_ja2,
            'evaluacion_tocup_Perf_senso_ja3': evaluacion_tocup_Perf_senso_ja3,
            'evaluacion_tocup_Perf_senso_ja4': evaluacion_tocup_Perf_senso_ja4,
            'evaluacion_tocup_estado': evaluacion_tocup_estado,
            'evaluacion_tocup_estado_eva': evaluacion_tocup_estado_eva,
            'evaluacion_tocup_porcentaje_tocup': evaluacion_tocup_porcentaje_tocup,
            'familia_id_familia': familia_id_familia,
            'familia_id_estudiante': familia_id_estudiante,
            'familia_nomapoderado1': familia_nomapoderado1,
            'familia_nomapoderado2': familia_nomapoderado2,
            'familia_gestion': familia_gestion,
            'familia_participacion': familia_participacion,
            'familia_puntuacion': familia_puntuacion,
            'familia_aspectoimportante': familia_aspectoimportante,
            'familia_aspectopaternal': familia_aspectopaternal,
            'familia_evpaipsico': familia_evpaipsico,
            'familia_puntaje': familia_puntaje,
            'pda_id_pda': pda_id_pda,
            'pda_id_estudiante': pda_id_estudiante,
            'pda_gestion': pda_gestion,
            'pda_semestre': pda_semestre,
            'pda_profesor_jefe': pda_profesor_jefe,
            'pda_profesion1': pda_profesion1,
            'pda_asistente_aula': pda_asistente_aula,
            'pda_profesion2': pda_profesion2,
            'pda_educador_diferencial': pda_educador_diferencial,
            'pda_horario_aula': pda_horario_aula,
            'pda_horario_recursos': pda_horario_recursos,
            'pda_tipo_apoyo': pda_tipo_apoyo,
            'pda_psicologo': pda_psicologo,
            'pda_horariopsi': pda_horariopsi,
            'pda_tipo_apoyo_psi': pda_tipo_apoyo_psi,
            'pda_fonoaudiologo': pda_fonoaudiologo,
            'pda_horariofono': pda_horariofono,
            'pda_tipo_apoyo_fono': pda_tipo_apoyo_fono,
            'pda_tocupacional': pda_tocupacional,
            'pda_horariotocup': pda_horariotocup,
            'pda_tipo_apoyo_tocup': pda_tipo_apoyo_tocup,
            'pda_pre_informacion': pda_pre_informacion,
            'pda_forma_respuesta': pda_forma_respuesta,
            'pda_entorno': pda_entorno,
            'pda_org_th': pda_org_th,
            'pda_grad_niv_comp': pda_grad_niv_comp,
            'pda_prio_obj': pda_prio_obj,
            'pda_temporalizacion': pda_temporalizacion,
            'pda_enriquecimiento': pda_enriquecimiento,
            'pda_eliminacion': pda_eliminacion,
            'pda_puntaje': pda_puntaje,
            'pda_nomenclatura': pda_nomenclatura,
            'pda_estado': pda_estado,
            'registro_id_registro': registro_id_registro,
            'registro_gestion': registro_gestion,
            'registro_id_estudiante': registro_id_estudiante,
            'registro_rut': registro_rut,
            'registro_id_curso': registro_id_curso,
            'registro_fecautorizacion': registro_fecautorizacion,
            'registro_estado': registro_estado,
            'registro_id_establecimiento': registro_id_establecimiento,
            'valoracion_id_valoracion': valoracion_id_valoracion,
            'valoracion_gestion': valoracion_gestion,
            'valoracion_id_estudiante': valoracion_id_estudiante,
            'valoracion_rut': valoracion_rut,
            'valoracion_valorvs': valoracion_valorvs,
            'valoracion_valorvsc': valoracion_valorvsc,
            'valoracion_valorvsd': valoracion_valorvsd,
            'valoracion_fecvaloracion': valoracion_fecvaloracion,
            'valoracion_rut_doctor': valoracion_rut_doctor,
            'valoracion_gestion_reev': valoracion_gestion_reev,
            'valoracion_comorbilidad': valoracion_comorbilidad,
            'valoracion_farmacos': valoracion_farmacos,
            'valoracion_oc': valoracion_oc,
            'valoracion_otras_atenciones': valoracion_otras_atenciones,
            'valoracion_especialidad': valoracion_especialidad,
            'valoracion_quienderiva': valoracion_quienderiva,
            'valoracion_antecedentes_der': valoracion_antecedentes_der,
            'valoracion_estado': valoracion_estado,
}
    contexto["predip_totc_percentil"] = f"< {registro.get('predisi_totc_infcor', '')}"
    contexto["predide_escena_percentil"] = f"< {registro.get('predide_infcor', '')}"
    contexto["predin_narracion_percentil"] = f"< {registro.get('predin_infcor', '')}"
    contexto["predtotf_forma_percentil"] = f"< {registro.get('predtotf_infcor', '')}"
    contexto["predisitotc_contenido_percentil"] = f"< {registro.get('predisitotc_infcor', '')}"

    doc.render(contexto)

    # Crear carpeta de salida
    carpeta_informes = "/var/www/mi_app_centroenti/static/informes"
    os.makedirs(carpeta_informes, exist_ok=True)
    nombre_estudiante_norm = normalizar_nombre(nombre_estudiante)
    nombre_archivo_norm = normalizar_nombre(nombre_archivo)

    # Generar nombres
    fecha_actual = datetime.today().strftime("%Y-%m-%d")
    nombre_salida = f"{nombre_archivo_norm}{nombre_estudiante_norm}{fecha_actual}"
    print("Nombre final del archivo:", nombre_salida)
    ruta_docx = os.path.join(carpeta_informes, f"{nombre_salida}.docx")
    ruta_pdf = os.path.join(carpeta_informes, f"{nombre_salida}.pdf")

    # Guardar archivo .docx
    try:
        doc.save(ruta_docx)
        print("Archivo DOCX guardado:", ruta_docx)
    except Exception as e:
        print("Error al guardar DOCX:", e)
        return None

    # Convertir a PDF usando LibreOffice en Linux
    ruta_pdf = convertir_a_pdf_linux(ruta_docx, carpeta_informes)
    if ruta_pdf:
        print("PDF generado correctamente:", ruta_pdf)
        print(carpeta_informes)
        return os.path.basename(ruta_pdf)
    else:
        return None


def recuperar_datos(data):
    print("Ruta /llega  a recuperar datos de tablas")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    establecimiento = data['establecimiento']
    codigo=data['codigoinforme']
    idestudiante=data['id_estudiante']
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        consulta= """
          SELECT  
              e.*, 
              a.*, 
              r.*, 
              c.*, 
              es.*, 
              v.*, 
              adir.*, 
              ados.*, 
              fono.*, 
              psico.*, 
              psicope.*, 
              tocup.*, 
              f.*, 
              pda.*
          FROM estudiante e
          LEFT JOIN antecedentes a ON e.id_estudiante = a.id_estudiante
          LEFT JOIN registro r ON e.id_estudiante = r.id_estudiante
          LEFT JOIN curso c ON r.id_curso = c.id_curso
          LEFT JOIN establecimiento es ON r.id_establecimiento = es.id_establecimiento
          LEFT JOIN valoracion v ON e.id_estudiante = v.id_estudiante
          LEFT JOIN evaluacion_adir adir ON e.id_estudiante = adir.id_estudiante
          LEFT JOIN evaluacion_ados ados ON e.id_estudiante = ados.id_estudiante
          LEFT JOIN evaluacion_fonoaudio fono ON e.id_estudiante = fono.id_estudiante
          LEFT JOIN evaluacion_psico psico ON e.id_estudiante = psico.id_estudiante
          LEFT JOIN evaluacion_psicope psicope ON e.id_estudiante = psicope.id_estudiante
          LEFT JOIN evaluacion_tocup tocup ON e.id_estudiante = tocup.id_estudiante
          LEFT JOIN familia f ON e.id_estudiante = f.id_estudiante
          LEFT JOIN pda pda ON e.id_estudiante = pda.id_estudiante
          WHERE e.id_estudiante = %s
        """
        print (consulta)
        cursor.execute(consulta, (idestudiante,))
        datos = cursor.fetchall()
        conn.close()
        if datos:
            print("datos:", datos)
            return {"status": "ok", "datos": datos}
        else:
            return {"status": "error", "mensaje": "no existen nombre_archivo"}

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
 
def recuperar_datos_profesionales(idestablecimiento):
    print("Ruta /llega  a recuperar datos de profesionales")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        consulta= """
        SELECT e.id_especialista, e.nombre_completo, e.rut, e.par_especialidad,
        p.dato_parametrico, e.id_establecimiento, e.fecingreso
        FROM especialista e inner join parametrica p 
        on e.par_especialidad=p.id_parametrica WHERE e.id_establecimiento = %s
        """
        print (consulta)
        cursor.execute(consulta, (idestablecimiento,))
        especialista = cursor.fetchall()
        conn.close()
        if especialista:
            print("datos:", especialista)
            return {"status": "ok", "especialista": especialista}
        else:
            return {"status": "error", "mensaje": "no existen nombre_archivo"}

    except pymysql.MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@informes_bp.route("/listado_informes", methods=["POST"])
def listado_informes_individuales():
    print("Ruta /prueba  llega a ruta listado_informes_individuales")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    establecimiento = data['establecimiento']
    curso = data['curso']
    gestion = data['gestion']
    semestre= data['semestre']
    codigoplantilla=  data['codigoplantilla']
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        #  consulta="select e.id_estudiante, a.gestion, e.nombre_completo, e.rutdv ,e.fecnacimiento, e.nacionalidad  FROM estudiante e " \
        #  +"  inner join registro a on a.id_estudiante = e.id_estudiante " \
        #  +"   inner join establecimiento b on a.id_establecimiento =b.id_establecimiento  " \
        #  +"  inner join curso c on a.id_curso= c.id_curso  " \
        #  +f"  where a.id_establecimiento='{establecimiento}'  and c.sigla='{curso}' "
        consulta=" SELECT e.id_estudiante, a.gestion,    e.nombre_completo,    e.rutdv,    e.fecnacimiento,  e.nacionalidad,  i.id_informe  FROM estudiante e " \
            +"  inner join registro a on a.id_estudiante = e.id_estudiante " \
            +"   inner join establecimiento b on a.id_establecimiento =b.id_establecimiento  " \
            +"  inner join curso c on a.id_curso= c.id_curso  " \
            +" left join informes_generados i ON i.id_estudiante = e.id_estudiante " \
            +f"  and i.gestion = '{gestion}' and i.semestre = '{semestre}' and i.codigo ='{codigoplantilla}' " \
            +f"  where a.id_establecimiento='{establecimiento}'  and c.sigla='{curso}' "

        print(consulta)
        cursor.execute(consulta)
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
