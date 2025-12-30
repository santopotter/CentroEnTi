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
import sys
import shutil
import unicodedata



import subprocess

informes_bp = Blueprint("informes", __name__)
def normalizar_nombre(nombre_archivo):
    # Quita tildes y caracteres especiales
    return unicodedata.normalize('NFKD', nombre_archivo).encode('ascii', 'ignore').decode('utf-8')

def convertir_a_pdf_linux(ruta_docx, carpeta_destino):
    try:
        if not os.path.exists(ruta_docx):
            print("❌ El archivo no existe:", ruta_docx)
            return None

        comando = [
            "xvfb-run",  # IMPORTANTE en servidores sin entorno gráfico
            "libreoffice",
            "--headless",
            "--convert-to", "pdf",
            "--outdir", carpeta_destino,
            ruta_docx
        ]
        result = subprocess.run(comando, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("✅ PDF generado correctamente")
        print("STDOUT:", result.stdout.decode())
        print("STDERR:", result.stderr.decode())

        nombre_pdf_original = os.path.splitext(os.path.basename(ruta_docx))[0]
        nombre_pdf = normalizar_nombre(nombre_pdf_original) + ".pdf"        
        ruta_pdf = os.path.join(carpeta_destino, nombre_pdf)
        if os.path.exists(ruta_pdf):
            return ruta_pdf
        else:
            print("❌ El PDF no se generó en la ruta esperada:", ruta_pdf)
            return None
    except subprocess.CalledProcessError as e:
        print("❌ Error durante conversión:", e)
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
        cursor.execute(f"SELECT id_plantilla, codigo, nombre_informe, titulo_informe, nombre_plantilla, nombre_archivo, id_establecimiento, estado FROM plantillas_informes where id_establecimiento='{establecimiento}'and estado=1")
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
    print(">>> Entrando a genera_informe", file=sys.stderr)
    print("Ruta /prueba genera_informe")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    for campo in ["fecha_articulacion", "fecha_ajuste", "fecha_analisis", "fecha_duracion"]:
      if campo not in data:
        data[campo] = ""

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
        print("❌ Error de base de datos:", e)
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    
    except Exception as e:
        print("❌ Error inesperado:", e)
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    
def generar_archivo(titulo_informe, nombre_plantilla, nombre_archivo, data):
 
    print("titulo_informe:", titulo_informe)
    print("Plantilla:", nombre_plantilla)
    print("nombre_archivo:", nombre_archivo)

    print("Establecimiento:", data['establecimiento'])

    # Recuperar datos
    datosestudiante = recuperar_datos(data)
    registro = datosestudiante["datos"]
    nombre_estudiante = (registro['nombre_completo']).replace(" ", "")
    print(nombre_estudiante)

    datos_profesionales = recuperar_datos_profesionales(data['establecimiento'])
    especialistas = datos_profesionales["especialista"][0]
    print(especialistas)
    print(especialistas["nombre_especialista"])

    APP_DIR = os.path.dirname(os.path.abspath(__file__))  # /var/www/mi_app_centroenti/app
    print(os.path.abspath(__file__))
    PROYECTO_DIR = os.path.dirname(APP_DIR)               # /var/www/mi_app_centroenti
    RUTA_STATIC_INFORMES = os.path.join(PROYECTO_DIR, "static", "informes")
    os.makedirs(RUTA_STATIC_INFORMES, exist_ok=True)
    # Ruta de plantilla
    ruta_plantilla = os.path.join(current_app.root_path, "plantillas", nombre_plantilla)
    print("Ruta plantilla:", ruta_plantilla)
    
    if not os.path.exists(ruta_plantilla):
      print("❌ No existe plantilla:", ruta_plantilla)
      return None

    try:
        doc = DocxTemplate(ruta_plantilla)
        print("✅ Plantilla cargada correctamente")
    except Exception as e:
        print("❌ Error al cargar la plantilla:", e)
        return None
        
    fecha_articulacion = data.get("fecha_articulacion", "")
    fecha_ajuste = data.get("fecha_ajuste", "")
    fecha_analisis = data.get("fecha_analisis", "")
    fecha_duracion = data.get("fecha_duracion", "")
    
    print("Campos de fechas en contexto:")
    print("fecha_articulacion:", fecha_articulacion)
    print("fecha_ajuste:", fecha_ajuste)
    print("fecha_analisis:", fecha_analisis)
    print("fecha_duracion:", fecha_duracion)
    antecedentes_id_antecedentes = registro.get('antecedentes.id_antecedentes', '')
    antecedentes_gestion = registro.get('antecedentes.gestion', '')
    antecedentes_id_estudiante = registro.get('antecedentes.id_estudiante', '')
    antecedentes_rut = registro.get('antecedentes.rut', '')
    antecedentes_cn = registro.get('antecedentes.cn', '')
    antecedentes_fecautorizacion = registro.get('antecedentes_fecautorizacion', '')
    antecedentes_fecanamnesis = registro.get('antecedentes_fecanamnesis', '')
    antecedentes_anamnesis = registro.get('antecedentes_anamnesis', '')
    antecedentes_estado = registro.get('antecedentes_estado', '')
    curso_id_curso = registro.get('curso_id_curso', '')
    curso_sigla = registro.get('curso_sigla', '')
    curso_descripcion = registro.get('curso_descripcion', '')
    curso_id_establecimiento = registro.get('curso_id_establecimiento', '')
    curso_responsable = registro.get('curso_responsable', '')
    curso_fcreacion = registro.get('curso_fcreacion', '')
    curso_finicio = registro.get('curso_finicio', '')
    curso_usuarioregistro = registro.get('curso_usuarioregistro', '')
    establecimiento_id_establecimiento = registro.get('establecimiento_id_establecimiento', '')
    establecimiento_nombre = registro.get('establecimiento_nombre', '')
    establecimiento_direccion = registro.get('establecimiento_direccion', '')
    establecimiento_comuna = registro.get('establecimiento_comuna', '')
    establecimiento_rut = registro.get('establecimiento_rut', '')
    establecimiento_email = registro.get('establecimiento_email', '')
    establecimiento_numcelular = registro.get('establecimiento_numcelular', '')
    establecimiento_representante = registro.get('establecimiento_representante', '')
    establecimiento_feccreacion = registro.get('establecimiento_feccreacion', '')
    establecimiento_par_estado = registro.get('establecimiento_par_estado', '')
    establecimiento_rbd = registro.get('establecimiento_rbd', '')
    estudiante_id_estudiante = registro.get('estudiante_id_estudiante', '')
    estudiante_nombre_completo = registro.get('estudiante_nombre_completo', '')
    estudiante_nombre = registro.get('estudiante_nombre', '')
    estudiante_rut = registro.get('estudiante_rut', '')
    estudiante_rutdv = registro.get('estudiante_rutdv', '')
    estudiante_edad = registro.get('estudiante_edad', '')
    estudiante_fecnacimiento = registro.get('estudiante_fecnacimiento', '')
    estudiante_nee = registro.get('estudiante_nee', '')
    estudiante_nee_proyeccion=registro.get('estudiante_nee_proyeccion', '')
    estudiante_repitencia = registro.get('estudiante_repitencia', '')
    estudiante_foto = registro.get('estudiante_foto', '')
    estudiante_email = registro.get('estudiante_email', '')
    estudiante_numcelular = registro.get('estudiante_numcelular', '')
    estudiante_feccreacion = registro.get('estudiante_feccreacion', '')
    estudiante_nacionalidad = registro.get('estudiante_nacionalidad', '')
    estudiante_junaeb = registro.get('estudiante_junaeb', '')
    estudiante_estado = registro.get('estudiante_estado', '')
    evaluacion_adir_id_adir = registro.get('evaluacion_adir_id_adir', '')
    evaluacion_adir_id_estudiante = registro.get('evaluacion_adir_id_estudiante', '')
    evaluacion_adir_gestion = registro.get('evaluacion_adir_gestion', '')
    evaluacion_adir_semestre = registro.get('evaluacion_adir_semestre', '')
    evaluacion_adir_rutdv = registro.get('evaluacion_adir_rutdv', '')
    evaluacion_adir_rut_evaluador = registro.get('evaluacion_adir_rut_evaluador', '')
    evaluacion_adir_fecha_evaluacion = registro.get('evaluacion_adir_fecha_evaluacion', '')
    evaluacion_adir_resultado = registro.get('evaluacion_adir_resultado', '')
    evaluacion_adir_observacion = registro.get('evaluacion_adir_observacion', '')
    evaluacion_adir_analisis = registro.get('evaluacion_adir_analisis', '')
    evaluacion_adir_conclusion = registro.get('evaluacion_adir_conclusion', '')
    evaluacion_adir_estado = registro.get('evaluacion_adir_estado', '')
    evaluacion_adir_estado_eva = registro.get('evaluacion_adir_estado_eva', '')
    evaluacion_adir_corte_int = registro.get('evaluacion_adir_corte_int', '')
    evaluacion_adir_algor_int = registro.get('evaluacion_adir_algor_int', '')
    evaluacion_adir_corte_com = registro.get('evaluacion_adir_corte_com', '')
    evaluacion_adir_algor_com = registro.get('evaluacion_adir_algor_com', '')
    evaluacion_adir_corte_con = registro.get('evaluacion_adir_corte_con', '')
    evaluacion_adir_algor_con = registro.get('evaluacion_adir_algor_con', '')
    evaluacion_adir_corte_alt = registro.get('evaluacion_adir_corte_alt', '')
    evaluacion_adir_algor_alt = registro.get('evaluacion_adir_algor_alt', '')
    evaluacion_ados_id_ados = registro.get('evaluacion_ados_id_ados', '')
    evaluacion_ados_gestion = registro.get('evaluacion_ados_gestion', '')
    evaluacion_ados_id_estudiante = registro.get('evaluacion_ados_id_estudiante', '')
    evaluacion_ados_semestre = registro.get('evaluacion_ados_semestre', '')
    evaluacion_ados_rutdv = registro.get('evaluacion_ados_rutdv', '')
    evaluacion_ados_rut_evaluador = registro.get('evaluacion_ados_rut_evaluador', '')
    evaluacion_ados_fecha_evaluacion = registro.get('evaluacion_ados_fecha_evaluacion', '')
    evaluacion_ados_resultado = registro.get('evaluacion_ados_resultado', '')
    evaluacion_ados_observacion = registro.get('evaluacion_ados_observacion', '')
    evaluacion_ados_analisis = registro.get('evaluacion_ados_analisis', '')
    evaluacion_ados_conclusion = registro.get('evaluacion_ados_conclusion', '')
    evaluacion_ados_estado = registro.get('evaluacion_ados_estado', '')
    evaluacion_ados_estado_eva = registro.get('evaluacion_ados_estado_eva', '')
    evaluacion_ados_afesoc_com = registro.get('evaluacion_ados_afesoc_com', '')
    evaluacion_ados_afecsoc_inter = registro.get('evaluacion_ados_afecsoc_inter', '')
    evaluacion_ados_compor_res = registro.get('evaluacion_ados_compor_res', '')
    evaluacion_ados_punt_glob = registro.get('evaluacion_ados_punt_glob', '')
    evaluacion_ados_edad_crono = registro.get('evaluacion_ados_edad_crono', '')
    evaluacion_fonoaudio_id_eval_fonoaudio = registro.get('evaluacion_fonoaudio_id_eval_fonoaudio', '')
    evaluacion_fonoaudio_id_estudiante = registro.get('evaluacion_fonoaudio_id_estudiante', '')
    evaluacion_fonoaudio_rutdv = registro.get('evaluacion_fonoaudio_rutdv', '')
    evaluacion_fonoaudio_rut_evaluador = registro.get('evaluacion_fonoaudio_rut_evaluador', '')
    evaluacion_fonoaudio_gestion = registro.get('evaluacion_fonoaudio_gestion', '')
    evaluacion_fonoaudio_fecha_proceso = registro.get('evaluacion_fonoaudio_fecha_proceso', '')
    evaluacion_fonoaudio_semestre = registro.get('evaluacion_fonoaudio_semestre', '')
    evaluacion_fonoaudio_fecha_diagnostico = registro.get('evaluacion_fonoaudio_fecha_diagnostico', '')
    evaluacion_fonoaudio_tipoevaluacion = registro.get('evaluacion_fonoaudio_tipoevaluacion', '')
    evaluacion_fonoaudio_par_reev = registro.get('evaluacion_fonoaudio_par_reev', '')
    evaluacion_fonoaudio_par_teprosif = registro.get('evaluacion_fonoaudio_par_teprosif', '')
    evaluacion_fonoaudio_par_tecal = registro.get('evaluacion_fonoaudio_par_tecal', '')
    evaluacion_fonoaudio_par_stsgr = registro.get('evaluacion_fonoaudio_par_stsgr', '')
    evaluacion_fonoaudio_par_stsge = registro.get('evaluacion_fonoaudio_par_stsge', '')
    evaluacion_fonoaudio_par_idtel = registro.get('evaluacion_fonoaudio_par_idtel', '')
    evaluacion_fonoaudio_teprosif_infde = registro.get('evaluacion_fonoaudio_teprosif_infde', '')
    evaluacion_fonoaudio_teprosif_infpun = registro.get('evaluacion_fonoaudio_teprosif_infpun', '')
    evaluacion_fonoaudio_teprosif_infren = registro.get('evaluacion_fonoaudio_teprosif_infren', '')
    evaluacion_fonoaudio_tecal_global_infde = registro.get('evaluacion_fonoaudio_tecal_global_infde', '')
    evaluacion_fonoaudio_tecal_global_infpunt = registro.get('evaluacion_fonoaudio_tecal_global_infpunt', '')
    evaluacion_fonoaudio_tecal_global_infren = registro.get('evaluacion_fonoaudio_tecal_global_infren', '')
    evaluacion_fonoaudio_tecal_voc_infde = registro.get('evaluacion_fonoaudio_tecal_voc_infde', '')
    evaluacion_fonoaudio_tecal_voc_infpunt = registro.get('evaluacion_fonoaudio_tecal_voc_infpunt', '')
    evaluacion_fonoaudio_tecal_voc_infren = registro.get('evaluacion_fonoaudio_tecal_voc_infren', '')
    evaluacion_fonoaudio_tecal_morf_infde = registro.get('evaluacion_fonoaudio_tecal_morf_infde', '')
    evaluacion_fonoaudio_tecal_morf_infpunt = registro.get('evaluacion_fonoaudio_tecal_morf_infpunt', '')
    evaluacion_fonoaudio_tecal_morf_infren = registro.get('evaluacion_fonoaudio_tecal_morf_infren', '')
    evaluacion_fonoaudio_tecal_sint_infde = registro.get('evaluacion_fonoaudio_tecal_sint_infde', '')
    evaluacion_fonoaudio_tecal_sint_infpunt = registro.get('evaluacion_fonoaudio_tecal_sint_infpunt', '')
    evaluacion_fonoaudio_tecal_sint_infren = registro.get('evaluacion_fonoaudio_tecal_sint_infren', '')
    evaluacion_fonoaudio_stsgr_infde = registro.get('evaluacion_fonoaudio_stsgr_infde', '')
    evaluacion_fonoaudio_stsgr_infpunt = registro.get('evaluacion_fonoaudio_stsgr_infpunt', '')
    evaluacion_fonoaudio_stsgr_infper = registro.get('evaluacion_fonoaudio_stsgr_infper', '')
    evaluacion_fonoaudio_stsgr_infren = registro.get('evaluacion_fonoaudio_stsgr_infren', '')
    evaluacion_fonoaudio_stsge_infde = registro.get('evaluacion_fonoaudio_stsge_infde', '')
    evaluacion_fonoaudio_stsge_infpunt = registro.get('evaluacion_fonoaudio_stsge_infpunt', '')
    evaluacion_fonoaudio_stsge_infper = registro.get('evaluacion_fonoaudio_stsge_infper', '')
    evaluacion_fonoaudio_stsge_infren = registro.get('evaluacion_fonoaudio_stsge_infren', '')
    evaluacion_fonoaudio_idtel1f_infpunt = registro.get('evaluacion_fonoaudio_idtel1f_infpunt', '')
    evaluacion_fonoaudio_idtel1f_infcor = registro.get('evaluacion_fonoaudio_idtel1f_infcor', '')
    evaluacion_fonoaudio_idtel1m_infpunt = registro.get('evaluacion_fonoaudio_idtel1m_infpunt', '')
    evaluacion_fonoaudio_idtel1m_infcor = registro.get('evaluacion_fonoaudio_idtel1m_infcor', '')
    evaluacion_fonoaudio_idtel1s_infpunt = registro.get('evaluacion_fonoaudio_idtel1s_infpunt', '')
    evaluacion_fonoaudio_idtel1s_infcor = registro.get('evaluacion_fonoaudio_idtel1s_infcor', '')
    evaluacion_fonoaudio_idtel1p_infpunt = registro.get('evaluacion_fonoaudio_idtel1p_infpunt', '')
    evaluacion_fonoaudio_idtel1p_infcor = registro.get('evaluacion_fonoaudio_idtel1p_infcor', '')
    evaluacion_fonoaudio_idtel1t_infpunt = registro.get('evaluacion_fonoaudio_idtel1t_infpunt', '')
    evaluacion_fonoaudio_idtel1t_infcor = registro.get('evaluacion_fonoaudio_idtel1t_infcor', '')
    evaluacion_fonoaudio_idtel1rp_infpunt = registro.get('evaluacion_fonoaudio_idtel1rp_infpunt', '')
    evaluacion_fonoaudio_idtel1rp_infcor = registro.get('evaluacion_fonoaudio_idtel1rp_infcor', '')
    evaluacion_fonoaudio_idtel1sp_infpunt = registro.get('evaluacion_fonoaudio_idtel1sp_infpunt', '')
    evaluacion_fonoaudio_idtel1sp_infcor = registro.get('evaluacion_fonoaudio_idtel1sp_infcor', '')
    evaluacion_fonoaudio_idtel1sa_infpunt = registro.get('evaluacion_fonoaudio_idtel1sa_infpunt', '')
    evaluacion_fonoaudio_idtel1sa_infcor = registro.get('evaluacion_fonoaudio_idtel1sa_infcor', '')
    evaluacion_fonoaudio_idtel1rf_infpunt = registro.get('evaluacion_fonoaudio_idtel1rf_infpunt', '')
    evaluacion_fonoaudio_idtel1rf_infcor = registro.get('evaluacion_fonoaudio_idtel1rf_infcor', '')
    evaluacion_fonoaudio_idtel1rm_infpunt = registro.get('evaluacion_fonoaudio_idtel1rm_infpunt', '')
    evaluacion_fonoaudio_idtel1rm_infcor = registro.get('evaluacion_fonoaudio_idtel1rm_infcor', '')
    evaluacion_fonoaudio_idtel1rc_infpunt = registro.get('evaluacion_fonoaudio_idtel1rc_infpunt', '')
    evaluacion_fonoaudio_idtel1trc_infcor = registro.get('evaluacion_fonoaudio_idtel1trc_infcor', '')
    evaluacion_fonoaudio_idtel1fh_infpunt = registro.get('evaluacion_fonoaudio_idtel1fh_infpunt', '')
    evaluacion_fonoaudio_idtel1fh_infcor = registro.get('evaluacion_fonoaudio_idtel1fh_infcor', '')
    evaluacion_fonoaudio_idtel1tot_infpunt = registro.get('evaluacion_fonoaudio_idtel1tot_infpunt', '')
    evaluacion_fonoaudio_idtel1tot_infcor = registro.get('evaluacion_fonoaudio_idtel1tot_infcor', '')
    evaluacion_fonoaudio_idtel2f_infpunt = registro.get('evaluacion_fonoaudio_idtel2f_infpunt', '')
    evaluacion_fonoaudio_idtel2f_infcor = registro.get('evaluacion_fonoaudio_idtel2f_infcor', '')
    evaluacion_fonoaudio_idtel2m_infpunt = registro.get('evaluacion_fonoaudio_idtel2m_infpunt', '')
    evaluacion_fonoaudio_idtel2m_infcor = registro.get('evaluacion_fonoaudio_idtel2m_infcor', '')
    evaluacion_fonoaudio_idtel2s_infpunt = registro.get('evaluacion_fonoaudio_idtel2s_infpunt', '')
    evaluacion_fonoaudio_idtel2s_infcor = registro.get('evaluacion_fonoaudio_idtel2s_infcor', '')
    evaluacion_fonoaudio_idtel2p_infpunt = registro.get('evaluacion_fonoaudio_idtel2p_infpunt', '')
    evaluacion_fonoaudio_idtel2p_infcor = registro.get('evaluacion_fonoaudio_idtel2p_infcor', '')
    evaluacion_fonoaudio_idtel2t_infpunt = registro.get('evaluacion_fonoaudio_idtel2t_infpunt', '')
    evaluacion_fonoaudio_idtel2t_infcor = registro.get('evaluacion_fonoaudio_idtel2t_infcor', '')
    evaluacion_fonoaudio_idtel2rp_infpunt = registro.get('evaluacion_fonoaudio_idtel2rp_infpunt', '')
    evaluacion_fonoaudio_idtel2rp_infcor = registro.get('evaluacion_fonoaudio_idtel2rp_infcor', '')
    evaluacion_fonoaudio_idtel2sp_infpunt = registro.get('evaluacion_fonoaudio_idtel2sp_infpunt', '')
    evaluacion_fonoaudio_idtel2sp_infcor = registro.get('evaluacion_fonoaudio_idtel2sp_infcor', '')
    evaluacion_fonoaudio_idtel2sa_infpunt = registro.get('evaluacion_fonoaudio_idtel2sa_infpunt', '')
    evaluacion_fonoaudio_idtel2sa_infcor = registro.get('evaluacion_fonoaudio_idtel2sa_infcor', '')
    evaluacion_fonoaudio_idtel2rf_infpunt = registro.get('evaluacion_fonoaudio_idtel2rf_infpunt', '')
    evaluacion_fonoaudio_idtel2rf_infcor = registro.get('evaluacion_fonoaudio_idtel2rf_infcor', '')
    evaluacion_fonoaudio_idtel2rm_infpunt = registro.get('evaluacion_fonoaudio_idtel2rm_infpunt', '')
    evaluacion_fonoaudio_idtel2rm_infcor = registro.get('evaluacion_fonoaudio_idtel2rm_infcor', '')
    evaluacion_fonoaudio_idtel2rc_infpunt = registro.get('evaluacion_fonoaudio_idtel2rc_infpunt', '')
    evaluacion_fonoaudio_idtel2trc_infcor = registro.get('evaluacion_fonoaudio_idtel2trc_infcor', '')
    evaluacion_fonoaudio_idtel2fh_infpunt = registro.get('evaluacion_fonoaudio_idtel2fh_infpunt', '')
    evaluacion_fonoaudio_idtel2fh_infcor = registro.get('evaluacion_fonoaudio_idtel2fh_infcor', '')
    evaluacion_fonoaudio_idtel2tot_infpunt = registro.get('evaluacion_fonoaudio_idtel2tot_infpunt', '')
    evaluacion_fonoaudio_idtel2tot_infcor = registro.get('evaluacion_fonoaudio_idtel2tot_infcor', '')
    evaluacion_fonoaudio_pefes1ec_infpunt = registro.get('evaluacion_fonoaudio_pefes1ec_infpunt', '')
    evaluacion_fonoaudio_pefes1ec_infcor = registro.get('evaluacion_fonoaudio_pefes1ec_infcor', '')
    evaluacion_fonoaudio_pefes1rtu_infpunt = registro.get('evaluacion_fonoaudio_pefes1rtu_infpunt', '')
    evaluacion_fonoaudio_pefes1rtu_infcor = registro.get('evaluacion_fonoaudio_pefes1rtu_infcor', '')
    evaluacion_fonoaudio_pefes1d_infpunt = registro.get('evaluacion_fonoaudio_pefes1d_infpunt', '')
    evaluacion_fonoaudio_pefes1d_infcor = registro.get('evaluacion_fonoaudio_pefes1d_infcor', '')
    evaluacion_fonoaudio_pefes1sv_infpunt = registro.get('evaluacion_fonoaudio_pefes1sv_infpunt', '')
    evaluacion_fonoaudio_pefes1sv_infcor = registro.get('evaluacion_fonoaudio_pefes1sv_infcor', '')
    evaluacion_fonoaudio_pefes1aa_infpunt = registro.get('evaluacion_fonoaudio_pefes1aa_infpunt', '')
    evaluacion_fonoaudio_pefes1aa_infcor = registro.get('evaluacion_fonoaudio_pefes1aa_infcor', '')
    evaluacion_fonoaudio_pefes1sa_infpunt = registro.get('evaluacion_fonoaudio_pefes1sa_infpunt', '')
    evaluacion_fonoaudio_pefes1sa_infcor = registro.get('evaluacion_fonoaudio_pefes1sa_infcor', '')
    evaluacion_fonoaudio_pefes1clf_infpunt = registro.get('evaluacion_fonoaudio_pefes1clf_infpunt', '')
    evaluacion_fonoaudio_pefes1clf_infcor = registro.get('evaluacion_fonoaudio_pefes1clf_infcor', '')
    evaluacion_fonoaudio_pefes1tota_infpunt = registro.get('evaluacion_fonoaudio_pefes1tota_infpunt', '')
    evaluacion_fonoaudio_pefes1tota_infcor = registro.get('evaluacion_fonoaudio_pefes1tota_infcor', '')
    evaluacion_fonoaudio_pefem1co_infpunt = registro.get('evaluacion_fonoaudio_pefem1co_infpunt', '')
    evaluacion_fonoaudio_pefem1co_infcor = registro.get('evaluacion_fonoaudio_pefem1co_infcor', '')
    evaluacion_fonoaudio_pefem1com_infpunt = registro.get('evaluacion_fonoaudio_pefem1com_infpunt', '')
    evaluacion_fonoaudio_pefem1com_infcor = registro.get('evaluacion_fonoaudio_pefem1com_infcor', '')
    evaluacion_fonoaudio_pefem1n_infpunt = registro.get('evaluacion_fonoaudio_pefem1n_infpunt', '')
    evaluacion_fonoaudio_pefem1n_infcor = registro.get('evaluacion_fonoaudio_pefem1n_infcor', '')
    evaluacion_fonoaudio_pefem1desc_infpunt = registro.get('evaluacion_fonoaudio_pefem1desc_infpunt', '')
    evaluacion_fonoaudio_pefem1desc_infcor = registro.get('evaluacion_fonoaudio_pefem1desc_infcor', '')
    evaluacion_fonoaudio_pefem1arg_infpunt = registro.get('evaluacion_fonoaudio_pefem1arg_infpunt', '')
    evaluacion_fonoaudio_pefem1arg_infcor = registro.get('evaluacion_fonoaudio_pefem1arg_infcor', '')
    evaluacion_fonoaudio_pefem1totb_infpunt = registro.get('evaluacion_fonoaudio_pefem1totb_infpunt', '')
    evaluacion_fonoaudio_pefem1totb_infcor = registro.get('evaluacion_fonoaudio_pefem1totb_infcor', '')
    evaluacion_fonoaudio_pefe1totab_infpunt = registro.get('evaluacion_fonoaudio_pefe1totab_infpunt', '')
    evaluacion_fonoaudio_pefe1totab_infcor = registro.get('evaluacion_fonoaudio_pefe1totab_infcor', '')
    evaluacion_fonoaudio_pefe1ren_infpunt = registro.get('evaluacion_fonoaudio_pefe1ren_infpunt', '')
    evaluacion_fonoaudio_pefes2mv_infpunt = registro.get('evaluacion_fonoaudio_pefes2mv_infpunt', '')
    evaluacion_fonoaudio_pefes2mv_infcor = registro.get('evaluacion_fonoaudio_pefes2mv_infcor', '')
    evaluacion_fonoaudio_pefes2sa_infpunt = registro.get('evaluacion_fonoaudio_pefes2sa_infpunt', '')
    evaluacion_fonoaudio_pefes2sa_infcor = registro.get('evaluacion_fonoaudio_pefes2sa_infcor', '')
    evaluacion_fonoaudio_pefes2ec_infpunt = registro.get('evaluacion_fonoaudio_pefes2ec_infpunt', '')
    evaluacion_fonoaudio_pefes2ec_infcor = registro.get('evaluacion_fonoaudio_pefes2ec_infcor', '')
    evaluacion_fonoaudio_pefes2lf_infpunt = registro.get('evaluacion_fonoaudio_pefes2lf_infpunt', '')
    evaluacion_fonoaudio_pefes2lf_infcor = registro.get('evaluacion_fonoaudio_pefes2lf_infcor', '')
    evaluacion_fonoaudio_pefes2tota_infpunt = registro.get('evaluacion_fonoaudio_pefes2tota_infpunt', '')
    evaluacion_fonoaudio_pefes2tota_infcor = registro.get('evaluacion_fonoaudio_pefes2tota_infcor', '')
    evaluacion_fonoaudio_pefem2co_infpunt = registro.get('evaluacion_fonoaudio_pefem2co_infpunt', '')
    evaluacion_fonoaudio_pefem2co_infcor = registro.get('evaluacion_fonoaudio_pefem2co_infcor', '')
    evaluacion_fonoaudio_pefem2ucs_infpunt = registro.get('evaluacion_fonoaudio_pefem2ucs_infpunt', '')
    evaluacion_fonoaudio_pefem2ucs_infcor = registro.get('evaluacion_fonoaudio_pefem2ucs_infcor', '')
    evaluacion_fonoaudio_pefem2md_infpunt = registro.get('evaluacion_fonoaudio_pefem2md_infpunt', '')
    evaluacion_fonoaudio_pefem2md_infcor = registro.get('evaluacion_fonoaudio_pefem2md_infcor', '')
    evaluacion_fonoaudio_pefem2com_infpunt = registro.get('evaluacion_fonoaudio_pefem2com_infpunt', '')
    evaluacion_fonoaudio_pefem2com_infcor = registro.get('evaluacion_fonoaudio_pefem2com_infcor', '')
    evaluacion_fonoaudio_pefem2totb_infpunt = registro.get('evaluacion_fonoaudio_pefem2totb_infpunt', '')
    evaluacion_fonoaudio_pefem2totb_infcor = registro.get('evaluacion_fonoaudio_pefem2totb_infcor', '')
    evaluacion_fonoaudio_pefep2sit_infpunt = registro.get('evaluacion_fonoaudio_pefep2sit_infpunt', '')
    evaluacion_fonoaudio_pefep2sit_infcor = registro.get('evaluacion_fonoaudio_pefep2sit_infcor', '')
    evaluacion_fonoaudio_pefep2totc_infpunt = registro.get('evaluacion_fonoaudio_pefep2totc_infpunt', '')
    evaluacion_fonoaudio_pefep2totc_infcor = registro.get('evaluacion_fonoaudio_pefep2totc_infcor', '')
    evaluacion_fonoaudio_pefe2totabc_infpunt = registro.get('evaluacion_fonoaudio_pefe2totabc_infpunt', '')
    evaluacion_fonoaudio_pefe2totabc_infcor = registro.get('evaluacion_fonoaudio_pefe2totabc_infcor', '')
    evaluacion_fonoaudio_pefe2ren_infpunt = registro.get('evaluacion_fonoaudio_pefe2ren_infpunt', '')
    evaluacion_fonoaudio_predis_infpunt = registro.get('evaluacion_fonoaudio_predis_infpunt', '')
    evaluacion_fonoaudio_predis_infcor = registro.get('evaluacion_fonoaudio_predis_infcor', '')
    evaluacion_fonoaudio_predicl1_infpunt = registro.get('evaluacion_fonoaudio_predicl1_infpunt', '')
    evaluacion_fonoaudio_predicl1_infcor = registro.get('evaluacion_fonoaudio_predicl1_infcor', '')
    evaluacion_fonoaudio_predia_infpunt = registro.get('evaluacion_fonoaudio_predia_infpunt', '')
    evaluacion_fonoaudio_predia_infcor = registro.get('evaluacion_fonoaudio_predia_infcor', '')
    evaluacion_fonoaudio_predicl2_infpunt = registro.get('evaluacion_fonoaudio_predicl2_infpunt', '')
    evaluacion_fonoaudio_predicl2_infcor = registro.get('evaluacion_fonoaudio_predicl2_infcor', '')
    evaluacion_fonoaudio_prediinf_infpunt = registro.get('evaluacion_fonoaudio_prediinf_infpunt', '')
    evaluacion_fonoaudio_prediinf_infcor = registro.get('evaluacion_fonoaudio_prediinf_infcor', '')
    evaluacion_fonoaudio_preditota_infpunt = registro.get('evaluacion_fonoaudio_preditota_infpunt', '')
    evaluacion_fonoaudio_preditota_infcor = registro.get('evaluacion_fonoaudio_preditota_infcor', '')
    evaluacion_fonoaudio_prediptot_infpunt = registro.get('evaluacion_fonoaudio_prediptot_infpunt', '')
    evaluacion_fonoaudio_prediptot_infcor = registro.get('evaluacion_fonoaudio_prediptot_infcor', '')
    evaluacion_fonoaudio_predide_infpunt = registro.get('evaluacion_fonoaudio_predide_infpunt', '')
    evaluacion_fonoaudio_predide_infcor = registro.get('evaluacion_fonoaudio_predide_infcor', '')
    evaluacion_fonoaudio_predin_infpunt = registro.get('evaluacion_fonoaudio_predin_infpunt', '')
    evaluacion_fonoaudio_predin_infcor = registro.get('evaluacion_fonoaudio_predin_infcor', '')
    evaluacion_fonoaudio_preditotf_infpunt = registro.get('evaluacion_fonoaudio_preditotf_infpunt', '')
    evaluacion_fonoaudio_preditotf_infcor = registro.get('evaluacion_fonoaudio_preditotf_infcor', '')
    evaluacion_fonoaudio_predisitotc_infpunt = registro.get('evaluacion_fonoaudio_predisitotc_infpunt', '')
    evaluacion_fonoaudio_predisitotc_infcor = registro.get('evaluacion_fonoaudio_predisitotc_infcor', '')
    evaluacion_fonoaudio_predifpp = registro.get('evaluacion_fonoaudio_predifpp', '')
    evaluacion_fonoaudio_predife = registro.get('evaluacion_fonoaudio_predife', '')
    evaluacion_fonoaudio_predifom = registro.get('evaluacion_fonoaudio_predifom', '')
    evaluacion_fonoaudio_predifpm = registro.get('evaluacion_fonoaudio_predifpm', '')
    evaluacion_fonoaudio_predifm = registro.get('evaluacion_fonoaudio_predifm', '')
    evaluacion_fonoaudio_predifapp = registro.get('evaluacion_fonoaudio_predifapp', '')
    evaluacion_fonoaudio_predifcs = registro.get('evaluacion_fonoaudio_predifcs', '')
    evaluacion_fonoaudio_predinprep = registro.get('evaluacion_fonoaudio_predinprep', '')
    evaluacion_fonoaudio_predinnacc = registro.get('evaluacion_fonoaudio_predinnacc', '')
    evaluacion_fonoaudio_predinnobs = registro.get('evaluacion_fonoaudio_predinnobs', '')
    evaluacion_fonoaudio_predinres = registro.get('evaluacion_fonoaudio_predinres', '')
    evaluacion_fonoaudio_predinepc = registro.get('evaluacion_fonoaudio_predinepc', '')
    evaluacion_fonoaudio_predinfin = registro.get('evaluacion_fonoaudio_predinfin', '')
    evaluacion_fonoaudio_predincoms = registro.get('evaluacion_fonoaudio_predincoms', '')
    evaluacion_fonoaudio_predicte = registro.get('evaluacion_fonoaudio_predicte', '')
    evaluacion_fonoaudio_predicre = registro.get('evaluacion_fonoaudio_predicre', '')
    evaluacion_fonoaudio_predicrc = registro.get('evaluacion_fonoaudio_predicrc', '')
    evaluacion_fonoaudio_predictm = registro.get('evaluacion_fonoaudio_predictm', '')
    evaluacion_fonoaudio_predictd = registro.get('evaluacion_fonoaudio_predictd', '')
    evaluacion_fonoaudio_predictem = registro.get('evaluacion_fonoaudio_predictem', '')
    evaluacion_fonoaudio_predicrelt = registro.get('evaluacion_fonoaudio_predicrelt', '')
    evaluacion_fonoaudio_predicrelc = registro.get('evaluacion_fonoaudio_predicrelc', '')
    evaluacion_fonoaudio_predictipm = registro.get('evaluacion_fonoaudio_predictipm', '')
    evaluacion_fonoaudio_predicntotn = registro.get('evaluacion_fonoaudio_predicntotn', '')
    evaluacion_fonoaudio_habla = registro.get('evaluacion_fonoaudio_habla', '')
    evaluacion_fonoaudio_nivel_fonetico = registro.get('evaluacion_fonoaudio_nivel_fonetico', '')
    evaluacion_fonoaudio_nivel_semantico = registro.get('evaluacion_fonoaudio_nivel_semantico', '')
    evaluacion_fonoaudio_nivel_morfosin = registro.get('evaluacion_fonoaudio_nivel_morfosin', '')
    evaluacion_fonoaudio_nivel_pragmatico = registro.get('evaluacion_fonoaudio_nivel_pragmatico', '')
    evaluacion_fonoaudio_sugerencias = registro.get('evaluacion_fonoaudio_sugerencias', '')
    evaluacion_fonoaudio_fortalezas = registro.get('evaluacion_fonoaudio_fortalezas', '')
    evaluacion_fonoaudio_debilidades = registro.get('evaluacion_fonoaudio_debilidades', '')
    evaluacion_fonoaudio_par_eva_pai_comunicacional = registro.get('evaluacion_fonoaudio_par_eva_pai_comunicacional', '')
    evaluacion_fonoaudio_puntaje = registro.get('evaluacion_fonoaudio_puntaje', '')
    evaluacion_fonoaudio_estado = registro.get('evaluacion_fonoaudio_estado', '')
    evaluacion_fonoaudio_estado_eva = registro.get('evaluacion_fonoaudio_estado_eva', '')
    evaluacion_fonoaudio_stsge_de = registro.get('evaluacion_fonoaudio_stsge_de', '')
    evaluacion_fonoaudio_stsge_punt = registro.get('evaluacion_fonoaudio_stsge_punt', '')
    evaluacion_fonoaudio_stsge_per = registro.get('evaluacion_fonoaudio_stsge_per', '')
    evaluacion_fonoaudio_stsge_ren = registro.get('evaluacion_fonoaudio_stsge_ren', '')
    evaluacion_fonoaudio_idtel2p_invsil = registro.get('evaluacion_fonoaudio_idtel2p_invsil', '')
    evaluacion_fonoaudio_idtel2c_invsil = registro.get('evaluacion_fonoaudio_idtel2c_invsil', '')
    evaluacion_fonoaudio_idtel2p_unfon = registro.get('evaluacion_fonoaudio_idtel2p_unfon', '')
    evaluacion_fonoaudio_idtel2c_unfon = registro.get('evaluacion_fonoaudio_idtel2c_unfon', '')
    evaluacion_fonoaudio_intel2p_relat = registro.get('evaluacion_fonoaudio_intel2p_relat', '')
    evaluacion_fonoaudio_intel2c_relat = registro.get('evaluacion_fonoaudio_intel2c_relat', '')
    evaluacion_fonoaudio_intel2p_formcon = registro.get('evaluacion_fonoaudio_intel2p_formcon', '')
    evaluacion_fonoaudio_intel2c_formcon = registro.get('evaluacion_fonoaudio_intel2c_formcon', '')
    evaluacion_fonoaudio_intel2c_recon = registro.get('evaluacion_fonoaudio_intel2c_recon', '')
    evaluacion_fonoaudio_intel2p_resin = registro.get('evaluacion_fonoaudio_intel2p_resin', '')
    evaluacion_fonoaudio_pefe1sp_evcat = registro.get('evaluacion_fonoaudio_pefe1sp_evcat', '')
    evaluacion_fonoaudio_pefe1sc_evcat = registro.get('evaluacion_fonoaudio_pefe1sc_evcat', '')
    evaluacion_fonoaudio_pefe1sp_def = registro.get('evaluacion_fonoaudio_pefe1sp_def', '')
    evaluacion_fonoaudio_pefe1sc_def = registro.get('evaluacion_fonoaudio_pefe1sc_def', '')
    evaluacion_fonoaudio_pefe1sp_aud = registro.get('evaluacion_fonoaudio_pefe1sp_aud', '')
    evaluacion_fonoaudio_pefe1sc_aud = registro.get('evaluacion_fonoaudio_pefe1sc_aud', '')
    evaluacion_fonoaudio_pefe1sp_cont = registro.get('evaluacion_fonoaudio_pefe1sp_cont', '')
    evaluacion_fonoaudio_pefe1sc_cont = registro.get('evaluacion_fonoaudio_pefe1sc_cont', '')
    evaluacion_fonoaudio_pefe1sp_tota = registro.get('evaluacion_fonoaudio_pefe1sp_tota', '')
    evaluacion_fonoaudio_pefe1sc_tota = registro.get('evaluacion_fonoaudio_pefe1sc_tota', '')
    evaluacion_fonoaudio_pefe1mp_orext = registro.get('evaluacion_fonoaudio_pefe1mp_orext', '')
    evaluacion_fonoaudio_pefe1mc_orext = registro.get('evaluacion_fonoaudio_pefe1mc_orext', '')
    evaluacion_fonoaudio_pefe1mp_compor = registro.get('evaluacion_fonoaudio_pefe1mp_compor', '')
    evaluacion_fonoaudio_pefe1mc_compor = registro.get('evaluacion_fonoaudio_pefe1mc_compor', '')
    evaluacion_fonoaudio_pefe1mp_narr = registro.get('evaluacion_fonoaudio_pefe1mp_narr', '')
    evaluacion_fonoaudio_pefe1mc_narr = registro.get('evaluacion_fonoaudio_pefe1mc_narr', '')
    evaluacion_fonoaudio_pefe1mp_desc = registro.get('evaluacion_fonoaudio_pefe1mp_desc', '')
    evaluacion_fonoaudio_pefe1mc_desc = registro.get('evaluacion_fonoaudio_pefe1mc_desc', '')
    evaluacion_fonoaudio_pefe1mp_lenges = registro.get('evaluacion_fonoaudio_pefe1mp_lenges', '')
    evaluacion_fonoaudio_pefe1mc_lenges = registro.get('evaluacion_fonoaudio_pefe1mc_lenges', '')
    evaluacion_fonoaudio_pefe1mp_totb = registro.get('evaluacion_fonoaudio_pefe1mp_totb', '')
    evaluacion_fonoaudio_pefe1mc_totb = registro.get('evaluacion_fonoaudio_pefe1mc_totb', '')
    evaluacion_fonoaudio_pefe1cp_corel = registro.get('evaluacion_fonoaudio_pefe1cp_corel', '')
    evaluacion_fonoaudio_pefe1cc_corel = registro.get('evaluacion_fonoaudio_pefe1cc_corel', '')
    evaluacion_fonoaudio_pefe1cp_resit = registro.get('evaluacion_fonoaudio_pefe1cp_resit', '')
    evaluacion_fonoaudio_pefe1cc_resit = registro.get('evaluacion_fonoaudio_pefe1cc_resit', '')
    evaluacion_fonoaudio_pefe1cp_recab = registro.get('evaluacion_fonoaudio_pefe1cp_recab', '')
    evaluacion_fonoaudio_pefe1cc_recab = registro.get('evaluacion_fonoaudio_pefe1cc_recab', '')
    evaluacion_fonoaudio_pefe1cp_ejor = registro.get('evaluacion_fonoaudio_pefe1cp_ejor', '')
    evaluacion_fonoaudio_pefe1cc_ejor = registro.get('evaluacion_fonoaudio_pefe1cc_ejor', '')
    evaluacion_fonoaudio_pefe1cp_totc = registro.get('evaluacion_fonoaudio_pefe1cp_totc', '')
    evaluacion_fonoaudio_pefe1cc_totc = registro.get('evaluacion_fonoaudio_pefe1cc_totc', '')
    evaluacion_fonoaudio_pefe1cp_totabc = registro.get('evaluacion_fonoaudio_pefe1cp_totabc', '')
    evaluacion_fonoaudio_pefe1c_totcort = registro.get('evaluacion_fonoaudio_pefe1c_totcort', '')
    evaluacion_fonoaudio_pefe1_rend = registro.get('evaluacion_fonoaudio_pefe1_rend', '')
    evaluacion_fonoaudio_kelee1_conim = registro.get('evaluacion_fonoaudio_kelee1_conim', '')
    evaluacion_fonoaudio_kelee1_discau = registro.get('evaluacion_fonoaudio_kelee1_discau', '')
    evaluacion_fonoaudio_kelee1_idfon = registro.get('evaluacion_fonoaudio_kelee1_idfon', '')
    evaluacion_fonoaudio_kelee1_velden = registro.get('evaluacion_fonoaudio_kelee1_velden', '')
    evaluacion_fonoaudio_kelee1_consil = registro.get('evaluacion_fonoaudio_kelee1_consil', '')
    evaluacion_fonoaudio_kelee1_confon = registro.get('evaluacion_fonoaudio_kelee1_confon', '')
    evaluacion_fonoaudio_kelee1_voc = registro.get('evaluacion_fonoaudio_kelee1_voc', '')
    evaluacion_fonoaudio_kelee1_disc = registro.get('evaluacion_fonoaudio_kelee1_disc', '')
    evaluacion_fonoaudio_kelee1_leclog = registro.get('evaluacion_fonoaudio_kelee1_leclog', '')
    evaluacion_fonoaudio_kelee1_inf = registro.get('evaluacion_fonoaudio_kelee1_inf', '')
    evaluacion_fonoaudio_kelee1_prialf = registro.get('evaluacion_fonoaudio_kelee1_prialf', '')
    evaluacion_fonoaudio_kelee2_conlex = registro.get('evaluacion_fonoaudio_kelee2_conlex', '')
    evaluacion_fonoaudio_kelee2_confono = registro.get('evaluacion_fonoaudio_kelee2_confono', '')
    evaluacion_fonoaudio_kelee2_prialf = registro.get('evaluacion_fonoaudio_kelee2_prialf', '')
    evaluacion_fonoaudio_kelee2_deco = registro.get('evaluacion_fonoaudio_kelee2_deco', '')
    evaluacion_fonoaudio_kelee2_recvi = registro.get('evaluacion_fonoaudio_kelee2_recvi', '')
    evaluacion_fonoaudio_kelee2_conim = registro.get('evaluacion_fonoaudio_kelee2_conim', '')
    evaluacion_fonoaudio_kelee2_flulec = registro.get('evaluacion_fonoaudio_kelee2_flulec', '')
    evaluacion_fonoaudio_kelee2_vocab = registro.get('evaluacion_fonoaudio_kelee2_vocab', '')
    evaluacion_fonoaudio_kelee2_conmor = registro.get('evaluacion_fonoaudio_kelee2_conmor', '')
    evaluacion_fonoaudio_kelee2_contex = registro.get('evaluacion_fonoaudio_kelee2_contex', '')
    evaluacion_fonoaudio_kelee2_razver = registro.get('evaluacion_fonoaudio_kelee2_razver', '')
    evaluacion_fonoaudio_kelee2_sint = registro.get('evaluacion_fonoaudio_kelee2_sint', '')
    evaluacion_fonoaudio_kelee2_teomen = registro.get('evaluacion_fonoaudio_kelee2_teomen', '')
    evaluacion_fonoaudio_kelee2_motim = registro.get('evaluacion_fonoaudio_kelee2_motim', '')
    evaluacion_fonoaudio_kelee2_funej = registro.get('evaluacion_fonoaudio_kelee2_funej', '')
    evaluacion_fonoaudio_kelee2_habtra = registro.get('evaluacion_fonoaudio_kelee2_habtra', '')
    evaluacion_fonoaudio_kelee2_gentex = registro.get('evaluacion_fonoaudio_kelee2_gentex', '')
    evaluacion_fonoaudio_kelee2_etlec = registro.get('evaluacion_fonoaudio_kelee2_etlec', '')
    evaluacion_fonoaudio_kelee2_calec = registro.get('evaluacion_fonoaudio_kelee2_calec', '')
    evaluacion_fonoaudio_dsmiv_dsmv = registro.get('evaluacion_fonoaudio_dsmiv_dsmv', '')
    evaluacion_fonoaudio_fono_aula = registro.get('evaluacion_fonoaudio_fono_aula', '')
    evaluacion_fonoaudio_apoyo_comunicaional = registro.get('evaluacion_fonoaudio_apoyo_comunicaional', '')
    evaluacion_fonoaudio_avances_fonetico_fonologico = registro.get('evaluacion_fonoaudio_avances_fonetico_fonologico', '')
    evaluacion_fonoaudio_avances_semantico = registro.get('evaluacion_fonoaudio_avances_semantico', '')
    evaluacion_fonoaudio_avances_morfosintaxis = registro.get('evaluacion_fonoaudio_avances_morfosintaxis', '')
    evaluacion_fonoaudio_avances_pragmatica = registro.get('evaluacion_fonoaudio_avances_pragmatica', '')
    evaluacion_fonoaudio_equipo_transdisciplinario = registro.get('evaluacion_fonoaudio_equipo_transdisciplinario', '')
    evaluacion_psico_id_eval_psico = registro.get('evaluacion_psico_id_eval_psico', '')
    evaluacion_psico_rutdv = registro.get('evaluacion_psico_rutdv', '')
    evaluacion_psico_gestion = registro.get('evaluacion_psico_gestion', '')
    evaluacion_psico_id_estudiante = registro.get('evaluacion_psico_id_estudiante', '')
    evaluacion_psico_semestre = registro.get('evaluacion_psico_semestre', '')
    evaluacion_psico_rut_evaluador = registro.get('evaluacion_psico_rut_evaluador', '')
    evaluacion_psico_fecha_evaluacion = registro.get('evaluacion_psico_fecha_evaluacion', '')
    evaluacion_psico_rut_proceso = registro.get('evaluacion_psico_rut_proceso', '')
    evaluacion_psico_fecha_proceso = registro.get('evaluacion_psico_fecha_proceso', '')
    evaluacion_psico_edad_social = registro.get('evaluacion_psico_edad_social', '')
    evaluacion_psico_edad_cronol = registro.get('evaluacion_psico_edad_cronol', '')
    evaluacion_psico_reev_w = registro.get('evaluacion_psico_reev_w', '')
    evaluacion_psico_psd_a = registro.get('evaluacion_psico_psd_a', '')
    evaluacion_psico_psd_b = registro.get('evaluacion_psico_psd_b', '')
    evaluacion_psico_pscca_a = registro.get('evaluacion_psico_pscca_a', '')
    evaluacion_psico_pscca_b = registro.get('evaluacion_psico_pscca_b', '')
    evaluacion_psico_psctda_a = registro.get('evaluacion_psico_psctda_a', '')
    evaluacion_psico_psctda_b = registro.get('evaluacion_psico_psctda_b', '')
    evaluacion_psico_pscoc_a = registro.get('evaluacion_psico_pscoc_a', '')
    evaluacion_psico_pscoc_b = registro.get('evaluacion_psico_pscoc_b', '')
    evaluacion_psico_cit_punt = registro.get('evaluacion_psico_cit_punt', '')
    evaluacion_psico_cit_per = registro.get('evaluacion_psico_cit_per', '')
    evaluacion_psico_cit_desc = registro.get('evaluacion_psico_cit_desc', '')
    evaluacion_psico_cit_diag = registro.get('evaluacion_psico_cit_diag', '')
    evaluacion_psico_cv_punt = registro.get('evaluacion_psico_cv_punt', '')
    evaluacion_psico_cv_per = registro.get('evaluacion_psico_cv_per', '')
    evaluacion_psico_cv_desc = registro.get('evaluacion_psico_cv_desc', '')
    evaluacion_psico_cv_diag = registro.get('evaluacion_psico_cv_diag', '')
    evaluacion_psico_ve_punt = registro.get('evaluacion_psico_ve_punt', '')
    evaluacion_psico_ve_per = registro.get('evaluacion_psico_ve_per', '')
    evaluacion_psico_ve_desc = registro.get('evaluacion_psico_ve_desc', '')
    evaluacion_psico_ve_diag = registro.get('evaluacion_psico_ve_diag', '')
    evaluacion_psico_rf_punt = registro.get('evaluacion_psico_rf_punt', '')
    evaluacion_psico_rf_per = registro.get('evaluacion_psico_rf_per', '')
    evaluacion_psico_rf_desc = registro.get('evaluacion_psico_rf_desc', '')
    evaluacion_psico_rf_diag = registro.get('evaluacion_psico_rf_diag', '')
    evaluacion_psico_mt_punt = registro.get('evaluacion_psico_mt_punt', '')
    evaluacion_psico_mt_per = registro.get('evaluacion_psico_mt_per', '')
    evaluacion_psico_mt_desc = registro.get('evaluacion_psico_mt_desc', '')
    evaluacion_psico_mt_diag = registro.get('evaluacion_psico_mt_diag', '')
    evaluacion_psico_vp_punt = registro.get('evaluacion_psico_vp_punt', '')
    evaluacion_psico_vp_per = registro.get('evaluacion_psico_vp_per', '')
    evaluacion_psico_vp_desc = registro.get('evaluacion_psico_vp_desc', '')
    evaluacion_psico_vp_diag = registro.get('evaluacion_psico_vp_diag', '')
    evaluacion_psico_ca_punt = registro.get('evaluacion_psico_ca_punt', '')
    evaluacion_psico_ca_per = registro.get('evaluacion_psico_ca_per', '')
    evaluacion_psico_ca_desc = registro.get('evaluacion_psico_ca_desc', '')
    evaluacion_psico_ca_diag = registro.get('evaluacion_psico_ca_diag', '')
    evaluacion_psico_cat = registro.get('evaluacion_psico_cat', '')
    evaluacion_psico_rp_punt = registro.get('evaluacion_psico_rp_punt', '')
    evaluacion_psico_rp_per = registro.get('evaluacion_psico_rp_per', '')
    evaluacion_psico_rp_desc = registro.get('evaluacion_psico_rp_desc', '')
    evaluacion_psico_rp_diag = registro.get('evaluacion_psico_rp_diag', '')
    evaluacion_psico_cc_punt = registro.get('evaluacion_psico_cc_punt', '')
    evaluacion_psico_cc_per = registro.get('evaluacion_psico_cc_per', '')
    evaluacion_psico_cc_desc = registro.get('evaluacion_psico_cc_desc', '')
    evaluacion_psico_cc_diag = registro.get('evaluacion_psico_cc_diag', '')
    evaluacion_psico_an_punt = registro.get('evaluacion_psico_an_punt', '')
    evaluacion_psico_an_per = registro.get('evaluacion_psico_an_per', '')
    evaluacion_psico_an_desc = registro.get('evaluacion_psico_an_desc', '')
    evaluacion_psico_an_diag = registro.get('evaluacion_psico_an_diag', '')
    evaluacion_psico_mr_punt = registro.get('evaluacion_psico_mr_punt', '')
    evaluacion_psico_mr_per = registro.get('evaluacion_psico_mr_per', '')
    evaluacion_psico_mr_desc = registro.get('evaluacion_psico_mr_desc', '')
    evaluacion_psico_mr_diag = registro.get('evaluacion_psico_mr_diag', '')
    evaluacion_psico_rd_punt = registro.get('evaluacion_psico_rd_punt', '')
    evaluacion_psico_rd_per = registro.get('evaluacion_psico_rd_per', '')
    evaluacion_psico_rd_desc = registro.get('evaluacion_psico_rd_desc', '')
    evaluacion_psico_rd_diag = registro.get('evaluacion_psico_rd_diag', '')
    evaluacion_psico_cl_punt = registro.get('evaluacion_psico_cl_punt', '')
    evaluacion_psico_cl_per = registro.get('evaluacion_psico_cl_per', '')
    evaluacion_psico_cl_desc = registro.get('evaluacion_psico_cl_desc', '')
    evaluacion_psico_cl_diag = registro.get('evaluacion_psico_cl_diag', '')
    evaluacion_psico_voc_punt = registro.get('evaluacion_psico_voc_punt', '')
    evaluacion_psico_voc_per = registro.get('evaluacion_psico_voc_per', '')
    evaluacion_psico_voc_desc = registro.get('evaluacion_psico_voc_desc', '')
    evaluacion_psico_voc_diag = registro.get('evaluacion_psico_voc_diag', '')
    evaluacion_psico_bal_punt = registro.get('evaluacion_psico_bal_punt', '')
    evaluacion_psico_bal_per = registro.get('evaluacion_psico_bal_per', '')
    evaluacion_psico_bal_desc = registro.get('evaluacion_psico_bal_desc', '')
    evaluacion_psico_bal_diag = registro.get('evaluacion_psico_bal_diag', '')
    evaluacion_psico_rv_punt = registro.get('evaluacion_psico_rv_punt', '')
    evaluacion_psico_rv_per = registro.get('evaluacion_psico_rv_per', '')
    evaluacion_psico_rv_desc = registro.get('evaluacion_psico_rv_desc', '')
    evaluacion_psico_rv_diag = registro.get('evaluacion_psico_rv_diag', '')
    evaluacion_psico_ri_punt = registro.get('evaluacion_psico_ri_punt', '')
    evaluacion_psico_ri_per = registro.get('evaluacion_psico_ri_per', '')
    evaluacion_psico_ri_desc = registro.get('evaluacion_psico_ri_desc', '')
    evaluacion_psico_ri_diag = registro.get('evaluacion_psico_ri_diag', '')
    evaluacion_psico_bs_punt = registro.get('evaluacion_psico_bs_punt', '')
    evaluacion_psico_bs_per = registro.get('evaluacion_psico_bs_per', '')
    evaluacion_psico_bs_desc = registro.get('evaluacion_psico_bs_desc', '')
    evaluacion_psico_bs_diag = registro.get('evaluacion_psico_bs_diag', '')
    evaluacion_psico_ari_punt = registro.get('evaluacion_psico_ari_punt', '')
    evaluacion_psico_ari_per = registro.get('evaluacion_psico_ari_per', '')
    evaluacion_psico_ari_desc = registro.get('evaluacion_psico_ari_desc', '')
    evaluacion_psico_ari_diag = registro.get('evaluacion_psico_ari_diag', '')
    evaluacion_psico_inf_punt = registro.get('evaluacion_psico_inf_punt', '')
    evaluacion_psico_inf_per = registro.get('evaluacion_psico_inf_per', '')
    evaluacion_psico_inf_desc = registro.get('evaluacion_psico_inf_desc', '')
    evaluacion_psico_inf_diag = registro.get('evaluacion_psico_inf_diag', '')
    evaluacion_psico_hab_con = registro.get('evaluacion_psico_hab_con', '')
    evaluacion_psico_hab_soc = registro.get('evaluacion_psico_hab_soc', '')
    evaluacion_psico_hab_pra = registro.get('evaluacion_psico_hab_pra', '')
    evaluacion_psico_icapmot_punt = registro.get('evaluacion_psico_icapmot_punt', '')
    evaluacion_psico_icapmot_desc = registro.get('evaluacion_psico_icapmot_desc', '')
    evaluacion_psico_icapsoc_punt = registro.get('evaluacion_psico_icapsoc_punt', '')
    evaluacion_psico_icapsoc_desc = registro.get('evaluacion_psico_icapsoc_desc', '')
    evaluacion_psico_icapper_punt = registro.get('evaluacion_psico_icapper_punt', '')
    evaluacion_psico_icapper_desc = registro.get('evaluacion_psico_icapper_desc', '')
    evaluacion_psico_icapdia_punt = registro.get('evaluacion_psico_icapdia_punt', '')
    evaluacion_psico_icapdia_desc = registro.get('evaluacion_psico_icapdia_desc', '')
    evaluacion_psico_psicotda = registro.get('evaluacion_psico_psicotda', '')
    evaluacion_psico_evtda = registro.get('evaluacion_psico_evtda', '')
    evaluacion_psico_tr_punt = registro.get('evaluacion_psico_tr_punt', '')
    evaluacion_psico_tr_comp = registro.get('evaluacion_psico_tr_comp', '')
    evaluacion_psico_ta_punt = registro.get('evaluacion_psico_ta_punt', '')
    evaluacion_psico_ta_comp = registro.get('evaluacion_psico_ta_comp', '')
    evaluacion_psico_o_punt = registro.get('evaluacion_psico_o_punt', '')
    evaluacion_psico_o_desc = registro.get('evaluacion_psico_o_desc', '')
    evaluacion_psico_o_comp = registro.get('evaluacion_psico_o_comp', '')
    evaluacion_psico_c_desc = registro.get('evaluacion_psico_c_desc', '')
    evaluacion_psico_c_punt = registro.get('evaluacion_psico_c_punt', '')
    evaluacion_psico_c_comp = registro.get('evaluacion_psico_c_comp', '')
    evaluacion_psico_tot_punt = registro.get('evaluacion_psico_tot_punt', '')
    evaluacion_psico_tot_desc = registro.get('evaluacion_psico_tot_desc', '')
    evaluacion_psico_tot_comp = registro.get('evaluacion_psico_tot_comp', '')
    evaluacion_psico_con_desc = registro.get('evaluacion_psico_con_desc', '')
    evaluacion_psico_con_punt = registro.get('evaluacion_psico_con_punt', '')
    evaluacion_psico_con_comp = registro.get('evaluacion_psico_con_comp', '')
    evaluacion_psico_var_comp = registro.get('evaluacion_psico_var_comp', '')
    evaluacion_psico_var_desc = registro.get('evaluacion_psico_var_desc', '')
    evaluacion_psico_var_punt = registro.get('evaluacion_psico_var_punt', '')
    evaluacion_psico_tmta_desc = registro.get('evaluacion_psico_tmta_desc', '')
    evaluacion_psico_tmta_time = registro.get('evaluacion_psico_tmta_time', '')
    evaluacion_psico_tmtb_desc = registro.get('evaluacion_psico_tmtb_desc', '')
    evaluacion_psico_tmtb_time = registro.get('evaluacion_psico_tmtb_time', '')
    evaluacion_psico_obser_psi = registro.get('evaluacion_psico_obser_psi', '')
    evaluacion_psico_tda = registro.get('evaluacion_psico_tda', '')
    evaluacion_psico_fortalezas = registro.get('evaluacion_psico_fortalezas', '')
    evaluacion_psico_debilidades = registro.get('evaluacion_psico_debilidades', '')
    evaluacion_psico_fun_pie = registro.get('evaluacion_psico_fun_pie', '')
    evaluacion_psico_sugerencia = registro.get('evaluacion_psico_sugerencia', '')
    evaluacion_psico_evapaicog = registro.get('evaluacion_psico_evapaicog', '')
    evaluacion_psico_puntaje = registro.get('evaluacion_psico_puntaje', '')
    evaluacion_psico_estado = registro.get('evaluacion_psico_estado', '')
    evaluacion_psico_estado_eva = registro.get('evaluacion_psico_estado_eva', '')
    evaluacion_psico_errores_tmta = registro.get('evaluacion_psico_errores_tmta', '')
    evaluacion_psico_errores_tmtb = registro.get('evaluacion_psico_errores_tmtb', '')
    evaluacion_psicope_id_eval_psicope = registro.get('evaluacion_psicope_id_eval_psicope', '')
    evaluacion_psicope_gestion = registro.get('evaluacion_psicope_gestion', '')
    evaluacion_psicope_id_estudiante = registro.get('evaluacion_psicope_id_estudiante', '')
    evaluacion_psicope_semestre = registro.get('evaluacion_psicope_semestre', '')
    evaluacion_psicope_rutdv = registro.get('evaluacion_psicope_rutdv', '')
    evaluacion_psicope_rut_evaluador = registro.get('evaluacion_psicope_rut_evaluador', '')
    evaluacion_psicope_fecha_evaluacion = registro.get('evaluacion_psicope_fecha_evaluacion', '')
    evaluacion_psicope_fecha_proceso = registro.get('evaluacion_psicope_fecha_proceso', '')
    evaluacion_psicope_par_reev = registro.get('evaluacion_psicope_par_reev', '')
    evaluacion_psicope_pspd_eval = registro.get('evaluacion_psicope_pspd_eval', '')
    evaluacion_psicope_pspd_tabdea = registro.get('evaluacion_psicope_pspd_tabdea', '')
    evaluacion_psicope_pspd_dea = registro.get('evaluacion_psicope_pspd_dea', '')
    evaluacion_psicope_pspd_igc = registro.get('evaluacion_psicope_pspd_igc', '')
    evaluacion_psicope_pspd_igl = registro.get('evaluacion_psicope_pspd_igl', '')
    evaluacion_psicope_pspd_iige = registro.get('evaluacion_psicope_pspd_iige', '')
    evaluacion_psicope_pspd_igm = registro.get('evaluacion_psicope_pspd_igm', '')
    evaluacion_psicope_pspd_iprom = registro.get('evaluacion_psicope_pspd_iprom', '')
    evaluacion_psicope_pspd_criterio = registro.get('evaluacion_psicope_pspd_criterio', '')
    evaluacion_psicope_pse2023a_fi = registro.get('evaluacion_psicope_pse2023a_fi', '')
    evaluacion_psicope_pse2023a_fe = registro.get('evaluacion_psicope_pse2023a_fe', '')
    evaluacion_psicope_pse2023a_fo = registro.get('evaluacion_psicope_pse2023a_fo', '')
    evaluacion_psicope_pse2023a_pap = registro.get('evaluacion_psicope_pse2023a_pap', '')
    evaluacion_psicope_pse2023a_criterio = registro.get('evaluacion_psicope_pse2023a_criterio', '')
    evaluacion_psicope_pse2024b_feb = registro.get('evaluacion_psicope_pse2024b_feb', '')
    evaluacion_psicope_pse2024b_criterio = registro.get('evaluacion_psicope_pse2024b_criterio', '')
    evaluacion_psicope_fortalezas = registro.get('evaluacion_psicope_fortalezas', '')
    evaluacion_psicope_debilidades = registro.get('evaluacion_psicope_debilidades', '')
    evaluacion_psicope_sugerencias = registro.get('evaluacion_psicope_sugerencias', '')
    evaluacion_psicope_predominio_lateralidad = registro.get('evaluacion_psicope_predominio_lateralidad', '')
    evaluacion_psicope_predominio_hemisferio = registro.get('evaluacion_psicope_predominio_hemisferio', '')
    evaluacion_psicope_conducta = registro.get('evaluacion_psicope_conducta', '')
    evaluacion_psicope_intereses = registro.get('evaluacion_psicope_intereses', '')
    evaluacion_psicope_puntaje = registro.get('evaluacion_psicope_puntaje', '')
    evaluacion_psicope_logro = registro.get('evaluacion_psicope_logro', '')
    evaluacion_psicope_estado = registro.get('evaluacion_psicope_estado', '')
    evaluacion_psicope_estado_eva = registro.get('evaluacion_psicope_estado_eva', '')
    evaluacion_psicope_progresos = registro.get('evaluacion_psicope_progresos', '')
    evaluacion_psicope_necapoyo = registro.get('evaluacion_psicope_necapoyo', '')    
    evaluacion_tocup_id_eval_tocup = registro.get('evaluacion_tocup_id_eval_tocup', '')
    evaluacion_tocup_gestion = registro.get('evaluacion_tocup_gestion', '')
    evaluacion_tocup_id_estudiante = registro.get('evaluacion_tocup_id_estudiante', '')
    evaluacion_tocup_semestre = registro.get('evaluacion_tocup_semestre', '')
    evaluacion_tocup_rutdv = registro.get('evaluacion_tocup_rutdv', '')
    evaluacion_tocup_rut_evaluador = registro.get('evaluacion_tocup_rut_evaluador', '')
    evaluacion_tocup_fecha_evaluacion = registro.get('evaluacion_tocup_fecha_evaluacion', '')
    evaluacion_tocup_par_reev = registro.get('evaluacion_tocup_par_reev', '')
    evaluacion_tocup_fortalezas = registro.get('evaluacion_tocup_fortalezas', '')
    evaluacion_tocup_debilidades = registro.get('evaluacion_tocup_debilidades', '')
    evaluacion_tocup_par_eva_pai_psicomotor = registro.get('evaluacion_tocup_par_eva_pai_psicomotor', '')
    evaluacion_tocup_puntaje = registro.get('evaluacion_tocup_puntaje', '')
    evaluacion_tocup_Perf_senso_n1 = registro.get('evaluacion_tocup_Perf_senso_n1', '')
    evaluacion_tocup_Perf_senso_n2 = registro.get('evaluacion_tocup_Perf_senso_n2', '')
    evaluacion_tocup_Perf_senso_n3 = registro.get('evaluacion_tocup_Perf_senso_n3', '')
    evaluacion_tocup_Perf_senso_n4 = registro.get('evaluacion_tocup_Perf_senso_n4', '')
    evaluacion_tocup_Perf_senso_ja1 = registro.get('evaluacion_tocup_Perf_senso_ja1', '')
    evaluacion_tocup_Perf_senso_ja2 = registro.get('evaluacion_tocup_Perf_senso_ja2', '')
    evaluacion_tocup_Perf_senso_ja3 = registro.get('evaluacion_tocup_Perf_senso_ja3', '')
    evaluacion_tocup_Perf_senso_ja4 = registro.get('evaluacion_tocup_Perf_senso_ja4', '')
    evaluacion_tocup_estado = registro.get('evaluacion_tocup_estado', '')
    evaluacion_tocup_estado_eva = registro.get('evaluacion_tocup_estado_eva', '')
    familia_id_familia = registro.get('familia_id_familia', '')
    familia_id_estudiante = registro.get('familia_id_estudiante', '')
    familia_nomapoderado1 = registro.get('familia_nomapoderado1', '')
    familia_nomapoderado2 = registro.get('familia_nomapoderado2', '')
    familia_gestion = registro.get('familia_gestion', '')
    familia_participacion = registro.get('familia_participacion', '')
    familia_puntuacion = registro.get('familia_puntuacion', '')
    familia_aspectoimportante = registro.get('familia_aspectoimportante', '')
    familia_aspectopaternal = registro.get('familia_aspectopaternal', '')
    familia_evpaipsico = registro.get('familia_evpaipsico', '')
    familia_puntaje = registro.get('familia_puntaje', '')
    pda_id_pda = registro.get('pda_id_pda', '')
    pda_id_estudiante = registro.get('pda_id_estudiante', '')
    pda_gestion = registro.get('pda_gestion', '')
    pda_semestre = registro.get('pda_semestre', '')
    pda_profesor_jefe = registro.get('pda_profesor_jefe', '')
    pda_profesion1 = registro.get('pda_profesion1', '')
    pda_asistente_aula = registro.get('pda_asistente_aula', '')
    pda_profesion2 = registro.get('pda_profesion2', '')
    pda_educador_diferencial = registro.get('pda_educador_diferencial', '')
    pda_horario_aula = registro.get('pda_horario_aula', '')
    pda_horario_recursos = registro.get('pda_horario_recursos', '')
    pda_tipo_apoyo = registro.get('pda_tipo_apoyo', '')
    pda_psicologo = registro.get('pda_psicologo', '')
    pda_horariopsi = registro.get('pda_horariopsi', '')
    pda_tipo_apoyo_psi = registro.get('pda_tipo_apoyo_psi', '')
    pda_fonoaudiologo = registro.get('pda_fonoaudiologo', '')
    pda_horariofono = registro.get('pda_horariofono', '')
    pda_tipo_apoyo_fono = registro.get('pda_tipo_apoyo_fono', '')
    pda_tocupacional = registro.get('pda_tocupacional', '')
    pda_horariotocup = registro.get('pda_horariotocup', '')
    pda_tipo_apoyo_tocup = registro.get('pda_tipo_apoyo_tocup', '')
    pda_pre_informacion = registro.get('pda_pre_informacion', '')
    pda_forma_respuesta = registro.get('pda_forma_respuesta', '')
    pda_entorno = registro.get('pda_entorno', '')
    pda_org_th = registro.get('pda_org_th', '')
    pda_grad_niv_comp = registro.get('pda_grad_niv_comp', '')
    pda_prio_obj = registro.get('pda_prio_obj', '')
    pda_temporalizacion = registro.get('pda_temporalizacion', '')
    pda_enriquecimiento = registro.get('pda_enriquecimiento', '')
    pda_eliminacion = registro.get('pda_eliminacion', '')
    pda_puntaje = registro.get('pda_puntaje', '')
    pda_nomenclatura = registro.get('pda_nomenclatura', '')
    pda_estado = registro.get('pda_estado', '')
    registro_id_registro = registro.get('registro_id_registro', '')
    registro_gestion = registro.get('registro_gestion', '')
    registro_id_estudiante = registro.get('registro_id_estudiante', '')
    registro_rut = registro.get('registro_rut', '')
    registro_id_curso = registro.get('registro_id_curso', '')
    registro_fecautorizacion = registro.get('registro_fecautorizacion', '')
    registro_estado = registro.get('registro_estado', '')
    registro_id_establecimiento = registro.get('registro_id_establecimiento', '')
    valoracion_id_valoracion = registro.get('valoracion_id_valoracion', '')
    valoracion_gestion = registro.get('valoracion_gestion', '')
    valoracion_id_estudiante = registro.get('valoracion_id_estudiante', '')
    valoracion_rut = registro.get('valoracion_rut', '')
    valoracion_valorvs = registro.get('valoracion_valorvs', '')
    valoracion_valorvsc = registro.get('valoracion_valorvsc', '')
    valoracion_valorvsd = registro.get('valoracion_valorvsd', '')
    valoracion_fecvaloracion = registro.get('valoracion_fecvaloracion', '')
    valoracion_rut_doctor = registro.get('valoracion_rut_doctor', '')
    valoracion_gestion_reev = registro.get('valoracion_gestion_reev', '')
    valoracion_comorbilidad = registro.get('valoracion_comorbilidad', '')
    valoracion_farmacos = registro.get('valoracion_farmacos', '')
    valoracion_oc = registro.get('valoracion_oc', '')
    valoracion_otras_atenciones = registro.get('valoracion_otras_atenciones', '')
    valoracion_especialidad = registro.get('valoracion_especialidad', '')
    valoracion_quienderiva = registro.get('valoracion_quienderiva', '')
    valoracion_antecedentes_der = registro.get('valoracion_antecedentes_der', '')
    valoracion_estado = registro.get('valoracion_estado', '')
    evaluacion_tocup_porcentaje_tocup=registro.get('evaluacion_tocup_porcentaje_tocup', '')
    evaluacion_fono_porcentaje_fono=registro.get('evaluacion_fono_porcentaje_fono', '')
    evaluacion_psico_porcentaje_psico=registro.get('evaluacion_psico_porcentaje_psico', '')
    evaluacion_psicope_porcentaje_psicope=registro.get('evaluacion_psicope_porcentaje_psicope', '')
    familia_porcentaje_familia=registro.get('familia_porcentaje_familia', '')
    evaluacion_tocup_porcentaje_tocup_b=registro.get('evaluacion_tocup_porcentaje_tocup_b', '')
    evaluacion_fono_porcentaje_fono_b=registro.get('evaluacion_fono_porcentaje_fono_b', '')
    evaluacion_psico_porcentaje_psico_b=registro.get('evaluacion_psico_porcentaje_psico_b', '')
    evaluacion_psicope_porcentaje_psicope_b=registro.get('evaluacion_psicope_porcentaje_psicope_b', '')
    familia_porcentaje_familia_b=registro.get('familia_porcentaje_familia_b', '')    
    fono_nombre_evaluador   = registro.get('fono_nombre_evaluador', '')
    psico_nombre_evaluador  = registro.get('psico_nombre_evaluador', '')
    psicope_nombre_evaluador = registro.get('psicope_nombre_evaluador', '')
    tocup_nombre_evaluador  = registro.get('tocup_nombre_evaluador', '')
    val_nombre_evaluador  = registro.get('val_nombre_evaluador', '')    
    vista_porcentaje_total=registro.get('vista_porcentaje_total','')
    vista_b_porcentaje_total_b=registro.get('vista_b_porcentaje_total_b','')
    vista_prom_promedio_total=registro.get('vista_prom_promedio_total','')
    vista_edad_edad_fono    = registro.get('edad_fono', '')
    vista_edad_edad_psico   = registro.get('edad_psico', '')
    vista_edad_edad_psicope = registro.get('edad_psicope', '')
    vista_edad_edad_adir    = registro.get('edad_adir', '')
    vista_edad_edad_ados    = registro.get('edad_ados', '')
    vista_edad_edad_tocup   = registro.get('edad_tocup', '')          
    
                

    codigo= data['codigoinforme']
    nombre_informe= data['nombre_informe']
    if (codigo =='INF1' and nombre_informe=='Plan de Apoyo'):
        contexto = dict(registro)
        contexto = {
            'fecha_articulacion': fecha_articulacion,
            'fecha_ajuste': fecha_ajuste,
            'fecha_analisis': fecha_analisis,
            'fecha_duracion': fecha_duracion,          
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
            'establecimiento_par_estado': establecimiento_par_estado,
            'establecimiento_rbd': establecimiento_rbd,
            'estudiante_id_estudiante': estudiante_id_estudiante,
            'estudiante_nombre_completo': estudiante_nombre_completo,
            'estudiante_nombre': estudiante_nombre,
            'estudiante_rut': estudiante_rut,
            'estudiante_rutdv': estudiante_rutdv,
            'estudiante_edad': estudiante_edad,
            'estudiante_fecnacimiento': estudiante_fecnacimiento,
            'estudiante_nee': estudiante_nee,
            'estudiante_nee_proyeccion':estudiante_nee_proyeccion,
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
            'evaluacion_psicope_progresos': evaluacion_psicope_progresos,
            'evaluacion_psicope_necapoyo': evaluacion_psicope_necapoyo,            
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
            'evaluacion_tocup_porcentaje_tocup':evaluacion_tocup_porcentaje_tocup,
            'evaluacion_fono_porcentaje_fono':evaluacion_fono_porcentaje_fono,
            'evaluacion_psico_porcentaje_psico':evaluacion_psico_porcentaje_psico,
            'evaluacion_psicope_porcentaje_psicope':evaluacion_psicope_porcentaje_psicope,
            'familia_porcentaje_familia':familia_porcentaje_familia,
            'evaluacion_tocup_porcentaje_tocup_b':evaluacion_tocup_porcentaje_tocup_b,
            'evaluacion_fono_porcentaje_fono_b':evaluacion_fono_porcentaje_fono_b,
            'evaluacion_psico_porcentaje_psico_b':evaluacion_psico_porcentaje_psico_b,
            'evaluacion_psicope_porcentaje_psicope_b':evaluacion_psicope_porcentaje_psicope_b,
            'familia_porcentaje_familia_b':familia_porcentaje_familia_b,            
            'vista_porcentaje_total':vista_porcentaje_total,
            'vista_b_porcentaje_total_b':vista_b_porcentaje_total_b,
            'vista_prom_promedio_total':vista_prom_promedio_total,
            'edad_fono'    : edad_fono,
            'edad_psico'   : edad_psico,
            'edad_psicope' : edad_psicope,
            'edad_adir'    : edad_adir,
            'edad_ados'    : edad_ados,
            'edad_tocup'   : edad_tocup,                          
            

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
            'establecimiento_par_estado': establecimiento_par_estado,
            'establecimiento_rbd': establecimiento_rbd,
            'estudiante_id_estudiante': estudiante_id_estudiante,
            'estudiante_nombre_completo': estudiante_nombre_completo,
            'estudiante_nombre': estudiante_nombre,
            'estudiante_rut': estudiante_rut,
            'estudiante_rutdv': estudiante_rutdv,
            'estudiante_edad': estudiante_edad,
            'estudiante_fecnacimiento': estudiante_fecnacimiento,
            'estudiante_nee': estudiante_nee,
            'estudiante_nee_proyeccion':estudiante_nee_proyeccion,            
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
            'evaluacion_psicope_predominio_lateralidad': evaluacion_psicope_predominio_lateralidad,
            'evaluacion_psicope_predominio_hemisferio': evaluacion_psicope_predominio_hemisferio,
            'evaluacion_psicope_conducta': evaluacion_psicope_conducta,
            'evaluacion_psicope_intereses': evaluacion_psicope_intereses,
            'evaluacion_psicope_puntaje': evaluacion_psicope_puntaje,
            'evaluacion_psicope_logro': evaluacion_psicope_logro,
            'evaluacion_psicope_estado': evaluacion_psicope_estado,
            'evaluacion_psicope_estado_eva': evaluacion_psicope_estado_eva,
            'evaluacion_psicope_progresos': evaluacion_psicope_progresos,
            'evaluacion_psicope_necapoyo': evaluacion_psicope_necapoyo,            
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
         	  'fono_nombre_evaluador'  : fono_nombre_evaluador  , 
            'psico_nombre_evaluador'  : psico_nombre_evaluador  ,
            'psicope_nombre_evaluador' :psicope_nombre_evaluador,
            'tocup_nombre_evaluador'  : tocup_nombre_evaluador   ,
            'val_nombre_evaluador'  : val_nombre_evaluador   ,
            'vista_edad_edad_fono'    : vista_edad_edad_fono,
            'vista_edad_edad_psico'   : vista_edad_edad_psico,
            'vista_edad_edad_psicope' : vista_edad_edad_psicope,
                
}

    try:
        contexto = registro.copy()
        contexto['fecha_articulacion'] = data.get('fecha_articulacion', '')
        contexto['fecha_ajuste'] = data.get('fecha_ajuste', '')
        contexto['fecha_analisis'] = data.get('fecha_analisis', '')
        contexto['fecha_duracion'] = data.get('fecha_duracion', '')
        print("Contexto final a renderizar:")
        for clave, valor in contexto.items():
          print(f"{clave}: {valor}")
        for k, v in contexto.items():
          if v is None:
            contexto[k] = ""  
        doc.render(contexto)
        carpeta_informes = "/var/www/mi_app_centroenti/static/informes"
        print(registro)
        print(carpeta_informes)
        nombre_docx = f"{nombre_archivo}_{nombre_estudiante}.docx"
        ruta_docx = os.path.join(carpeta_informes, nombre_docx)
        doc.save(ruta_docx)
        print("✅ Documento Word guardado:", ruta_docx)
    
        # Convertir a PDF
        ruta_pdf = ruta_docx.replace(".docx", ".pdf")
        cmd = [
            "libreoffice",
            "--headless",
            "--convert-to", "pdf",
            "--outdir", carpeta_informes,
            ruta_docx
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("Salida LibreOffice:", result.stdout.decode())
        print("Error LibreOffice:", result.stderr.decode())
        print("✅ PDF generado:", ruta_pdf)
    
        # ✅ Ruta pública para frontend
        nombre_pdf = os.path.basename(ruta_pdf)
        ruta_relativa = f"{nombre_pdf}"
        return ruta_relativa
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("❌ Error al generar el informe:", e)
        return None


def recuperar_datos(data):
    print("Ruta /llega a recuperar datos de tablas")
    print("Conexión activa:", g.get('db', None))

    data = request.get_json()
    print(" Datos recibidos:", data)

    establecimiento = data.get('establecimiento')
    codigo = data.get('codigoinforme')
    idestudiante = data.get('id_estudiante')
    semestre = data.get('semestre')  # 'A' o 'B'

    try:
        conn = pymysql.connect(
            **current_app.config["DB_CONFIG"],
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        consulta = """
            SELECT  
                estudiante.*, 
                antecedentes.*, 
                registro.*, 
                curso.*, 
                establecimiento.*, 
                valoracion.*, 
                evaluacion_adir.*, 
                evaluacion_ados.*, 
                evaluacion_fonoaudio.*, 
                evaluacion_psico.*, 
                evaluacion_psicope.*, 
                evaluacion_tocup.*, 
                familia.*, 
                pda.*,

                esp_fono.nombre_especialista    AS fono_nombre_evaluador,
                esp_psico.nombre_especialista   AS psico_nombre_evaluador,
                esp_psicope.nombre_especialista AS psicope_nombre_evaluador,
                esp_toc.nombre_especialista     AS tocup_nombre_evaluador,
                esp_val.nombre_especialista     AS val_nombre_evaluador,

                vista.porcentaje_fono,
                vista.porcentaje_psico,
                vista.porcentaje_psicope,
                vista.porcentaje_tocup,
                vista.porcentaje_familia,
                vista.porcentaje_total,

                vista_b.porcentaje_total_b,
                vista_prom.promedio_total,

                vista_edad.edad_fono,
                vista_edad.edad_psico,
                vista_edad.edad_psicope


            FROM estudiante
            LEFT JOIN antecedentes            ON estudiante.id_estudiante = antecedentes.id_estudiante
            LEFT JOIN registro                ON estudiante.id_estudiante = registro.id_estudiante
            LEFT JOIN curso                   ON registro.id_curso = curso.id_curso
            LEFT JOIN establecimiento         ON registro.id_establecimiento = establecimiento.id_establecimiento
            LEFT JOIN valoracion              ON estudiante.id_estudiante = valoracion.id_estudiante

            LEFT JOIN evaluacion_adir 
                ON estudiante.id_estudiante = evaluacion_adir.id_estudiante
                AND (
                        evaluacion_adir.semestre = %s
                        OR (
                            evaluacion_adir.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_adir e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN evaluacion_ados 
                ON estudiante.id_estudiante = evaluacion_ados.id_estudiante
                AND (
                        evaluacion_ados.semestre = %s
                        OR (
                            evaluacion_ados.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_ados e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN evaluacion_fonoaudio 
                ON estudiante.id_estudiante = evaluacion_fonoaudio.id_estudiante
                AND (
                        evaluacion_fonoaudio.semestre = %s
                        OR (
                            evaluacion_fonoaudio.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_fonoaudio e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN evaluacion_psico 
                ON estudiante.id_estudiante = evaluacion_psico.id_estudiante
                AND (
                        evaluacion_psico.semestre = %s
                        OR (
                            evaluacion_psico.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_psico e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN evaluacion_psicope 
                ON estudiante.id_estudiante = evaluacion_psicope.id_estudiante
                AND (
                        evaluacion_psicope.semestre = %s
                        OR (
                            evaluacion_psicope.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_psicope e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN evaluacion_tocup 
                ON estudiante.id_estudiante = evaluacion_tocup.id_estudiante
                AND (
                        evaluacion_tocup.semestre = %s
                        OR (
                            evaluacion_tocup.semestre = 'A'
                            AND NOT EXISTS (
                                SELECT 1 FROM evaluacion_tocup e2 
                                WHERE e2.id_estudiante = estudiante.id_estudiante
                                AND e2.semestre = %s
                            )
                        )
                    )

            LEFT JOIN familia        ON estudiante.id_estudiante = familia.id_estudiante
            LEFT JOIN pda            ON estudiante.id_estudiante = pda.id_estudiante

            LEFT JOIN especialista AS esp_fono
                ON CAST(esp_fono.rut AS CHAR(20)) = CAST(evaluacion_fonoaudio.rut_evaluador AS CHAR(20))

            LEFT JOIN especialista AS esp_psico
                ON CAST(esp_psico.rut AS CHAR(20)) = CAST(evaluacion_psico.rut_evaluador AS CHAR(20))

            LEFT JOIN especialista AS esp_psicope
                ON CAST(esp_psicope.rut AS CHAR(20)) = CAST(evaluacion_psicope.rut_evaluador AS CHAR(20))

            LEFT JOIN especialista AS esp_toc
                ON CAST(esp_toc.rut AS CHAR(20)) = CAST(evaluacion_tocup.rut_evaluador AS CHAR(20))

            LEFT JOIN especialista AS esp_val
                ON CAST(esp_val.rut AS CHAR(20)) = CAST(valoracion.rut_doctor AS CHAR(20))

            LEFT JOIN vista_porcentaje_total vista          
                ON estudiante.id_estudiante = vista.id_estudiante

            LEFT JOIN vista_porcentaje_total_b vista_b      
                ON estudiante.id_estudiante = vista_b.id_estudiante

            LEFT JOIN vista_porcentaje_total_promedio vista_prom 
                ON estudiante.id_estudiante = vista_prom.id_estudiante

            LEFT JOIN vista_edades_estudiante vista_edad 
                ON vista_edad.id_estudiante = estudiante.id_estudiante

            WHERE estudiante.id_estudiante = %s
            LIMIT 1;
        """

        params = (
            semestre, semestre,  # adir
            semestre, semestre,  # ados
            semestre, semestre,  # fono
            semestre, semestre,  # psico
            semestre, semestre,  # psicope
            semestre, semestre,  # tocup
            idestudiante
        )

        print("Ejecutando con params:", params)
        cursor.execute(consulta, params)
        datos = cursor.fetchall()
        conn.close()

        if datos:

            # Reemplazamos los puntos por _
            datos_limpios = {k.replace('.', '_'): v for k, v in datos[0].items()}

            # ============================================================
            # ������ CÁLCULO DE LA EDAD SEGÚN FECHA DE EVALUACIÓN
            # ============================================================

            from datetime import datetime

            fecnac = datos_limpios.get("fecnacimiento")

            fecha_fono    = datos_limpios.get("fecha_diagnostico")
            fecha_psico   = datos_limpios.get("fecha_evaluacion")
            fecha_psicope = datos_limpios.get("psicope_fecha_evaluacion")

            fecha_eval = None

            if fecha_fono:
                fecha_eval = fecha_fono
            elif fecha_psico:
                fecha_eval = fecha_psico
            elif fecha_psicope:
                fecha_eval = fecha_psicope

            if not fecha_eval:
                fecha_eval = datetime.now().date()

            try:
                fn = datetime.strptime(str(fecnac), "%Y-%m-%d").date()
                fe = datetime.strptime(str(fecha_eval), "%Y-%m-%d").date()

                años = fe.year - fn.year - ((fe.month, fe.day) < (fn.month, fn.day))
                meses = (fe.month - fn.month - (fe.day < fn.day)) % 12

                edad_formato = f"{años} años, {meses} meses"

            except:
                edad_formato = datos_limpios.get("edad", "")

            datos_limpios["edad"] = edad_formato

            print("Edad calculada:", edad_formato)
            print("Datos obtenidos:", datos_limpios)

            return {"status": "ok", "datos": datos_limpios}

        else:
            return {"status": "error", "mensaje": "No existen registros para este estudiante"}

    except Exception as e:
        print("❌ Error:", str(e))
        return {"status": "error", "mensaje": str(e)}

 
def recuperar_datos_profesionales(idestablecimiento):
    print("Ruta /llega  a recuperar datos de profesionales")
    print("Conexión activa:", g.get('db', None))
    data = request.get_json()
    print(data)
    
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        consulta= """
        SELECT e.id_especialista, e.nombre_especialista, e.rut, e.par_especialidad,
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
        consulta = " SELECT e.id_estudiante, a.gestion,    e.nombre_completo,    e.rutdv,    e.fecnacimiento,  e.nacionalidad,  i.id_informe  FROM estudiante e " \
           +"  inner join registro a on a.id_estudiante = e.id_estudiante " \
           +"  inner join establecimiento b on a.id_establecimiento = b.id_establecimiento  " \
           +"  inner join curso c on a.id_curso= c.id_curso  " \
           +"  left join informes_generados i ON i.id_estudiante = e.id_estudiante " \
           +f"  and i.gestion = '{gestion}' and i.semestre = '{semestre}' and i.codigo ='{codigoplantilla}' " \
           +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}' and a.gestion = '{gestion}'"


        print(consulta)
        cursor.execute(consulta)
        estudiantes = cursor.fetchall()         
        conn.close()
        if estudiantes:
            print("estudiantes:",estudiantes)
            return jsonify({"status": "ok", "estudiantes": estudiantes})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401
    except pymysql.MySQLError as e:
        print("❌ Error de base de datos:", e)
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    
    except Exception as e:
        print("❌ Error inesperado:", e)
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
