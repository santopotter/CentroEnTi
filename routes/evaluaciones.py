from flask import Blueprint, render_template, g, request,current_app,  redirect, url_for,  flash ,jsonify
from flask_login import login_required, current_user
import mysql.connector
from pymysql.err import MySQLError
import pymysql
from flask import current_app
from datetime import date

evaluaciones_bp = Blueprint("evaluaciones", __name__)

@evaluaciones_bp.route("/evaluaciones/editarlo_adir/<int:id>")
def editarlo_evaluacion_adir(id):
    conn = g.db
    cursor = conn.cursor()
    print('SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_adir, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.resultado, a.observacion, a.analisis, a.conclusion \nFROM centroenti.estudiante e \nINNER JOIN centroenti.evaluacion_adir a ON e.id_estudiante = a.id_estudiante \nWHERE e.id_estudiante = %s AND a.estado = 1')

    cursor.execute("""SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_adir, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.resultado, a.observacion, a.analisis, a.conclusion 
FROM centroenti.estudiante e 
INNER JOIN centroenti.evaluacion_adir a ON e.id_estudiante = a.id_estudiante 
WHERE e.id_estudiante = %s AND a.estado = 1""", (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_adir.html", adir=datos)

@evaluaciones_bp.route("/evaluaciones/editarlo_ados/<int:id>")
def editarlo_evaluacion_ados(id):
    conn = g.db
    cursor = conn.cursor()
    print('SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_ados, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.resultado, a.observacion, a.analisis, a.conclusion \nFROM centroenti.estudiante e \nINNER JOIN centroenti.evaluacion_ados a ON e.id_estudiante = a.id_estudiante \nWHERE e.id_estudiante = %s AND a.estado = 1')

    cursor.execute("""SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_ados, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.resultado, a.observacion, a.analisis, a.conclusion 
FROM centroenti.estudiante e 
INNER JOIN centroenti.evaluacion_ados a ON e.id_estudiante = a.id_estudiante 
WHERE e.id_estudiante = %s AND a.estado = 1""", (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_ados.html", ados=datos)

@evaluaciones_bp.route("/evaluaciones/editar/<int:id>")
def editarlo_evaluacion_psicope(id):
    conn = g.db
    cursor = conn.cursor()
    print('SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_psicope, a.gestion, a.rut_evaluador, a.fecha_evaluacion, a.fecha_proceso, a.par_reev, a.pspd_eval, a.pspd_tabdea, a.pspd_dea, a.pspd_igc, a.pspd_igl, a.pspd_iige, a.pspd_igm, a.pspd_iprom, a.pspd_criterio, a.pse2023a_fi, a.pse2023a_fe, a.pse2023a_fo, a.pse2023a_pap, a.pse2023a_criterio, a.pse2024b_feb, a.pse2024b_criterio, a.fortalezas, a.debilidades, a.predominio_lateralidad, a.predominio_hemisferio \nFROM centroenti.estudiante e \nINNER JOIN centroenti.evaluacion_psicope a ON e.id_estudiante = a.id_estudiante \nWHERE e.id_estudiante = %s AND a.estado = 1')

    cursor.execute("""SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_psicope, a.gestion, a.rut_evaluador, a.fecha_evaluacion, a.fecha_proceso, a.par_reev, a.pspd_eval, a.pspd_tabdea, a.pspd_dea, a.pspd_igc, a.pspd_igl, a.pspd_iige, a.pspd_igm, a.pspd_iprom, a.pspd_criterio, a.pse2023a_fi, a.pse2023a_fe, a.pse2023a_fo, a.pse2023a_pap, a.pse2023a_criterio, a.pse2024b_feb, a.pse2024b_criterio, a.fortalezas, a.debilidades, a.predominio_lateralidad, a.predominio_hemisferio, a.conducta, a.intereses, a.puntaje, a.logro 
FROM centroenti.estudiante e 
INNER JOIN centroenti.evaluacion_psicope a ON e.id_estudiante = a.id_estudiante 
WHERE e.id_estudiante = %s AND a.estado = 1""", (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_psicopedagogica.html", psicope=datos)

@evaluaciones_bp.route("/evaluaciones/editarlo_psico/<int:id>")
def editarlo_evaluacion_psico(id):
    conn = g.db
    cursor = conn.cursor()
    print('SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_eval_psico, a.rut_evaluador, a.fecha_evaluacion, a.rut_proceso, a.fecha_proceso, a.edad_social, a.edad_cronol, a.reev_v, a.pscl_a, a.pscl_b, a.pscc_a, a.pscc_b, a.pscd_a, a.pscd_b, a.psce_a, a.psce_b, a.cit_punt, a.cit_desc, a.cv_punt, a.cv_desc, a.cv_diag, a.vc_punt, a.vc_desc, a.vc_diag, a.vp_punt, a.vp_desc, a.vp_diag, a.ca_punt, a.ca_desc, a.ca_diag, a.cat, a.rp_punt, a.rp_desc, a.rp_diag, a.cc_punt, a.cc_desc, a.cc_diag, a.an_punt, a.an_per, a.an_desc, a.an_diag, a.mt_punt, a.mt_per, a.mt_desc, a.mt_diag, a.rd_punt, a.rd_per, a.rd_desc, a.rd_diag, a.voc_punt, a.voc_per, a.voc_desc, a.voc_diag, a.bal_punt, a.bal_per, a.bal_desc, a.bal_diag, a.rv_punt, a.rv_per, a.rv_desc, a.rv_diag, a.ir_punt, a.ir_per, a.ir_desc, a.ir_diag, a.bs_punt, a.bs_per, a.bs_desc, a.bs_diag, a.ari_punt, a.ari_per, a.ari_desc, a.ari_diag, a.inf_punt, a.inf_per, a.inf_desc, a.inf_diag, a.hab_con, a.hab_soc, a.hab_pra, a.icapmot_punt, a.icapmot_desc, a.psicotdx, a.evida, a.tt_punt, a.ta_punt, a.ta_comp, a.ot_punt, a.ot_comp, a.az_punt, a.az_comp, a.c_punt, a.c_comp, a.tot_punt, a.tot_comp, a.con_desc, a.con_punt, a.con_comp, a.var_comp, a.var_desc, a.tmta_punt, a.tmta_desc, a.tmta_time, a.tmtd_punt, a.obser_psi, a.tota, a.fortalezas, a.debilidades, a.fuin_pje, a.sugerencia, a.evapsicog, a.puntaje \nFROM centroenti.estudiante e \nINNER JOIN centroenti.evaluacion_psico a ON e.id_estudiante = a.id_estudiante \nWHERE e.id_estudiante = %s AND a.estado = 1')

    cursor.execute("""SELECT e.id_estudiante, e.nombre_completo, e.rutdv, p.id_eval_psico		,
        p.rutdv             ,
        p.gestion           ,
        p.id_estudiante     ,
        p.semestre          ,
        p.rut_evaluador     ,
        p.fecha_evaluacion  ,
        p.rut_proceso       ,
        p.fecha_proceso     ,
        p.edad_social       ,
        p.edad_cronol       ,
        p.reev_w            ,
        p.psd_a             ,
        p.psd_b             ,
        p.pscca_a           ,
        p.pscca_b           ,
        p.psctda_a          ,
        p.psctda_b          ,
        p.pscoc_a           ,
        p.pscoc_b           ,
        p.cit_punt          ,
        p.cit_per           ,
        p.cit_desc          ,
        p.cit_diag          ,
        p.cv_punt           ,
        p.cv_per            ,
        p.cv_desc           ,
        p.cv_diag           ,
        p.ve_punt           ,
        p.ve_per            ,
        p.ve_desc           ,
        p.ve_diag           ,
        p.rf_punt           ,
        p.rf_per            ,
        p.rf_desc           ,
        p.rf_diag           ,
        p.mt_punt           ,
        p.mt_per            ,
        p.mt_desc           ,
        p.mt_diag           ,
        p.vp_punt           ,
        p.vp_per            ,
        p.vp_desc           ,
        p.vp_diag           ,
        p.ca_punt           ,
        p.ca_per            ,
        p.ca_desc           ,
        p.ca_diag           ,
        p.cat               ,
        p.rp_punt           ,
        p.rp_per            ,
        p.rp_desc           ,
        p.rp_diag           ,
        p.cc_punt           ,
        p.cc_per            ,
        p.cc_desc           ,
        p.cc_diag           ,
        p.an_punt           ,
        p.an_per            ,
        p.an_desc           ,
        p.an_diag           ,
        p.mr_punt           ,
        p.mr_per            ,
        p.mr_desc           ,
        p.mr_diag           ,
        p.rd_punt           ,
        p.rd_per            ,
        p.rd_desc           ,
        p.rd_diag           ,
        p.cl_punt           ,
        p.cl_per            ,
        p.cl_desc           ,
        p.cl_diag           ,
        p.voc_punt          ,
        p.voc_per           ,
        p.voc_desc          ,
        p.voc_diag          ,
        p.bal_punt          ,
        p.bal_per           ,
        p.bal_desc          ,
        p.bal_diag          ,
        p.rv_punt           ,
        p.rv_per            ,
        p.rv_desc           ,
        p.rv_diag           ,
        p.ri_punt           ,
        p.ri_per            ,
        p.ri_desc           ,
        p.ri_diag           ,
        p.bs_punt           ,
        p.bs_per            ,
        p.bs_desc           ,
        p.bs_diag           ,
        p.ari_punt          ,
        p.ari_per           ,
        p.ari_desc          ,
        p.ari_diag          ,
        p.inf_punt          ,
        p.inf_per           ,
        p.inf_desc          ,
        p.inf_diag          ,
        p.hab_con           ,
        p.hab_soc           ,
        p.hab_pra           ,
        p.icapmot_punt      ,
        p.icapmot_desc      ,
        p.icapsoc_punt      ,
        p.icapsoc_desc      ,
        p.icapper_punt      ,
        p.icapper_desc      ,
        p.icapdia_punt      ,
        p.icapdia_desc      ,
        p.psicotda          ,
        p.evtda             ,
        p.tr_punt           ,
        p.tr_comp           ,
        p.ta_punt           ,
        p.ta_comp           ,
        p.o_punt            ,
        p.o_desc            ,
        p.o_comp            ,
        p.c_desc            ,
        p.c_punt            ,
        p.c_comp            ,
        p.tot_punt          ,
        p.tot_desc          ,
        p.tot_comp          ,
        p.con_desc          ,
        p.con_punt          ,
        p.con_comp          ,
        p.var_comp          ,
        p.var_desc          ,
        p.var_punt          ,
        p.tmta_desc         ,
        p.tmta_time         ,
        p.tmtb_desc         ,
        p.tmtb_time         ,
        p.obser_psi         ,
        p.tda               ,
        p.fortalezas        ,
        p.debilidades       ,
        p.fun_pie           ,
        p.sugerencia        ,
        p.evapaicog         ,
        p.puntaje           ,
        p.estado            FROM centroenti.estudiante e 
INNER JOIN centroenti.evaluacion_psico p ON e.id_estudiante = p.id_estudiante 
WHERE e.id_estudiante = %s AND p.estado = 1""", (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_psicologica.html", psico=datos)

@evaluaciones_bp.route("/evaluaciones/editarlo_fonoaudio/<int:id>")
def editarlo_evaluacion_fonoaudio(id):
    conn = g.db
    cursor = conn.cursor()
    print("""    SELECT 
    e.nombre_completo,
    e.rutdv,
    f.debilidades,
    f.estado,
    f.fecha_diagnostico,
    f.fecha_proceso,
    f.fortalezas,
    f.gestion,
    f.habla,
    f.id_estudiante,
    f.id_eval_fonoaudio,
    f.idtel1f_infcor,
    f.idtel1f_infpunt,
    f.idtel1fh_infcor,
    f.idtel1fh_infpunt,
    f.idtel1m_infcor,
    f.idtel1m_infpunt,
    f.idtel1p_infcor,
    f.idtel1p_infpunt,
    f.idtel1rc_infpunt,
    f.idtel1rf_infcor,
    f.idtel1rf_infpunt,
    f.idtel1rm_infcor,
    f.idtel1rm_infpunt,
    f.idtel1rp_infcor,
    f.idtel1rp_infpunt,
    f.idtel1s_infcor,
    f.idtel1s_infpunt,
    f.idtel1sa_infcor,
    f.idtel1sa_infpunt,
    f.idtel1sp_infcor,
    f.idtel1sp_infpunt,
    f.idtel1t_infcor,
    f.idtel1t_infpunt,
    f.idtel1tot_infcor,
    f.idtel1tot_infpunt,
    f.idtel1trc_infcor,
    f.idtel2f_infcor,
    f.idtel2f_infpunt,
    f.idtel2fh_infcor,
    f.idtel2fh_infpunt,
    f.idtel2m_infcor,
    f.idtel2m_infpunt,
    f.idtel2p_infcor,
    f.idtel2p_infpunt,
    f.idtel2rc_infpunt,
    f.idtel2rf_infcor,
    f.idtel2rf_infpunt,
    f.idtel2rm_infcor,
    f.idtel2rm_infpunt,
    f.idtel2rp_infcor,
    f.idtel2rp_infpunt,
    f.idtel2s_infcor,
    f.idtel2s_infpunt,
    f.idtel2sa_infcor,
    f.idtel2sa_infpunt,
    f.idtel2sp_infcor,
    f.idtel2sp_infpunt,
    f.idtel2t_infcor,
    f.idtel2t_infpunt,
    f.idtel2tot_infcor,
    f.idtel2tot_infpunt,
    f.idtel2trc_infcor,
    f.nivel_fonetico,
    f.nivel_morfosin,
    f.nivel_pragmatico,
    f.nivel_semantico,
    f.par_eva_pai_comunicacional,
    f.par_idtel,
    f.par_reev,
    f.par_stsge,
    f.par_stsgr,
    f.par_tecal,
    f.par_teprosif,
    f.pefe1ren_infpunt,
    f.pefe1totab_infcor,
    f.pefe1totab_infpunt,
    f.pefe2ren_infpunt,
    f.pefe2totabc_infcor,
    f.pefe2totabc_infpunt,
    f.pefem1arg_infcor,
    f.pefem1arg_infpunt,
    f.pefem1co_infcor,
    f.pefem1co_infpunt,
    f.pefem1com_infcor,
    f.pefem1com_infpunt,
    f.pefem1desc_infcor,
    f.pefem1desc_infpunt,
    f.pefem1n_infcor,
    f.pefem1n_infpunt,
    f.pefem1totb_infcor,
    f.pefem1totb_infpunt,
    f.pefem2co_infcor,
    f.pefem2co_infpunt,
    f.pefem2com_infcor,
    f.pefem2com_infpunt,
    f.pefem2md_infcor,
    f.pefem2md_infpunt,
    f.pefem2totb_infcor,
    f.pefem2totb_infpunt,
    f.pefem2ucs_infcor,
    f.pefem2ucs_infpunt,
    f.pefep2sit_infcor,
    f.pefep2sit_infpunt,
    f.pefep2totc_infcor,
    f.pefep2totc_infpunt,
    f.pefes1aa_infcor,
    f.pefes1aa_infpunt,
    f.pefes1clf_infcor,
    f.pefes1clf_infpunt,
    f.pefes1d_infcor,
    f.pefes1d_infpunt,
    f.pefes1ec_infcor,
    f.pefes1ec_infpunt,
    f.pefes1rtu_infcor,
    f.pefes1rtu_infpunt,
    f.pefes1sa_infcor,
    f.pefes1sa_infpunt,
    f.pefes1sv_infcor,
    f.pefes1sv_infpunt,
    f.pefes1tota_infcor,
    f.pefes1tota_infpunt,
    f.pefes2ec_infcor,
    f.pefes2ec_infpunt,
    f.pefes2lf_infcor,
    f.pefes2lf_infpunt,
    f.pefes2mv_infcor,
    f.pefes2mv_infpunt,
    f.pefes2sa_infcor,
    f.pefes2sa_infpunt,
    f.pefes2tota_infcor,
    f.pefes2tota_infpunt,
    f.predia_infcor,
    f.predia_infpunt,
    f.predicl1_infcor,
    f.predicl1_infpunt,
    f.predicl2_infcor,
    f.predicl2_infpunt,
    f.predicntotn,
    f.predicrc,
    f.predicre,
    f.predicrelc,
    f.predicrelt,
    f.predictd,
    f.predicte,
    f.predictem,
    f.predictipm,
    f.predictm,
    f.predide_infcor,
    f.predide_infpunt,
    f.predifapp,
    f.predifcs,
    f.predife,
    f.predifm,
    f.predifom,
    f.predifpm,
    f.predifpp,
    f.prediinf_infcor,
    f.prediinf_infpunt,
    f.predin_infcor,
    f.predin_infpunt,
    f.predincoms,
    f.predinepc,
    f.predinfin,
    f.predinnacc,
    f.predinnobs,
    f.predinprep,
    f.predinres,
    f.prediptot_infcor,
    f.prediptot_infpunt,
    f.predis_infcor,
    f.predis_infpunt,
    f.predisitotc_infcor,
    f.predisitotc_infpunt,
    f.preditota_infcor,
    f.preditota_infpunt,
    f.preditotf_infcor,
    f.preditotf_infpunt,
    f.puntaje,
    f.rut_evaluador,
    f.rutdv,
    f.semestre,
    f.stsge_infde,
    f.stsge_infper,
    f.stsge_infpunt,
    f.stsge_infren,
    f.stsgr_infde,
    f.stsgr_infper,
    f.stsgr_infpunt,
    f.stsgr_infren,
    f.sugerencias,
    f.tecal_global_infde,
    f.tecal_global_infpunt,
    f.tecal_global_infren,
    f.tecal_morf_infde,
    f.tecal_morf_infpunt,
    f.tecal_morf_infren,
    f.tecal_sint_infde,
    f.tecal_sint_infpunt,
    f.tecal_sint_infren,
    f.tecal_voc_infde,
    f.tecal_voc_infpunt,
    f.tecal_voc_infren,
    f.teprosif_infde,
    f.teprosif_infpun,
    f.teprosif_infren,
    f.tipoevaluacion
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_fonoaudio f ON e.id_estudiante = f.id_estudiante
WHERE e.id_estudiante = %s AND f.estado = 1; """ % (repr(id)))

    
    cursor.execute("""  
  SELECT 
    e.nombre_completo,
    e.rutdv,
    f.*
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_fonoaudio f ON e.id_estudiante = f.id_estudiante
WHERE e.id_estudiante = %s AND f.estado = 1; """, (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_fonoaudiologica.html", fonoaudio=datos)

@evaluaciones_bp.route("/evaluaciones/editarlo_tocup/<int:id>")
def editarlo_evaluacion_tocup(id):
    conn = g.db
    cursor = conn.cursor()
    print('SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_eval_tocup, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.par_reev, a.fortalezas, a.debilidades, a.par_eva_pai_psicomotor, a.puntaje \nFROM centroenti.estudiante e \nINNER JOIN centroenti.evaluacion_tocup a ON e.id_estudiante = a.id_estudiante \nWHERE e.id_estudiante = %s AND a.estado = 1')

    cursor.execute("""SELECT e.id_estudiante, e.nombre_completo, e.rutdv, a.id_eval_tocup, a.gestion, a.semestre, a.rut_evaluador, a.fecha_evaluacion, a.par_reev, a.fortalezas, a.debilidades, a.par_eva_pai_psicomotor, a.puntaje 
FROM centroenti.estudiante e 
INNER JOIN centroenti.evaluacion_tocup a ON e.id_estudiante = a.id_estudiante 
WHERE e.id_estudiante = %s AND a.estado = 1""", (id,))
    datos = cursor.fetchone()

    if datos:
        print("Resultado de la consulta:", datos)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_terapiaocupacional.html", tocup=datos)
@evaluaciones_bp.route("/fonoaudio/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_eval(id):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("evaluaciones.fonoaudio"))
    cursor = g.db.cursor()
    if request.method == "POST":
        rut_diag = request.form["rut_diagnostico"]
        fecha_diag = request.form["fecha_diagnostico"]
        rut_proc = request.form["rut_proceso"]
        fecha_proc = request.form["fecha_proceso"]
        cursor.execute("UPDATE evaluacion_fonoaudio SET rut_diagnostico=%s, fecha_diagnostico=%s, rut_proceso=%s, fecha_proceso=%s WHERE id=%s",
                       (rut_diag, fecha_diag, rut_proc, fecha_proc, id))
        g.db.commit()
        cursor.close()
        return redirect(url_for("evaluaciones.fonoaudio"))
    cursor.execute("SELECT id, rut_diagnostico, fecha_diagnostico, rut_proceso, fecha_proceso FROM evaluacion_fonoaudio WHERE id=%s", (id,))
    ev = cursor.fetchone()
    cursor.close()
    return render_template("editar_eval_fonoaudio.html", ev=ev)

@evaluaciones_bp.route("/fonoaudio/eliminar/<int:id>")
@login_required
def eliminar_eval(id):
    if not current_user.es_admin():
        flash("Acceso denegado")
        return redirect(url_for("evaluaciones.fonoaudio"))
    cursor = g.db.cursor()
    cursor.execute("DELETE FROM evaluacion_fonoaudio WHERE id=%s", (id,))
    g.db.commit()
    cursor.close()
    return redirect(url_for("evaluaciones.fonoaudio"))

@evaluaciones_bp.route("/listado_eval_adir", methods=["POST"])
def listado_eval_adir():
    print("Ruta /prueba  llega a ruta listado_eval_ados")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        ados = cursor.fetchall()
        conn.close()
  
        if ados:
            print("ados:",ados)
            return jsonify({"status": "ok", "ados": ados})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

@evaluaciones_bp.route("/listado_eval_ados", methods=["POST"])
def listado_eval_ados():
    print("Ruta /prueba  llega a ruta listado_eval_ados")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_ados f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        ados = cursor.fetchall()
        conn.close()
  
        if ados:
            print("ados:",ados)
            return jsonify({"status": "ok", "ados": ados})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/listado_eval", methods=["POST"])
def listado_eval():
    print("Ruta /prueba  llega a ruta listado_eval_adir")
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
    

@evaluaciones_bp.route("/listado_eval_psicologicos", methods=["POST"])
def listado_eval_psicologicos():
    print("Ruta /prueba  llega a ruta listado_eval_psicologicos")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        psico = cursor.fetchall()
        conn.close()
  
        if psico:
            print("psico:",psico)
            return jsonify({"status": "ok", "psico": psico})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    

@evaluaciones_bp.route("/listado_eval_fonoaudio", methods=["POST"])
def listado_eval_fonoaudio():
    print("Ruta /prueba  llega a ruta listado_eval_fonoaudio")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        fonoaudio = cursor.fetchall()
        conn.close()
  
        if fonoaudio:
            print("fonoaudio:",fonoaudio)
            return jsonify({"status": "ok", "fonoaudio": fonoaudio})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    


@evaluaciones_bp.route("/listado_eval_terapiaocu", methods=["POST"])
def listado_eval_terapiaocu():
    print("Ruta /prueba  llega a ruta listado_eval_terapiaocu")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        terapiaocu = cursor.fetchall()
        conn.close()
  
        if terapiaocu:
            print("terapiaocu:",terapiaocu)
            return jsonify({"status": "ok", "terapiaocu": terapiaocu})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500
    
@evaluaciones_bp.route("/listado_eval_psicopeda", methods=["POST"])
def listado_eval_psicopeda():
    print("Ruta /prueba  llega a ruta listado_eval_psicopeda")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        psicopeda = cursor.fetchall()
        conn.close()
  
        if psicopeda:
            print("psicopeda:",psicopeda)
            return jsonify({"status": "ok", "psicopeda": psicopeda})
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/listado_eval_transdici", methods=["POST"])
def listado_eval_transdici():
    print("Ruta /prueba  llega a ruta listado_eval_transdici")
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
        consulta="SELECT f.gestion, f.semestre, e.nombre_completo, f.rutdv, f.rut_evaluador,f.fecha_evaluacion, f.resultado," \
        +"  f.observacion, f.analisis, f.conclusion FROM estudiante e " \
        +"  inner join registro a on a.id_estudiante = e.rut" \
        +"  inner join establecimiento b on a.id_establecimiento =b.id_establecimiento" \
        +"  inner join curso c on a.id_curso= c.id_curso " \
        +"  inner join evaluacion_adir f on e.rutdv = f.rutdv" \
        +f"  where a.id_establecimiento='{establecimiento}' and c.sigla='{curso}'"
        print(consulta)
        cursor.execute(consulta)
        transdici = cursor.fetchall()
        conn.close()
  
        if transdici:
            print("transdici:",transdici)
            return jsonify({"status": "ok", "transdici": transdici
                            })
        else:
            return jsonify({"status": "error", "mensaje": "No existe datos"}), 401

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/evaluaciones/ver_adir/<int:id>")
def ver_adir(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     SELECT 
    e.nombre_completo,
    a.gestion,
    a.semestre,
    a.rut_evaluador,
    a.fecha_evaluacion,
    a.resultado,
    a.observacion,
    a.analisis,
    a.conclusion,
    a.estado_eva,
    a.corte_int,
    a.algor_int,
    a.corte_com,
    a.algor_com,
    a.corte_con,
    a.algor_con,
    a.corte_alt,
    a.algor_alt
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_adir a ON e.id_estudiante = a.id_estudiante
WHERE e.id_estudiante = %s AND a.estado = 1
 """ % (repr(id)))

    cursor.execute("""  
    SELECT 
    e.nombre_completo,
    a.gestion,
    a.semestre,
    a.rut_evaluador,
    a.fecha_evaluacion,
    a.resultado,
    a.observacion,
    a.analisis,
    a.conclusion,
    a.estado_eva,
    a.corte_int,
    a.algor_int,
    a.corte_com,
    a.algor_com,
    a.corte_con,
    a.algor_con,
    a.corte_alt,
    a.algor_alt
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_adir a ON e.id_estudiante = a.id_estudiante
WHERE e.id_estudiante = %s AND a.estado = 1
 """, (id,))
    adir = cursor.fetchone()
    
    if adir:
        print("Resultado de la consulta:", adir)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/ver_adir.html", adir=adir)

@evaluaciones_bp.route("/evaluaciones/ver_ados/<int:id>")
def ver_ados(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     SELECT 
    e.nombre_completo,
    a.gestion,
    a.semestre,
    a.rut_evaluador,
    a.fecha_evaluacion,
    a.resultado,
    a.observacion,
    a.analisis,
    a.conclusion,
    a.afesoc_com,
    a.afecsoc_inter,
    a.compor_res,
    a.punt_glob,
    a.edad_crono

FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_ados a ON e.id_estudiante = a.id_estudiante
WHERE e.id_estudiante = %s AND a.estado = 1
 """ % (repr(id)))

    cursor.execute("""  
        SELECT 
    e.nombre_completo,
    a.gestion,
    a.semestre,
    a.rut_evaluador,
    a.fecha_evaluacion,
    a.resultado,
    a.observacion,
    a.analisis,
    a.conclusion,
    a.afesoc_com,
    a.afecsoc_inter,
    a.compor_res,
    a.punt_glob,
    a.edad_crono
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_ados a ON e.id_estudiante = a.id_estudiante
WHERE e.id_estudiante = %s AND a.estado = 1
 """, (id,))
    ados = cursor.fetchone()
    
    if ados:
        print("Resultado de la consulta:", ados)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/ver_ados.html", ados=ados)

@evaluaciones_bp.route("/evaluaciones/ver_tocup/<int:id>")
def ver_tocup(id):
    conn = g.db
    cursor = conn.cursor()

    sql = """
        SELECT 
            e.id_estudiante,
            e.nombre_completo,
            e.rutdv,
            a.id_eval_tocup,
            a.gestion,
            a.semestre,
            a.rut_evaluador,
            a.fecha_evaluacion,
            a.par_reev,
            a.fortalezas,
            a.debilidades,
            a.par_eva_pai_psicomotor,
            a.puntaje
        FROM centroenti.estudiante e
        INNER JOIN centroenti.evaluacion_tocup a ON e.id_estudiante = a.id_estudiante
        WHERE e.id_estudiante = %s AND a.estado = 1;
    """

    print("������ Consulta:", sql)
    print("������ Parámetro ID:", id)

    try:
        cursor.execute(sql, (id,))
        tocup = cursor.fetchone()
    except Exception as e:
        print("❌ ERROR al ejecutar cursor.execute():", e)
        return "Error en consulta SQL", 500

    if tocup:
        print("✅ Resultado:", tocup)
    else:
        print("⚠️ No se encontró estudiante")

    return render_template("content/evaluaciones/ver_terapiaocupacional.html", tocup=tocup)

@evaluaciones_bp.route("/evaluaciones/ver_psicologico/<int:id>")
def ver_psicologico(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     SELECT 
        p.id_eval_psico		,
        p.rutdv             ,
        p.gestion           ,
        p.id_estudiante     ,
        p.semestre          ,
        p.rut_evaluador     ,
        p.fecha_evaluacion  ,
        p.rut_proceso       ,
        p.fecha_proceso     ,
        p.edad_social       ,
        p.edad_cronol       ,
        p.reev_w            ,
        p.psd_a             ,
        p.psd_b             ,
        p.pscca_a           ,
        p.pscca_b           ,
        p.psctda_a          ,
        p.psctda_b          ,
        p.pscoc_a           ,
        p.pscoc_b           ,
        p.cit_punt          ,
        p.cit_per           ,
        p.cit_desc          ,
        p.cit_diag          ,
        p.cv_punt           ,
        p.cv_per            ,
        p.cv_desc           ,
        p.cv_diag           ,
        p.ve_punt           ,
        p.ve_per            ,
        p.ve_desc           ,
        p.ve_diag           ,
        p.rf_punt           ,
        p.rf_per            ,
        p.rf_desc           ,
        p.rf_diag           ,
        p.mt_punt           ,
        p.mt_per            ,
        p.mt_desc           ,
        p.mt_diag           ,
        p.vp_punt           ,
        p.vp_per            ,
        p.vp_desc           ,
        p.vp_diag           ,
        p.ca_punt           ,
        p.ca_per            ,
        p.ca_desc           ,
        p.ca_diag           ,
        p.cat               ,
        p.rp_punt           ,
        p.rp_per            ,
        p.rp_desc           ,
        p.rp_diag           ,
        p.cc_punt           ,
        p.cc_per            ,
        p.cc_desc           ,
        p.cc_diag           ,
        p.an_punt           ,
        p.an_per            ,
        p.an_desc           ,
        p.an_diag           ,
        p.mr_punt           ,
        p.mr_per            ,
        p.mr_desc           ,
        p.mr_diag           ,
        p.rd_punt           ,
        p.rd_per            ,
        p.rd_desc           ,
        p.rd_diag           ,
        p.cl_punt           ,
        p.cl_per            ,
        p.cl_desc           ,
        p.cl_diag           ,
        p.voc_punt          ,
        p.voc_per           ,
        p.voc_desc          ,
        p.voc_diag          ,
        p.bal_punt          ,
        p.bal_per           ,
        p.bal_desc          ,
        p.bal_diag          ,
        p.rv_punt           ,
        p.rv_per            ,
        p.rv_desc           ,
        p.rv_diag           ,
        p.ri_punt           ,
        p.ri_per            ,
        p.ri_desc           ,
        p.ri_diag           ,
        p.bs_punt           ,
        p.bs_per            ,
        p.bs_desc           ,
        p.bs_diag           ,
        p.ari_punt          ,
        p.ari_per           ,
        p.ari_desc          ,
        p.ari_diag          ,
        p.inf_punt          ,
        p.inf_per           ,
        p.inf_desc          ,
        p.inf_diag          ,
        p.hab_con           ,
        p.hab_soc           ,
        p.hab_pra           ,
        p.icapmot_punt      ,
        p.icapmot_desc      ,
        p.icapsoc_punt      ,
        p.icapsoc_desc      ,
        p.icapper_punt      ,
        p.icapper_desc      ,
        p.icapdia_punt      ,
        p.icapdia_desc      ,
        p.psicotda          ,
        p.evtda             ,
        p.tr_punt           ,
        p.tr_comp           ,
        p.ta_punt           ,
        p.ta_comp           ,
        p.o_punt            ,
        p.o_desc            ,
        p.o_comp            ,
        p.c_desc            ,
        p.c_punt            ,
        p.c_comp            ,
        p.tot_punt          ,
        p.tot_desc          ,
        p.tot_comp          ,
        p.con_desc          ,
        p.con_punt          ,
        p.con_comp          ,
        p.var_comp          ,
        p.var_desc          ,
        p.var_punt          ,
        p.tmta_desc         ,
        p.tmta_time         ,
        p.tmtb_desc         ,
        p.tmtb_time         ,
        p.obser_psi         ,
        p.tda               ,
        p.fortalezas        ,
        p.debilidades       ,
        p.fun_pie           ,
        p.sugerencia        ,
        p.evapaicog         ,
        p.puntaje           ,
        p.estado            
FROM centroenti.estudiante e
          
INNER JOIN centroenti.evaluacion_psico p ON e.id_estudiante = p.id_estudiante
WHERE e.id_estudiante = %s AND p.estado = 1;
 """ % (repr(id)))

    cursor.execute("""  
      SELECT 
    e.nombre_completo,
    e.rutdv,
    t.*
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_psico t ON e.id_estudiante = t.id_estudiante
WHERE e.id_estudiante = %s AND t.estado = 1 """, (id,))
    psico = cursor.fetchone()

    if psico:
        print("Resultado de la consulta:", psico)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/ver_psicologica.html", psico=psico)

@evaluaciones_bp.route("/evaluaciones/ver_fonoaudio/<int:id>")
def ver_fonoaudio(id):
    conn = g.db
    cursor = conn.cursor()
    print("""    SELECT 
    e.nombre_completo,
    e.rutdv,
    f.*
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_fonoaudio f ON e.id_estudiante = f.id_estudiante
WHERE e.id_estudiante = %s AND f.estado = 1; """ % (repr(id)))

    cursor.execute("""  
  SELECT 
    e.nombre_completo,
    e.rutdv,
    f.*
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_fonoaudio f ON e.id_estudiante = f.id_estudiante
WHERE e.id_estudiante = %s AND f.estado = 1; """, (id,))
    fonoaudio = cursor.fetchone()

    if fonoaudio:
        print("Resultado de la consulta:", fonoaudio)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/ver_fonoaudiologica.html", fonoaudio=fonoaudio)

@evaluaciones_bp.route("/evaluaciones/ver_psicopeda/<int:id>")
def ver_psicopeda(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     SELECT 
    e.nombre_completo,
    p.gestion,
    p.rut_evaluador,
    p.fecha_evaluacion,
    p.fecha_proceso,
    p.par_reev,
    p.pspd_eval,
    p.pspd_tabdea,
    p.pspd_dea,
    p.pspd_igc,
    p.pspd_igl,
    p.pspd_iige,
    p.pspd_igm,
    p.pspd_iprom,
    p.pspd_criterio,
    p.pse2023a_fi,
    p.pse2023a_fe,
    p.pse2023a_fo,
    p.pse2023a_pap,
    p.pse2023a_criterio,
    p.pse2024b_feb,
    p.pse2024b_criterio,
    p.fortalezas,
    p.debilidades,
    p.predominio_lateralidad,
    p.predominio_hemisferio
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_psicope p ON e.id_estudiante = p.id_estudiante
WHERE e.id_estudiante = %s AND p.estado = 1 """ % (repr(id)))

    cursor.execute("""  
    SELECT 
    e.nombre_completo,
    e.rutdv,
    f.*
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_psicope f ON e.id_estudiante = f.id_estudiante
WHERE e.id_estudiante = %s AND f.estado = 1; """, (id,))
    psicope = cursor.fetchone()

    if psicope:
        print("Resultado de la consulta:", psicope)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/ver_psicopedagogica.html", psicope=psicope)

@evaluaciones_bp.route("/evaluaciones/editarlo_psicope/<int:id>")
def editarlo_psicope(id):
    conn = g.db
    cursor = conn.cursor()
    print("""     SELECT 
    e.id_estudiante,     
    e.nombre_completo,
    p.*    
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_psicope p ON e.id_estudiante = p.id_estudiante
WHERE e.id_estudiante = %s AND p.estado = 1 """ % (repr(id)))

    cursor.execute("""  
  SELECT 
    e.id_estudiante,                        
    e.nombre_completo,
    p.*             
FROM centroenti.estudiante e
INNER JOIN centroenti.evaluacion_psicope p ON e.id_estudiante = p.id_estudiante
WHERE e.id_estudiante = %s AND p.estado = 1 """, (id,))
    psicope = cursor.fetchone()

    if psicope:
        print("Resultado de la consulta:", psicope)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/editar_psicopedagogica.html", psicope=psicope)








@evaluaciones_bp.route("/evaluaciones/editar_psicope", methods=["POST"])
def editar_psicope():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_psicope")

    data = request.get_json()
    gestion = data['gestion']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    fecha_proceso = data['fecha_proceso']
    par_reev = data['par_reev']
    pspd_eval = data['pspd_eval']
    pspd_tabdea = data['pspd_tabdea']
    pspd_dea = data['pspd_dea']
    discrepancias = data['discrepancias']
    pspd_igc = data['pspd_igc']
    pspd_igl = data['pspd_igl']
    pspd_iige = data['pspd_iige']
    pspd_igm = data['pspd_igm']
    pspd_iprom = data['pspd_iprom']
    pspd_criterio = data['pspd_criterio']
    pse2023a_fi = data['pse2023a_fi']
    pse2023a_fe = data['pse2023a_fe']
    pse2023a_fo = data['pse2023a_fo']
    pse2023a_pap = data['pse2023a_pap']
    pse2023a_criterio = data['pse2023a_criterio']
    pse2024b_feb = data['pse2024b_feb']
    pse2024b_criterio = data['pse2024b_criterio']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    sugerencias = data['sugerencias']
    predominio_lateralidad = data['predominio_lateralidad']
    predominio_hemisferio = data['predominio_hemisferio']
    conducta = data['conducta']
    intereses = data['intereses']
    puntaje = data['puntaje']
    logro = data['logro']    
    id_estudiante = data['id_estudiante']

    print("""
        UPDATE evaluacion_psicope SET
            gestion=%s, rut_evaluador=%s, fecha_evaluacion=%s, fecha_proceso=%s, par_reev=%s,
            pspd_eval=%s, pspd_tabdea=%s, pspd_dea=%s, pspd_igc=%s, pspd_igl=%s, pspd_iige=%s,
            pspd_igm=%s, pspd_iprom=%s, pspd_criterio=%s, pse2023a_fi=%s, pse2023a_fe=%s,
            pse2023a_fo=%s, pse2023a_pap=%s, pse2023a_criterio=%s, pse2024b_feb=%s,
            pse2024b_criterio=%s, fortalezas=%s, debilidades=%s,
            predominio_lateralidad=%s, predominio_hemisferio=%s,
            conducta=%s, intereses=%s, puntaje=%s, logro=%s
        WHERE id_estudiante=%s
    """, (repr(gestion), repr(rut_evaluador), repr(fecha_evaluacion), repr(fecha_proceso), repr(par_reev),
            repr(pspd_eval), repr(pspd_tabdea), repr(pspd_dea), repr(pspd_igc), repr(pspd_igl), repr(pspd_iige),
            repr(pspd_igm), repr(pspd_iprom), repr(pspd_criterio), repr(pse2023a_fi), repr(pse2023a_fe),
            repr(pse2023a_fo), repr(pse2023a_pap), repr(pse2023a_criterio), repr(pse2024b_feb),
            repr(pse2024b_criterio), repr(fortalezas), repr(debilidades),
            repr(predominio_lateralidad), repr(predominio_hemisferio),
            repr(conducta), repr(intereses), repr(puntaje), repr(logro),
            repr(id_estudiante)))


    cursor.execute("""
        UPDATE evaluacion_psicope SET
            gestion=%s, rut_evaluador=%s, fecha_evaluacion=%s, fecha_proceso=%s, par_reev=%s,
            pspd_eval=%s, pspd_tabdea=%s, pspd_dea=%s, discrepancias=%s, pspd_igc=%s, pspd_igl=%s, pspd_iige=%s,
            pspd_igm=%s, pspd_iprom=%s, pspd_criterio=%s, pse2023a_fi=%s, pse2023a_fe=%s,
            pse2023a_fo=%s, pse2023a_pap=%s, pse2023a_criterio=%s, pse2024b_feb=%s,
            pse2024b_criterio=%s, fortalezas=%s, debilidades=%s, sugerencias=%s,
            predominio_lateralidad=%s, predominio_hemisferio=%s,
            conducta=%s, intereses=%s, puntaje=%s, logro=%s
        WHERE id_estudiante=%s
    """, (
        gestion, rut_evaluador, fecha_evaluacion, fecha_proceso, par_reev,
        pspd_eval, pspd_tabdea, pspd_dea, discrepancias, pspd_igc, pspd_igl, pspd_iige,
        pspd_igm, pspd_iprom, pspd_criterio, pse2023a_fi, pse2023a_fe,
        pse2023a_fo, pse2023a_pap, pse2023a_criterio, pse2024b_feb,
        pse2024b_criterio, fortalezas, debilidades, sugerencias,
        predominio_lateralidad, predominio_hemisferio,
        conducta, intereses, puntaje, logro,
        id_estudiante
    ))
    conn.commit()
    return jsonify({"status": "ok", "actualizado": cursor.rowcount > 0})

@evaluaciones_bp.route("/evaluaciones/editar_psico", methods=["POST"])
def editar_evaluacion_psico():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_psico")

    data = request.get_json()
    gestion = data['gestion']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    rut_proceso = data['rut_proceso']
    fecha_proceso = data['fecha_proceso']
    edad_social = data['edad_social']
    edad_cronol = data['edad_cronol']
    reev_w = data['reev_w']
    psd_a = data['psd_a']
    psd_b = data['psd_b']
    pscca_a = data['pscca_a']
    pscca_b = data['pscca_b']
    psctda_a = data['psctda_a']
    psctda_b = data['psctda_b']
    pscoc_a = data['pscoc_a']
    pscoc_b = data['pscoc_b']
    cit_punt = data['cit_punt']
    cit_per = data['cit_per']
    cit_desc = data['cit_desc']
    cit_diag = data['cit_diag']
    cv_punt = data['cv_punt']
    cv_per = data['cv_per']
    cv_desc = data['cv_desc']
    cv_diag = data['cv_diag']
    ve_punt = data['ve_punt']
    ve_per = data['ve_per']
    ve_desc = data['ve_desc']
    ve_diag = data['ve_diag']
    rf_punt = data['rf_punt']
    rf_per = data['rf_per']
    rf_desc = data['rf_desc']
    rf_diag = data['rf_diag']
    mt_punt = data['mt_punt']
    mt_per = data['mt_per']
    mt_desc = data['mt_desc']
    mt_diag = data['mt_diag']
    vp_punt = data['vp_punt']
    vp_per = data['vp_per']
    vp_desc = data['vp_desc']
    vp_diag = data['vp_diag']
    ca_punt = data['ca_punt']
    ca_per = data['ca_per']
    ca_desc = data['ca_desc']
    ca_diag = data['ca_diag']
    cat = data['cat']
    rp_punt = data['rp_punt']
    rp_per = data['rp_per']
    rp_desc = data['rp_desc']
    rp_diag = data['rp_diag']
    cc_punt = data['cc_punt']
    cc_per = data['cc_per']
    cc_desc = data['cc_desc']
    cc_diag = data['cc_diag']
    an_punt = data['an_punt']
    an_per = data['an_per']
    an_desc = data['an_desc']
    an_diag = data['an_diag']
    mr_punt = data['mr_punt']
    mr_per = data['mr_per']
    mr_desc = data['mr_desc']
    mr_diag = data['mr_diag']
    rd_punt = data['rd_punt']
    rd_per = data['rd_per']
    rd_desc = data['rd_desc']
    rd_diag = data['rd_diag']
    cl_punt = data['cl_punt']
    cl_per = data['cl_per']
    cl_desc = data['cl_desc']
    cl_diag = data['cl_diag']
    voc_punt = data['voc_punt']
    voc_per = data['voc_per']
    voc_desc = data['voc_desc']
    voc_diag = data['voc_diag']
    bal_punt = data['bal_punt']
    bal_per = data['bal_per']
    bal_desc = data['bal_desc']
    bal_diag = data['bal_diag']
    rv_punt = data['rv_punt']
    rv_per = data['rv_per']
    rv_desc = data['rv_desc']
    rv_diag = data['rv_diag']
    ri_punt = data['ri_punt']
    ri_per = data['ri_per']
    ri_desc = data['ri_desc']
    ri_diag = data['ri_diag']
    bs_punt = data['bs_punt']
    bs_per = data['bs_per']
    bs_desc = data['bs_desc']
    bs_diag = data['bs_diag']
    ari_punt = data['ari_punt']
    ari_per = data['ari_per']
    ari_desc = data['ari_desc']
    ari_diag = data['ari_diag']
    inf_punt = data['inf_punt']
    inf_per = data['inf_per']
    inf_desc = data['inf_desc']
    inf_diag = data['inf_diag']
    hab_con = data['hab_con']
    hab_soc = data['hab_soc']
    hab_pra = data['hab_pra']
    icapmot_punt = data['icapmot_punt']
    icapmot_desc = data['icapmot_desc']
    icapsoc_punt = data['icapsoc_punt']
    icapsoc_desc = data['icapsoc_desc']
    icapper_punt = data['icapper_punt']
    icapper_desc = data['icapper_desc']
    icapdia_punt = data['icapdia_punt']
    icapdia_desc = data['icapdia_desc']
    psicotda = data['psicotda']
    evtda = data['evtda']
    tr_punt = data['tr_punt']
    tr_comp = data['tr_comp']
    ta_punt = data['ta_punt']
    ta_comp = data['ta_comp']
    o_punt = data['o_punt']
    o_desc = data['o_desc']
    o_comp = data['o_comp']
    c_desc = data['c_desc']
    c_punt = data['c_punt']
    c_comp = data['c_comp']
    tot_punt = data['tot_punt']
    tot_desc = data['tot_desc']
    tot_comp = data['tot_comp']
    con_desc = data['con_desc']
    con_punt = data['con_punt']
    con_comp = data['con_comp']
    var_comp = data['var_comp']
    var_desc = data['var_desc']
    var_punt = data['var_punt']
    tmta_desc = data['tmta_desc']
    tmta_time = data['tmta_time']
    tmtb_desc = data['tmtb_desc']
    tmtb_time = data['tmtb_time']
    obser_psi = data['obser_psi']
    tda = data['tda']
    tipologia = data['tipologia']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    fun_pie = data['fun_pie']
    sugerencia = data['sugerencia']
    evapaicog = data['evapaicog']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']

    print("""
        UPDATE evaluacion_psico SET
            gestion=%s, rut_evaluador=%s, fecha_evaluacion=%s, rut_proceso=%s, fecha_proceso=%s,
            edad_social=%s, edad_cronol=%s, reev_w=%s, psd_a=%s, psd_b=%s, pscca_a=%s, pscca_b=%s,
            psctda_a=%s, psctda_b=%s, pscoc_a=%s, pscoc_b=%s,
            cit_punt=%s, cit_per=%s, cit_desc=%s, cit_diag=%s,
            cv_punt=%s, cv_per=%s, cv_desc=%s, cv_diag=%s,
            ve_punt=%s, ve_per=%s, ve_desc=%s, ve_diag=%s,
            rf_punt =%s, rf_per=%s, rf_desc=%s, rf_diag=%s,
            mt_punt=%s, mt_per=%s, mt_desc=%s, mt_diag=%s,
            vp_punt=%s, vp_per=%s, vp_desc=%s, vp_diag=%s,
            ca_punt=%s, ca_per=%s, ca_desc=%s, ca_diag=%s, cat=%s,
            rp_punt=%s, rp_per=%s, rp_desc=%s, rp_diag=%s,
            cc_punt=%s, cc_per=%s, cc_desc=%s, cc_diag=%s,
            an_punt=%s, an_per=%s, an_desc=%s, an_diag=%s,
            mr_punt=%s, mr_per=%s, mr_desc=%s, mr_diag=%s,
            rd_punt=%s, rd_per=%s, rd_desc=%s, rd_diag=%s,
            cl_punt=%s, cl_per=%s, cl_desc=%s, cl_diag=%s,
            voc_punt=%s, voc_per=%s, voc_desc=%s, voc_diag=%s,
            bal_punt=%s, bal_per=%s, bal_desc=%s, bal_diag=%s,
            rv_punt=%s, rv_per=%s, rv_desc=%s, rv_diag=%s,
            ri_punt=%s, ri_per=%s, ri_desc=%s, ri_diag=%s,
            bs_punt=%s, bs_per=%s, bs_desc=%s, bs_diag=%s,
            ari_punt=%s, ari_per=%s, ari_desc=%s, ari_diag=%s,
            inf_punt=%s, inf_per=%s, inf_desc=%s, inf_diag=%s,
            hab_con=%s, hab_soc=%s, hab_pra=%s,
            icapmot_punt=%s, icapmot_desc=%s,
            icapsoc_punt=%s, icapsoc_desc=%s,
            icapper_punt=%s, icapper_desc=%s,
            icapdia_punt=%s, icapdia_desc=%s,
            psicotda=%s, evtda=%s,
            tr_punt=%s, tr_comp=%s,
            ta_punt=%s, ta_comp=%s,
            o_punt=%s, o_desc=%s, o_comp=%s,
            c_desc=%s, c_punt=%s, c_comp=%s,
            tot_punt=%s, tot_desc=%s, tot_comp=%s,
            con_desc=%s, con_punt=%s, con_comp=%s,
            var_comp=%s, var_desc=%s, var_punt=%s,
            tmta_desc=%s, tmta_time=%s,
            tmtb_desc=%s, tmtb_time=%s,
            obser_psi=%s, tda=%s, tipologia=%s,
            fortalezas=%s, debilidades=%s,
            fun_pie=%s, sugerencia=%s,
            evapaicog=%s, puntaje=%s
        WHERE id_estudiante=%s
    """, (repr(gestion),  repr(rut_evaluador), repr(fecha_evaluacion), repr(rut_proceso), repr(fecha_proceso),
            repr(edad_social), repr(edad_cronol), repr(reev_w),
            repr(psd_a), repr(psd_b), repr(pscca_a), repr(pscca_b),
            repr(psctda_a), repr(psctda_b), repr(pscoc_a), repr(pscoc_b),
            repr(cit_punt), repr(cit_per), repr(cit_desc), repr(cit_diag),
            repr(cv_punt), repr(cv_per), repr(cv_desc), repr(cv_diag),
            repr(ve_punt), repr(ve_per), repr(ve_desc), repr(ve_diag),
            repr(rf_punt), repr(rf_per), repr(rf_desc), repr(rf_diag),
            repr(mt_punt), repr(mt_per), repr(mt_desc), repr(mt_diag),
            repr(vp_punt), repr(vp_per), repr(vp_desc), repr(vp_diag),
            repr(ca_punt), repr(ca_per), repr(ca_desc), repr(ca_diag), repr(cat),
            repr(rp_punt), repr(rp_per), repr(rp_desc), repr(rp_diag),
            repr(cc_punt), repr(cc_per), repr(cc_desc), repr(cc_diag),
            repr(an_punt), repr(an_per), repr(an_desc), repr(an_diag),
            repr(mr_punt), repr(mr_per), repr(mr_desc), repr(mr_diag),
            repr(rd_punt), repr(rd_per), repr(rd_desc), repr(rd_diag),
            repr(cl_punt), repr(cl_per), repr(cl_desc), repr(cl_diag),
            repr(voc_punt), repr(voc_per), repr(voc_desc), repr(voc_diag),
            repr(bal_punt), repr(bal_per), repr(bal_desc), repr(bal_diag),
            repr(rv_punt), repr(rv_per), repr(rv_desc), repr(rv_diag),
            repr(ri_punt), repr(ri_per), repr(ri_desc), repr(ri_diag),
            repr(bs_punt), repr(bs_per), repr(bs_desc), repr(bs_diag),
            repr(ari_punt), repr(ari_per), repr(ari_desc), repr(ari_diag),
            repr(inf_punt), repr(inf_per), repr(inf_desc), repr(inf_diag),
            repr(hab_con), repr(hab_soc), repr(hab_pra),
            repr(icapmot_punt), repr(icapmot_desc),
            repr(icapsoc_punt), repr(icapsoc_desc),
            repr(icapper_punt), repr(icapper_desc),
            repr(icapdia_punt), repr(icapdia_desc),
            repr(psicotda), repr(evtda),
            repr(tr_punt), repr(tr_comp),
            repr(ta_punt), repr(ta_comp),
            repr(o_punt), repr(o_desc), repr(o_comp),
            repr(c_desc), repr(c_punt), repr(c_comp),
            repr(tot_punt), repr(tot_desc), repr(tot_comp),
            repr(con_desc), repr(con_punt), repr(con_comp),
            repr(var_comp), repr(var_desc), repr(var_punt),
            repr(tmta_desc), repr(tmta_time),
            repr(tmtb_desc), repr(tmtb_time),
            repr(obser_psi), repr(tda),
            repr(fortalezas), repr(debilidades),
            repr(fun_pie), repr(sugerencia),
            repr(evapaicog), repr(puntaje),
            repr(id_estudiante))) 
    cursor.execute("""
        UPDATE evaluacion_psico
SET gestion = %s,  rut_evaluador = %s, fecha_evaluacion = %s, rut_proceso = %s, fecha_proceso = %s, edad_social = %s, edad_cronol = %s, reev_w = %s, psd_a = %s, psd_b = %s, pscca_a = %s, pscca_b = %s, psctda_a = %s, psctda_b = %s, pscoc_a = %s, pscoc_b = %s,
cit_punt = %s, cit_per = %s, cit_desc = %s, cit_diag = %s,
cv_punt = %s, cv_per = %s, cv_desc = %s, cv_diag = %s,
ve_punt = %s, ve_per = %s, ve_desc = %s, ve_diag = %s,
rf_punt = %s, rf_per = %s, rf_desc = %s, rf_diag = %s,
mt_punt = %s, mt_per = %s, mt_desc = %s, mt_diag = %s,
vp_punt = %s, vp_per = %s, vp_desc = %s, vp_diag = %s,
ca_punt = %s, ca_per = %s, ca_desc = %s, ca_diag = %s, cat = %s,
rp_punt = %s, rp_per = %s, rp_desc = %s, rp_diag = %s,
cc_punt = %s, cc_per = %s, cc_desc = %s, cc_diag = %s,
an_punt = %s, an_per = %s, an_desc = %s, an_diag = %s,
mr_punt = %s, mr_per = %s, mr_desc = %s, mr_diag = %s,
rd_punt = %s, rd_per = %s, rd_desc = %s, rd_diag = %s,
cl_punt = %s, cl_per = %s, cl_desc = %s, cl_diag = %s,
voc_punt = %s, voc_per = %s, voc_desc = %s, voc_diag = %s,
bal_punt = %s, bal_per = %s, bal_desc = %s, bal_diag = %s,
rv_punt = %s, rv_per = %s, rv_desc = %s, rv_diag = %s,
ri_punt = %s, ri_per = %s, ri_desc = %s, ri_diag = %s,
bs_punt = %s, bs_per = %s, bs_desc = %s, bs_diag = %s,
ari_punt = %s, ari_per = %s, ari_desc = %s, ari_diag = %s,
inf_punt = %s, inf_per = %s, inf_desc = %s, inf_diag = %s,
hab_con = %s, hab_soc = %s, hab_pra = %s,
icapmot_punt = %s, icapmot_desc = %s,
icapsoc_punt = %s, icapsoc_desc = %s,
icapper_punt = %s, icapper_desc = %s,
icapdia_punt = %s, icapdia_desc = %s,
psicotda = %s, evtda = %s,
tr_punt = %s, tr_comp = %s,
ta_punt = %s, ta_comp = %s,
o_punt = %s, o_desc = %s, o_comp = %s,
c_desc = %s, c_punt = %s, c_comp = %s,
tot_punt = %s, tot_desc = %s, tot_comp = %s,
con_desc = %s, con_punt = %s, con_comp = %s,
var_comp = %s, var_desc = %s, var_punt = %s,
tmta_desc = %s, tmta_time = %s,
tmtb_desc = %s, tmtb_time = %s,
obser_psi = %s, tda = %s, tipologia = %s,
fortalezas = %s, debilidades = %s,
fun_pie = %s, sugerencia = %s,
evapaicog = %s, puntaje = %s
WHERE id_estudiante = %s
    """, (gestion, rut_evaluador,fecha_evaluacion,rut_proceso,fecha_proceso,edad_social,edad_cronol,reev_w,psd_a,psd_b,pscca_a,pscca_b,psctda_a,psctda_b,pscoc_a,pscoc_b,cit_punt,cit_per,cit_desc,cit_diag,cv_punt,cv_per,cv_desc,cv_diag,ve_punt,ve_per,ve_desc,ve_diag,rf_punt,rf_per,rf_desc,rf_diag,mt_punt,mt_per,mt_desc,mt_diag,vp_punt,vp_per,vp_desc,vp_diag,ca_punt,ca_per,ca_desc,ca_diag,cat,rp_punt,rp_per,rp_desc,rp_diag,cc_punt,cc_per,cc_desc,cc_diag,an_punt,an_per,an_desc,an_diag,mr_punt,mr_per,mr_desc,mr_diag,rd_punt,rd_per,rd_desc,rd_diag,cl_punt,cl_per,cl_desc,cl_diag,voc_punt,voc_per,voc_desc,voc_diag,bal_punt,bal_per,bal_desc,bal_diag,rv_punt,rv_per,rv_desc,rv_diag,ri_punt,ri_per,ri_desc,ri_diag,bs_punt,bs_per,bs_desc,bs_diag,ari_punt,ari_per,ari_desc,ari_diag,inf_punt,inf_per,inf_desc,inf_diag,hab_con,hab_soc,hab_pra,icapmot_punt,icapmot_desc,icapsoc_punt,icapsoc_desc,icapper_punt,icapper_desc,icapdia_punt,icapdia_desc,psicotda,evtda,tr_punt,tr_comp,ta_punt,ta_comp,o_punt,o_desc,o_comp,c_desc,c_punt,c_comp,tot_punt,tot_desc,tot_comp,con_desc,con_punt,con_comp,var_comp,var_desc,var_punt,tmta_desc,tmta_time,tmtb_desc,tmtb_time,obser_psi,tda,tipologia,fortalezas,debilidades,fun_pie,sugerencia,evapaicog,puntaje, id_estudiante))
    conn.commit()
    return jsonify({"status": "ok", "actualizado": cursor.rowcount > 0})



@evaluaciones_bp.route("/evaluaciones/editar_fono", methods=["POST"])
def editar_evaluacion_fonoaudio():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_fonoaudio")

    data = request.get_json()
    rut_evaluador = data['rut_evaluador']
    gestion = data['gestion']
    fecha_proceso = data['fecha_proceso']
    semestre = data['semestre']
    fecha_diagnostico = data['fecha_diagnostico']
    tipoevaluacion = data['tipoevaluacion']
    par_reev = data['par_reev']
    par_teprosif = data['par_teprosif']
    par_tecal = data['par_tecal']
    par_stsgr = data['par_stsgr']
    par_stsge = data['par_stsge']
    par_idtel = data['par_idtel']
    teprosif_infde = data['teprosif_infde']
    teprosif_infpun = data['teprosif_infpun']
    teprosif_infren = data['teprosif_infren']
    tecal_global_infde = data['tecal_global_infde']
    tecal_global_infpunt = data['tecal_global_infpunt']
    tecal_global_infren = data['tecal_global_infren']
    tecal_voc_infde = data['tecal_voc_infde']
    tecal_voc_infpunt = data['tecal_voc_infpunt']
    tecal_voc_infren = data['tecal_voc_infren']
    tecal_morf_infde = data['tecal_morf_infde']
    tecal_morf_infpunt = data['tecal_morf_infpunt']
    tecal_morf_infren = data['tecal_morf_infren']
    tecal_sint_infde = data['tecal_sint_infde']
    tecal_sint_infpunt = data['tecal_sint_infpunt']
    tecal_sint_infren = data['tecal_sint_infren']
    stsgr_infde = data['stsgr_infde']
    stsgr_infpunt = data['stsgr_infpunt']
    stsgr_infper = data['stsgr_infper']
    stsgr_infren = data['stsgr_infren']
    stsge_infde = data['stsge_infde']
    stsge_infpunt = data['stsge_infpunt']
    stsge_infper = data['stsge_infper']
    stsge_infren = data['stsge_infren']
    idtel1f_infpunt = data['idtel1f_infpunt']
    idtel1f_infcor = data['idtel1f_infcor']
    idtel1m_infpunt = data['idtel1m_infpunt']
    idtel1m_infcor = data['idtel1m_infcor']
    idtel1s_infpunt = data['idtel1s_infpunt']
    idtel1s_infcor = data['idtel1s_infcor']
    idtel1p_infpunt = data['idtel1p_infpunt']
    idtel1p_infcor = data['idtel1p_infcor']
    idtel1t_infpunt = data['idtel1t_infpunt']
    idtel1t_infcor = data['idtel1t_infcor']
    idtel1rp_infpunt = data['idtel1rp_infpunt']
    idtel1rp_infcor = data['idtel1rp_infcor']
    idtel1sp_infpunt = data['idtel1sp_infpunt']
    idtel1sp_infcor = data['idtel1sp_infcor']
    idtel1sa_infpunt = data['idtel1sa_infpunt']
    idtel1sa_infcor = data['idtel1sa_infcor']
    idtel1rf_infpunt = data['idtel1rf_infpunt']
    idtel1rf_infcor = data['idtel1rf_infcor']
    idtel1rm_infpunt = data['idtel1rm_infpunt']
    idtel1rm_infcor = data['idtel1rm_infcor']
    idtel1rc_infpunt = data['idtel1rc_infpunt']
    idtel1trc_infcor = data['idtel1trc_infcor']
    idtel1fh_infpunt = data['idtel1fh_infpunt']
    idtel1fh_infcor = data['idtel1fh_infcor']
    idtel1tot_infpunt = data['idtel1tot_infpunt']
    idtel1tot_infcor = data['idtel1tot_infcor']
    idtel2f_infpunt = data['idtel2f_infpunt']
    idtel2f_infcor = data['idtel2f_infcor']
    idtel2m_infpunt = data['idtel2m_infpunt']
    idtel2m_infcor = data['idtel2m_infcor']
    idtel2s_infpunt = data['idtel2s_infpunt']
    idtel2s_infcor = data['idtel2s_infcor']
    idtel2p_infpunt = data['idtel2p_infpunt']
    idtel2p_infcor = data['idtel2p_infcor']
    idtel2t_infpunt = data['idtel2t_infpunt']
    idtel2t_infcor = data['idtel2t_infcor']
    idtel2rp_infpunt = data['idtel2rp_infpunt']
    idtel2rp_infcor = data['idtel2rp_infcor']
    idtel2sp_infpunt = data['idtel2sp_infpunt']
    idtel2sp_infcor = data['idtel2sp_infcor']
    idtel2sa_infpunt = data['idtel2sa_infpunt']
    idtel2sa_infcor = data['idtel2sa_infcor']
    idtel2rf_infpunt = data['idtel2rf_infpunt']
    idtel2rf_infcor = data['idtel2rf_infcor']
    idtel2rm_infpunt = data['idtel2rm_infpunt']
    idtel2rm_infcor = data['idtel2rm_infcor']
    idtel2rc_infpunt = data['idtel2rc_infpunt']
    idtel2trc_infcor = data['idtel2trc_infcor']
    idtel2fh_infpunt = data['idtel2fh_infpunt']
    idtel2fh_infcor = data['idtel2fh_infcor']
    idtel2tot_infpunt = data['idtel2tot_infpunt']
    idtel2tot_infcor = data['idtel2tot_infcor']
    pefes1ec_infpunt = data['pefes1ec_infpunt']
    pefes1ec_infcor = data['pefes1ec_infcor']
    pefes1rtu_infpunt = data['pefes1rtu_infpunt']
    pefes1rtu_infcor = data['pefes1rtu_infcor']
    pefes1d_infpunt = data['pefes1d_infpunt']
    pefes1d_infcor = data['pefes1d_infcor']
    pefes1sv_infpunt = data['pefes1sv_infpunt']
    pefes1sv_infcor = data['pefes1sv_infcor']
    pefes1aa_infpunt = data['pefes1aa_infpunt']
    pefes1aa_infcor = data['pefes1aa_infcor']
    pefes1sa_infpunt = data['pefes1sa_infpunt']
    pefes1sa_infcor = data['pefes1sa_infcor']
    pefes1clf_infpunt = data['pefes1clf_infpunt']
    pefes1clf_infcor = data['pefes1clf_infcor']
    pefes1tota_infpunt = data['pefes1tota_infpunt']
    pefes1tota_infcor = data['pefes1tota_infcor']
    pefem1co_infpunt = data['pefem1co_infpunt']
    pefem1co_infcor = data['pefem1co_infcor']
    pefem1com_infpunt = data['pefem1com_infpunt']
    pefem1com_infcor = data['pefem1com_infcor']
    pefem1n_infpunt = data['pefem1n_infpunt']
    pefem1n_infcor = data['pefem1n_infcor']
    pefem1desc_infpunt = data['pefem1desc_infpunt']
    pefem1desc_infcor = data['pefem1desc_infcor']
    pefem1arg_infpunt = data['pefem1arg_infpunt']
    pefem1arg_infcor = data['pefem1arg_infcor']
    pefem1totb_infpunt = data['pefem1totb_infpunt']
    pefem1totb_infcor = data['pefem1totb_infcor']
    pefe1totab_infpunt = data['pefe1totab_infpunt']
    pefe1totab_infcor = data['pefe1totab_infcor']
    pefe1ren_infpunt = data['pefe1ren_infpunt']
    pefes2mv_infpunt = data['pefes2mv_infpunt']
    pefes2mv_infcor = data['pefes2mv_infcor']
    pefes2sa_infpunt = data['pefes2sa_infpunt']
    pefes2sa_infcor = data['pefes2sa_infcor']
    pefes2ec_infpunt = data['pefes2ec_infpunt']
    pefes2ec_infcor = data['pefes2ec_infcor']
    pefes2lf_infpunt = data['pefes2lf_infpunt']
    pefes2lf_infcor = data['pefes2lf_infcor']
    pefes2tota_infpunt = data['pefes2tota_infpunt']
    pefes2tota_infcor = data['pefes2tota_infcor']
    pefem2co_infpunt = data['pefem2co_infpunt']
    pefem2co_infcor = data['pefem2co_infcor']
    pefem2ucs_infpunt = data['pefem2ucs_infpunt']
    pefem2ucs_infcor = data['pefem2ucs_infcor']
    pefem2md_infpunt = data['pefem2md_infpunt']
    pefem2md_infcor = data['pefem2md_infcor']
    pefem2com_infpunt = data['pefem2com_infpunt']
    pefem2com_infcor = data['pefem2com_infcor']
    pefem2totb_infpunt = data['pefem2totb_infpunt']
    pefem2totb_infcor = data['pefem2totb_infcor']
    pefep2sit_infpunt = data['pefep2sit_infpunt']
    pefep2sit_infcor = data['pefep2sit_infcor']
    pefep2totc_infpunt = data['pefep2totc_infpunt']
    pefep2totc_infcor = data['pefep2totc_infcor']
    pefe2totabc_infpunt = data['pefe2totabc_infpunt']
    pefe2totabc_infcor = data['pefe2totabc_infcor']
    pefe2ren_infpunt = data['pefe2ren_infpunt']
    predis_infpunt = data['predis_infpunt']
    predis_infcor = data['predis_infcor']
    predicl1_infpunt = data['predicl1_infpunt']
    predicl1_infcor = data['predicl1_infcor']
    predia_infpunt = data['predia_infpunt']
    predia_infcor = data['predia_infcor']
    predicl2_infpunt = data['predicl2_infpunt']
    predicl2_infcor = data['predicl2_infcor']
    prediinf_infpunt = data['prediinf_infpunt']
    prediinf_infcor = data['prediinf_infcor']
    preditota_infpunt = data['preditota_infpunt']
    preditota_infcor = data['preditota_infcor']
    prediptot_infpunt = data['prediptot_infpunt']
    prediptot_infcor = data['prediptot_infcor']
    predide_infpunt = data['predide_infpunt']
    predide_infcor = data['predide_infcor']
    predin_infpunt = data['predin_infpunt']
    predin_infcor = data['predin_infcor']
    preditotf_infpunt = data['preditotf_infpunt']
    preditotf_infcor = data['preditotf_infcor']
    predisitotc_infpunt = data['predisitotc_infpunt']
    predisitotc_infcor = data['predisitotc_infcor']
    predifpp = data['predifpp']
    predife = data['predife']
    predifom = data['predifom']
    predifpm = data['predifpm']
    predifm = data['predifm']
    predifapp = data['predifapp']
    predifcs = data['predifcs']
    predinprep = data['predinprep']
    predinnacc = data['predinnacc']
    predinnobs = data['predinnobs']
    predinres = data['predinres']
    predinepc = data['predinepc']
    predinfin = data['predinfin']
    predincoms = data['predincoms']
    predicte = data['predicte']
    predicre = data['predicre']
    predicrc = data['predicrc']
    predictm = data['predictm']
    predictd = data['predictd']
    predictem = data['predictem']
    predicrelt = data['predicrelt']
    predicrelc = data['predicrelc']
    predictipm = data['predictipm']
    predicntotn = data['predicntotn']
    habla = data['habla']
    nivel_fonetico = data['nivel_fonetico']
    nivel_semantico = data['nivel_semantico']
    nivel_morfosin = data['nivel_morfosin']
    nivel_pragmatico = data['nivel_pragmatico']
    sugerencias = data['sugerencias']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    par_eva_pai_comunicacional = data['par_eva_pai_comunicacional']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']

    cursor.execute("""
UPDATE evaluacion_fonoaudio SET
    rut_evaluador = %s,
    gestion = %s,
    fecha_proceso = %s,
    semestre = %s,
    fecha_diagnostico = %s,
    tipoevaluacion = %s,
    par_reev = %s,
    par_teprosif = %s,
    par_tecal = %s,
    par_stsgr = %s,
    par_stsge = %s,
    par_idtel = %s,
    teprosif_infde = %s,
    teprosif_infpun = %s,
    teprosif_infren = %s,
    tecal_global_infde = %s,
    tecal_global_infpunt = %s,
    tecal_global_infren = %s,
    tecal_voc_infde = %s,
    tecal_voc_infpunt = %s,
    tecal_voc_infren = %s,
    tecal_morf_infde = %s,
    tecal_morf_infpunt = %s,
    tecal_morf_infren = %s,
    tecal_sint_infde = %s,
    tecal_sint_infpunt = %s,
    tecal_sint_infren = %s,
    stsgr_infde = %s,
    stsgr_infpunt = %s,
    stsgr_infper = %s,
    stsgr_infren = %s,
    stsge_infde = %s,
    stsge_infpunt = %s,
    stsge_infper = %s,
    stsge_infren = %s,
    idtel1f_infpunt = %s,
    idtel1f_infcor = %s,
    idtel1m_infpunt = %s,
    idtel1m_infcor = %s,
    idtel1s_infpunt = %s,
    idtel1s_infcor = %s,
    idtel1p_infpunt = %s,
    idtel1p_infcor = %s,
    idtel1t_infpunt = %s,
    idtel1t_infcor = %s,
    idtel1rp_infpunt = %s,
    idtel1rp_infcor = %s,
    idtel1sp_infpunt = %s,
    idtel1sp_infcor = %s,
    idtel1sa_infpunt = %s,
    idtel1sa_infcor = %s,
    idtel1rf_infpunt = %s,
    idtel1rf_infcor = %s,
    idtel1rm_infpunt = %s,
    idtel1rm_infcor = %s,
    idtel1rc_infpunt = %s,
    idtel1trc_infcor = %s,
    idtel1fh_infpunt = %s,
    idtel1fh_infcor = %s,
    idtel1tot_infpunt = %s,
    idtel1tot_infcor = %s,
    idtel2f_infpunt = %s,
    idtel2f_infcor = %s,
    idtel2m_infpunt = %s,
    idtel2m_infcor = %s,
    idtel2s_infpunt = %s,
    idtel2s_infcor = %s,
    idtel2p_infpunt = %s,
    idtel2p_infcor = %s,
    idtel2t_infpunt = %s,
    idtel2t_infcor = %s,
    idtel2rp_infpunt = %s,
    idtel2rp_infcor = %s,
    idtel2sp_infpunt = %s,
    idtel2sp_infcor = %s,
    idtel2sa_infpunt = %s,
    idtel2sa_infcor = %s,
    idtel2rf_infpunt = %s,
    idtel2rf_infcor = %s,
    idtel2rm_infpunt = %s,
    idtel2rm_infcor = %s,
    idtel2rc_infpunt = %s,
    idtel2trc_infcor = %s,
    idtel2fh_infpunt = %s,
    idtel2fh_infcor = %s,
    idtel2tot_infpunt = %s,
    idtel2tot_infcor = %s,
    pefes1ec_infpunt = %s,
    pefes1ec_infcor = %s,
    pefes1rtu_infpunt = %s,
    pefes1rtu_infcor = %s,
    pefes1d_infpunt = %s,
    pefes1d_infcor = %s,
    pefes1sv_infpunt = %s,
    pefes1sv_infcor = %s,
    pefes1aa_infpunt = %s,
    pefes1aa_infcor = %s,
    pefes1sa_infpunt = %s,
    pefes1sa_infcor = %s,
    pefes1clf_infpunt = %s,
    pefes1clf_infcor = %s,
    pefes1tota_infpunt = %s,
    pefes1tota_infcor = %s,
    pefem1co_infpunt = %s,
    pefem1co_infcor = %s,
    pefem1com_infpunt = %s,
    pefem1com_infcor = %s,
    pefem1n_infpunt = %s,
    pefem1n_infcor = %s,
    pefem1desc_infpunt = %s,
    pefem1desc_infcor = %s,
    pefem1arg_infpunt = %s,
    pefem1arg_infcor = %s,
    pefem1totb_infpunt = %s,
    pefem1totb_infcor = %s,
    pefe1totab_infpunt = %s,
    pefe1totab_infcor = %s,
    pefe1ren_infpunt = %s,
    pefes2mv_infpunt = %s,
    pefes2mv_infcor = %s,
    pefes2sa_infpunt = %s,
    pefes2sa_infcor = %s,
    pefes2ec_infpunt = %s,
    pefes2ec_infcor = %s,
    pefes2lf_infpunt = %s,
    pefes2lf_infcor = %s,
    pefes2tota_infpunt = %s,
    pefes2tota_infcor = %s,
    pefem2co_infpunt = %s,
    pefem2co_infcor = %s,
    pefem2ucs_infpunt = %s,
    pefem2ucs_infcor = %s,
    pefem2md_infpunt = %s,
    pefem2md_infcor = %s,
    pefem2com_infpunt = %s,
    pefem2com_infcor = %s,
    pefem2totb_infpunt = %s,
    pefem2totb_infcor = %s,
    pefep2sit_infpunt = %s,
    pefep2sit_infcor = %s,
    pefep2totc_infpunt = %s,
    pefep2totc_infcor = %s,
    pefe2totabc_infpunt = %s,
    pefe2totabc_infcor = %s,
    pefe2ren_infpunt = %s,
    predis_infpunt = %s,
    predis_infcor = %s,
    predicl1_infpunt = %s,
    predicl1_infcor = %s,
    predia_infpunt = %s,
    predia_infcor = %s,
    predicl2_infpunt = %s,
    predicl2_infcor = %s,
    prediinf_infpunt = %s,
    prediinf_infcor = %s,
    preditota_infpunt = %s,
    preditota_infcor = %s,
    prediptot_infpunt = %s,
    prediptot_infcor = %s,
    predide_infpunt = %s,
    predide_infcor = %s,
    predin_infpunt = %s,
    predin_infcor = %s,
    preditotf_infpunt = %s,
    preditotf_infcor = %s,
    predisitotc_infpunt = %s,
    predisitotc_infcor = %s,
    predifpp = %s,
    predife = %s,
    predifom = %s,
    predifpm = %s,
    predifm = %s,
    predifapp = %s,
    predifcs = %s,
    predinprep = %s,
    predinnacc = %s,
    predinnobs = %s,
    predinres = %s,
    predinepc = %s,
    predinfin = %s,
    predincoms = %s,
    predicte = %s,
    predicre = %s,
    predicrc = %s,
    predictm = %s,
    predictd = %s,
    predictem = %s,
    predicrelt = %s,
    predicrelc = %s,
    predictipm = %s,
    predicntotn = %s,
    habla = %s,
    nivel_fonetico = %s,
    nivel_semantico = %s,
    nivel_morfosin = %s,
    nivel_pragmatico = %s,
    sugerencias = %s,
    fortalezas = %s,
    debilidades = %s,
    par_eva_pai_comunicacional = %s,
    puntaje = %s
WHERE id_estudiante = %s
    """, (rut_evaluador, gestion, fecha_proceso, semestre, fecha_diagnostico, tipoevaluacion, par_reev, par_teprosif, par_tecal, par_stsgr, par_stsge, par_idtel, teprosif_infde, teprosif_infpun, teprosif_infren, tecal_global_infde, tecal_global_infpunt, tecal_global_infren, tecal_voc_infde, tecal_voc_infpunt, tecal_voc_infren, tecal_morf_infde, tecal_morf_infpunt, tecal_morf_infren, tecal_sint_infde, tecal_sint_infpunt, tecal_sint_infren, stsgr_infde, stsgr_infpunt, stsgr_infper, stsgr_infren, stsge_infde, stsge_infpunt, stsge_infper, stsge_infren, idtel1f_infpunt, idtel1f_infcor, idtel1m_infpunt, idtel1m_infcor, idtel1s_infpunt, idtel1s_infcor, idtel1p_infpunt, idtel1p_infcor, idtel1t_infpunt, idtel1t_infcor, idtel1rp_infpunt, idtel1rp_infcor, idtel1sp_infpunt, idtel1sp_infcor, idtel1sa_infpunt, idtel1sa_infcor, idtel1rf_infpunt, idtel1rf_infcor, idtel1rm_infpunt, idtel1rm_infcor, idtel1rc_infpunt, idtel1trc_infcor, idtel1fh_infpunt, idtel1fh_infcor, idtel1tot_infpunt, idtel1tot_infcor, idtel2f_infpunt, idtel2f_infcor, idtel2m_infpunt, idtel2m_infcor, idtel2s_infpunt, idtel2s_infcor, idtel2p_infpunt, idtel2p_infcor, idtel2t_infpunt, idtel2t_infcor, idtel2rp_infpunt, idtel2rp_infcor, idtel2sp_infpunt, idtel2sp_infcor, idtel2sa_infpunt, idtel2sa_infcor, idtel2rf_infpunt, idtel2rf_infcor, idtel2rm_infpunt, idtel2rm_infcor, idtel2rc_infpunt, idtel2trc_infcor, idtel2fh_infpunt, idtel2fh_infcor, idtel2tot_infpunt, idtel2tot_infcor, pefes1ec_infpunt, pefes1ec_infcor, pefes1rtu_infpunt, pefes1rtu_infcor, pefes1d_infpunt, pefes1d_infcor, pefes1sv_infpunt, pefes1sv_infcor, pefes1aa_infpunt, pefes1aa_infcor, pefes1sa_infpunt, pefes1sa_infcor, pefes1clf_infpunt, pefes1clf_infcor, pefes1tota_infpunt, pefes1tota_infcor, pefem1co_infpunt, pefem1co_infcor, pefem1com_infpunt, pefem1com_infcor, pefem1n_infpunt, pefem1n_infcor, pefem1desc_infpunt, pefem1desc_infcor, pefem1arg_infpunt, pefem1arg_infcor, pefem1totb_infpunt, pefem1totb_infcor, pefe1totab_infpunt, pefe1totab_infcor, pefe1ren_infpunt, pefes2mv_infpunt, pefes2mv_infcor, pefes2sa_infpunt, pefes2sa_infcor, pefes2ec_infpunt, pefes2ec_infcor, pefes2lf_infpunt, pefes2lf_infcor, pefes2tota_infpunt, pefes2tota_infcor, pefem2co_infpunt, pefem2co_infcor, pefem2ucs_infpunt, pefem2ucs_infcor, pefem2md_infpunt, pefem2md_infcor, pefem2com_infpunt, pefem2com_infcor, pefem2totb_infpunt, pefem2totb_infcor, pefep2sit_infpunt, pefep2sit_infcor, pefep2totc_infpunt, pefep2totc_infcor, pefe2totabc_infpunt, pefe2totabc_infcor, pefe2ren_infpunt, predis_infpunt, predis_infcor, predicl1_infpunt, predicl1_infcor, predia_infpunt, predia_infcor, predicl2_infpunt, predicl2_infcor, prediinf_infpunt, prediinf_infcor, preditota_infpunt, preditota_infcor, prediptot_infpunt, prediptot_infcor, predide_infpunt, predide_infcor, predin_infpunt, predin_infcor, preditotf_infpunt, preditotf_infcor, predisitotc_infpunt, predisitotc_infcor, predifpp, predife, predifom, predifpm, predifm, predifapp, predifcs, predinprep, predinnacc, predinnobs, predinres, predinepc, predinfin, predincoms, predicte, predicre, predicrc, predictm, predictd, predictem, predicrelt, predicrelc, predictipm, predicntotn, habla, nivel_fonetico, nivel_semantico, nivel_morfosin, nivel_pragmatico, sugerencias, fortalezas, debilidades, par_eva_pai_comunicacional, puntaje, id_estudiante))
    conn.commit()
    return jsonify({"status": "ok", "actualizado": cursor.rowcount > 0})

@evaluaciones_bp.route("/evaluaciones/editar_tocup", methods=["POST"])
def editar_tocup():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_tocup")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    par_reev = data['par_reev']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    par_eva_pai_psicomotor = data['par_eva_pai_psicomotor']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']

    cursor.execute("""
        UPDATE evaluacion_tocup SET
            gestion=%s, semestre=%s, rut_evaluador=%s, fecha_evaluacion=%s,
            par_reev=%s, fortalezas=%s, debilidades=%s,
            par_eva_pai_psicomotor=%s, puntaje=%s
        WHERE id_estudiante=%s
    """, (
        gestion, semestre, rut_evaluador, fecha_evaluacion,
        par_reev, fortalezas, debilidades,
        par_eva_pai_psicomotor, puntaje,
        id_estudiante
    ))
    conn.commit()
    return jsonify({"status": "ok", "actualizado": cursor.rowcount > 0})

@evaluaciones_bp.route("/evaluaciones/editar_ados", methods=["POST"])
def editar_ados():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_ados")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    resultado = data['resultado']
    observacion = data['observacion']
    analisis = data['analisis']
    conclusion = data['conclusion']
    id_estudiante = data['id_estudiante']

    cursor.execute("""
        UPDATE evaluacion_ados
        SET gestion = %s, semestre = %s, rut_evaluador = %s, fecha_evaluacion = %s,
            resultado = %s, observacion = %s, analisis = %s, conclusion = %s
        WHERE id_estudiante = %s
    """, (gestion, semestre, rut_evaluador, fecha_evaluacion, resultado, observacion, analisis, conclusion, id_estudiante))
    conn.commit()

    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})


@evaluaciones_bp.route("/evaluaciones/editar_adir", methods=["POST"])
def editar_adir():
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    print("Llega a update de la tabla evaluacion_adir")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    resultado = data['resultado']
    observacion = data['observacion']
    analisis = data['analisis']
    conclusion = data['conclusion']
    id_estudiante = data['id_estudiante']

    cursor.execute("""
        UPDATE evaluacion_adir
        SET gestion = %s, semestre = %s, rut_evaluador = %s, fecha_evaluacion = %s,
            resultado = %s, observacion = %s, analisis = %s, conclusion = %s
        WHERE id_estudiante = %s
    """, (gestion, semestre, rut_evaluador, fecha_evaluacion, resultado, observacion, analisis, conclusion, id_estudiante))
    conn.commit()

    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "actualizado": True})
    else:
        return jsonify({"status": "ok", "actualizado": False})

@evaluaciones_bp.route("/evaluaciones/agregar_adir", methods=["POST"])
def insertar_adir():
    conn = g.db
    print("Llega a insert de la tabla evaluacion_adir")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    resultado = data['resultado']
    observacion = data['observacion']
    analisis = data['analisis']
    conclusion = data['conclusion']
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            INSERT INTO evaluacion_adir (
                id_estudiante, rutdv, gestion, semestre, rut_evaluador, fecha_evaluacion,
                resultado, observacion, analisis, conclusion, estado
            ) VALUES (%s,%s, %s, %s, %s, %s, %s, %s, %s, %s, 1)
        """, (id_estudiante,rut,gestion, semestre, rut_evaluador, fecha_evaluacion,
            resultado, observacion, analisis, conclusion))
        conn.commit()

        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/evaluaciones/agregar_ados", methods=["POST"])
def insertar_ados():
    print("Llega a insert de la tabla evaluacion_ados")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    resultado = data['resultado']
    observacion = data['observacion']
    analisis = data['analisis']
    conclusion = data['conclusion']
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)
    
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        print("""
            INSERT INTO evaluacion_ados (
                id_estudiante, rutdv, gestion, semestre, rut_evaluador, fecha_evaluacion,
                resultado, observacion, analisis, conclusion, estado
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1)
        """, (id_estudiante,rut,gestion, semestre, rut_evaluador, fecha_evaluacion,
            resultado, observacion, analisis, conclusion))
        cursor.execute("""
            INSERT INTO evaluacion_ados (
                id_estudiante, rutdv, gestion, semestre, rut_evaluador, fecha_evaluacion,
                resultado, observacion, analisis, conclusion, estado
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1)
        """, (id_estudiante,rut,gestion, semestre, rut_evaluador, fecha_evaluacion,
            resultado, observacion, analisis, conclusion))
        conn.commit()
        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


    
@evaluaciones_bp.route("/evaluaciones/agregar_psicope", methods=["POST"])
def insertar_psicope():
    conn = g.db
    print("Llega a insert de la tabla evaluacion_psicope")

    data = request.get_json()
    gestion = data['gestion']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    fecha_proceso = data['fecha_proceso']
    par_reev = data['par_reev']
    pspd_eval = data['pspd_eval']
    pspd_tabdea = data['pspd_tabdea']
    pspd_dea = data['pspd_dea']
    discrepancias = data['discrepancias']
    pspd_igc = data['pspd_igc']
    pspd_igl = data['pspd_igl']
    pspd_iige = data['pspd_iige']
    pspd_igm = data['pspd_igm']
    pspd_iprom = data['pspd_iprom']
    pspd_criterio = data['pspd_criterio']
    pse2023a_fi = data['pse2023a_fi']
    pse2023a_fe = data['pse2023a_fe']
    pse2023a_fo = data['pse2023a_fo']
    pse2023a_pap = data['pse2023a_pap']
    pse2023a_criterio = data['pse2023a_criterio']
    pse2024b_feb = data['pse2024b_feb']
    pse2024b_criterio = data['pse2024b_criterio']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    sugerencias = data['sugerencias']
    predominio_lateralidad = data['predominio_lateralidad']
    predominio_hemisferio = data['predominio_hemisferio']
    conducta = data['conducta']
    intereses = data['intereses']
    puntaje = data['puntaje']
    logro = data['logro']    
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)
    
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        cursor.execute("""
            INSERT INTO evaluacion_psicope (
                id_estudiante, rutdv, gestion, rut_evaluador, fecha_evaluacion, fecha_proceso, par_reev,
                pspd_eval, pspd_tabdea, pspd_dea, discrepancias, pspd_igc, pspd_igl, pspd_iige,
                pspd_igm, pspd_iprom, pspd_criterio, pse2023a_fi, pse2023a_fe,
                pse2023a_fo, pse2023a_pap, pse2023a_criterio, pse2024b_feb,
                pse2024b_criterio, fortalezas, debilidades, sugerencias,
                predominio_lateralidad, predominio_hemisferio,conducta,intereses,puntaje, logro,  estado
            ) VALUES (%s, %s,%s, %s, %s, %s,%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s,%s, %s, %s, %s, 1)
        """, (
            id_estudiante, rut, gestion, rut_evaluador, fecha_evaluacion, fecha_proceso, par_reev,
            pspd_eval, pspd_tabdea, pspd_dea, discrepancias, pspd_igc, pspd_igl, pspd_iige,
            pspd_igm, pspd_iprom, pspd_criterio, pse2023a_fi, pse2023a_fe,
            pse2023a_fo, pse2023a_pap, pse2023a_criterio, pse2024b_feb,
            pse2024b_criterio, fortalezas, debilidades, sugerencias,
            predominio_lateralidad, predominio_hemisferio, conducta, intereses, puntaje, logro
        ))
        conn.commit()
        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/evaluaciones/agregar_psico", methods=["POST"])
def insertar_psico():
    conn = g.db
    print("Llega a update de la tabla evaluacion_psico")

    data = request.get_json()
    gestion = data['gestion']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    rut_proceso = data['rut_proceso']
    fecha_proceso = data['fecha_proceso']
    edad_social = data['edad_social']
    edad_cronol = data['edad_cronol']
    reev_w = data['reev_w']
    psd_a = data['psd_a']
    psd_b = data['psd_b']
    pscca_a = data['pscca_a']
    pscca_b = data['pscca_b']
    psctda_a = data['psctda_a']
    psctda_b = data['psctda_b']
    pscoc_a = data['pscoc_a']
    pscoc_b = data['pscoc_b']
    cit_punt = data['cit_punt']
    cit_per = data['cit_per']
    cit_desc = data['cit_desc']
    cit_diag = data['cit_diag']
    cv_punt = data['cv_punt']
    cv_per = data['cv_per']
    cv_desc = data['cv_desc']
    cv_diag = data['cv_diag']
    ve_punt = data['ve_punt']
    ve_per = data['ve_per']
    ve_desc = data['ve_desc']
    ve_diag = data['ve_diag']
    rf_punt = data['rf_punt']
    rf_per = data['rf_per']
    rf_desc = data['rf_desc']
    rf_diag = data['rf_diag']
    mt_punt = data['mt_punt']
    mt_per = data['mt_per']
    mt_desc = data['mt_desc']
    mt_diag = data['mt_diag']
    vp_punt = data['vp_punt']
    vp_per = data['vp_per']
    vp_desc = data['vp_desc']
    vp_diag = data['vp_diag']
    ca_punt = data['ca_punt']
    ca_per = data['ca_per']
    ca_desc = data['ca_desc']
    ca_diag = data['ca_diag']
    cat = data['cat']
    rp_punt = data['rp_punt']
    rp_per = data['rp_per']
    rp_desc = data['rp_desc']
    rp_diag = data['rp_diag']
    cc_punt = data['cc_punt']
    cc_per = data['cc_per']
    cc_desc = data['cc_desc']
    cc_diag = data['cc_diag']
    an_punt = data['an_punt']
    an_per = data['an_per']
    an_desc = data['an_desc']
    an_diag = data['an_diag']
    mr_punt = data['mr_punt']
    mr_per = data['mr_per']
    mr_desc = data['mr_desc']
    mr_diag = data['mr_diag']
    rd_punt = data['rd_punt']
    rd_per = data['rd_per']
    rd_desc = data['rd_desc']
    rd_diag = data['rd_diag']
    cl_punt = data['cl_punt']
    cl_per = data['cl_per']
    cl_desc = data['cl_desc']
    cl_diag = data['cl_diag']
    voc_punt = data['voc_punt']
    voc_per = data['voc_per']
    voc_desc = data['voc_desc']
    voc_diag = data['voc_diag']
    bal_punt = data['bal_punt']
    bal_per = data['bal_per']
    bal_desc = data['bal_desc']
    bal_diag = data['bal_diag']
    rv_punt = data['rv_punt']
    rv_per = data['rv_per']
    rv_desc = data['rv_desc']
    rv_diag = data['rv_diag']
    ri_punt = data['ri_punt']
    ri_per = data['ri_per']
    ri_desc = data['ri_desc']
    ri_diag = data['ri_diag']
    bs_punt = data['bs_punt']
    bs_per = data['bs_per']
    bs_desc = data['bs_desc']
    bs_diag = data['bs_diag']
    ari_punt = data['ari_punt']
    ari_per = data['ari_per']
    ari_desc = data['ari_desc']
    ari_diag = data['ari_diag']
    inf_punt = data['inf_punt']
    inf_per = data['inf_per']
    inf_desc = data['inf_desc']
    inf_diag = data['inf_diag']
    hab_con = data['hab_con']
    hab_soc = data['hab_soc']
    hab_pra = data['hab_pra']
    icapmot_punt = data['icapmot_punt']
    icapmot_desc = data['icapmot_desc']
    icapsoc_punt = data['icapsoc_punt']
    icapsoc_desc = data['icapsoc_desc']
    icapper_punt = data['icapper_punt']
    icapper_desc = data['icapper_desc']
    icapdia_punt = data['icapdia_punt']
    icapdia_desc = data['icapdia_desc']
    psicotda = data['psicotda']
    evtda = data['evtda']
    tr_punt = data['tr_punt']
    tr_comp = data['tr_comp']
    ta_punt = data['ta_punt']
    ta_comp = data['ta_comp']
    o_punt = data['o_punt']
    o_desc = data['o_desc']
    o_comp = data['o_comp']
    c_desc = data['c_desc']
    c_punt = data['c_punt']
    c_comp = data['c_comp']
    tot_punt = data['tot_punt']
    tot_desc = data['tot_desc']
    tot_comp = data['tot_comp']
    con_desc = data['con_desc']
    con_punt = data['con_punt']
    con_comp = data['con_comp']
    var_comp = data['var_comp']
    var_desc = data['var_desc']
    var_punt = data['var_punt']
    tmta_desc = data['tmta_desc']
    tmta_time = data['tmta_time']
    tmtb_desc = data['tmtb_desc']
    tmtb_time = data['tmtb_time']
    obser_psi = data['obser_psi']
    tda = data['tda']
    tipologia = data['tipologia']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    fun_pie = data['fun_pie']
    sugerencia = data['sugerencia']
    evapaicog = data['evapaicog']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)
    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
INSERT INTO evaluacion_psico (
    id_estudiante,rutdv, gestion, rut_evaluador, fecha_evaluacion, rut_proceso, fecha_proceso,
    edad_social, edad_cronol, reev_w, psd_a, psd_b, pscca_a, pscca_b,
    psctda_a, psctda_b, pscoc_a, pscoc_b,
    cit_punt, cit_per, cit_desc, cit_diag,
    cv_punt, cv_per, cv_desc, cv_diag,
    ve_punt, ve_per, ve_desc, ve_diag,
    rf_punt, rf_per, rf_desc, rf_diag,
    mt_punt, mt_per, mt_desc, mt_diag,
    vp_punt, vp_per, vp_desc, vp_diag,
    ca_punt, ca_per, ca_desc, ca_diag, cat,
    rp_punt, rp_per, rp_desc, rp_diag,
    cc_punt, cc_per, cc_desc, cc_diag,
    an_punt, an_per, an_desc, an_diag,
    mr_punt, mr_per, mr_desc, mr_diag,
    rd_punt, rd_per, rd_desc, rd_diag,
    cl_punt, cl_per, cl_desc, cl_diag,
    voc_punt, voc_per, voc_desc, voc_diag,
    bal_punt, bal_per, bal_desc, bal_diag,
    rv_punt, rv_per, rv_desc, rv_diag,
    ri_punt, ri_per, ri_desc, ri_diag,
    bs_punt, bs_per, bs_desc, bs_diag,
    ari_punt, ari_per, ari_desc, ari_diag,
    inf_punt, inf_per, inf_desc, inf_diag,
    hab_con, hab_soc, hab_pra,
    icapmot_punt, icapmot_desc,
    icapsoc_punt, icapsoc_desc,
    icapper_punt, icapper_desc,
    icapdia_punt, icapdia_desc,
    psicotda, evtda,
    tr_punt, tr_comp,
    ta_punt, ta_comp,
    o_punt, o_desc, o_comp,
    c_desc, c_punt, c_comp,
    tot_punt, tot_desc, tot_comp,
    con_desc, con_punt, con_comp,
    var_comp, var_desc, var_punt,
    tmta_desc, tmta_time,
    tmtb_desc, tmtb_time,
    obser_psi, tda,
    fortalezas, debilidades,
    fun_pie, sugerencia,
    evapaicog, puntaje, estado
    
) VALUES (
    %s, %s,%s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s, %s,
    %s, %s, %s,
    %s, %s, %s,
    %s, %s, %s,
    %s, %s, %s,
    %s, %s,%s,
    %s, %s,
    %s, %s,
    %s, %s,
    %s, %s, 1

);
            """, (id_estudiante, rut,gestion, rut_evaluador,fecha_evaluacion,rut_proceso,fecha_proceso,edad_social,edad_cronol,reev_w,psd_a,psd_b,pscca_a,pscca_b,psctda_a,psctda_b,pscoc_a,pscoc_b,cit_punt,cit_per,cit_desc,cit_diag,cv_punt,cv_per,cv_desc,cv_diag,ve_punt,ve_per,ve_desc,ve_diag,rf_punt,rf_per,rf_desc,rf_diag,mt_punt,mt_per,mt_desc,mt_diag,vp_punt,vp_per,vp_desc,vp_diag,ca_punt,ca_per,ca_desc,ca_diag,cat,rp_punt,rp_per,rp_desc,rp_diag,cc_punt,cc_per,cc_desc,cc_diag,an_punt,an_per,an_desc,an_diag,mr_punt,mr_per,mr_desc,mr_diag,rd_punt,rd_per,rd_desc,rd_diag,cl_punt,cl_per,cl_desc,cl_diag,voc_punt,voc_per,voc_desc,voc_diag,bal_punt,bal_per,bal_desc,bal_diag,rv_punt,rv_per,rv_desc,rv_diag,ri_punt,ri_per,ri_desc,ri_diag,bs_punt,bs_per,bs_desc,bs_diag,ari_punt,ari_per,ari_desc,ari_diag,inf_punt,inf_per,inf_desc,inf_diag,hab_con,hab_soc,hab_pra,icapmot_punt,icapmot_desc,icapsoc_punt,icapsoc_desc,icapper_punt,icapper_desc,icapdia_punt,icapdia_desc,psicotda,evtda,tr_punt,tr_comp,ta_punt,ta_comp,o_punt,o_desc,o_comp,c_desc,c_punt,c_comp,tot_punt,tot_desc,tot_comp,con_desc,con_punt,con_comp,var_comp,var_desc,var_punt,tmta_desc,tmta_time,tmtb_desc,tmtb_time,obser_psi,tda,tipologia,fortalezas,debilidades,fun_pie,sugerencia,evapaicog,puntaje))
        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500


@evaluaciones_bp.route("/evaluaciones/agregar_fono", methods=["POST"])
def insertar_fonoaudio():
    conn = g.db
    print("Llega a update de la tabla evaluacion_fonoaudio")

    data = request.get_json()
    id_estudiante = data["id_estudiante"]
    rut_evaluador = data['rut_evaluador']
    gestion = data['gestion']
    fecha_proceso = data['fecha_proceso']
    semestre = data['semestre']
    fecha_diagnostico = data['fecha_diagnostico']
    tipoevaluacion = data['tipoevaluacion']
    par_reev = data['par_reev']
    par_teprosif = data['par_teprosif']
    par_tecal = data['par_tecal']
    par_stsgr = data['par_stsgr']
    par_stsge = data['par_stsge']
    par_idtel = data['par_idtel']
    teprosif_infde = data['teprosif_infde']
    teprosif_infpun = data['teprosif_infpun']
    teprosif_infren = data['teprosif_infren']
    tecal_global_infde = data['tecal_global_infde']
    tecal_global_infpunt = data['tecal_global_infpunt']
    tecal_global_infren = data['tecal_global_infren']
    tecal_voc_infde = data['tecal_voc_infde']
    tecal_voc_infpunt = data['tecal_voc_infpunt']
    tecal_voc_infren = data['tecal_voc_infren']
    tecal_morf_infde = data['tecal_morf_infde']
    tecal_morf_infpunt = data['tecal_morf_infpunt']
    tecal_morf_infren = data['tecal_morf_infren']
    tecal_sint_infde = data['tecal_sint_infde']
    tecal_sint_infpunt = data['tecal_sint_infpunt']
    tecal_sint_infren = data['tecal_sint_infren']
    stsgr_infde = data['stsgr_infde']
    stsgr_infpunt = data['stsgr_infpunt']
    stsgr_infper = data['stsgr_infper']
    stsgr_infren = data['stsgr_infren']
    stsge_infde = data['stsge_infde']
    stsge_infpunt = data['stsge_infpunt']
    stsge_infper = data['stsge_infper']
    stsge_infren = data['stsge_infren']
    idtel1f_infpunt = data['idtel1f_infpunt']
    idtel1f_infcor = data['idtel1f_infcor']
    idtel1m_infpunt = data['idtel1m_infpunt']
    idtel1m_infcor = data['idtel1m_infcor']
    idtel1s_infpunt = data['idtel1s_infpunt']
    idtel1s_infcor = data['idtel1s_infcor']
    idtel1p_infpunt = data['idtel1p_infpunt']
    idtel1p_infcor = data['idtel1p_infcor']
    idtel1t_infpunt = data['idtel1t_infpunt']
    idtel1t_infcor = data['idtel1t_infcor']
    idtel1rp_infpunt = data['idtel1rp_infpunt']
    idtel1rp_infcor = data['idtel1rp_infcor']
    idtel1sp_infpunt = data['idtel1sp_infpunt']
    idtel1sp_infcor = data['idtel1sp_infcor']
    idtel1sa_infpunt = data['idtel1sa_infpunt']
    idtel1sa_infcor = data['idtel1sa_infcor']
    idtel1rf_infpunt = data['idtel1rf_infpunt']
    idtel1rf_infcor = data['idtel1rf_infcor']
    idtel1rm_infpunt = data['idtel1rm_infpunt']
    idtel1rm_infcor = data['idtel1rm_infcor']
    idtel1rc_infpunt = data['idtel1rc_infpunt']
    idtel1trc_infcor = data['idtel1trc_infcor']
    idtel1fh_infpunt = data['idtel1fh_infpunt']
    idtel1fh_infcor = data['idtel1fh_infcor']
    idtel1tot_infpunt = data['idtel1tot_infpunt']
    idtel1tot_infcor = data['idtel1tot_infcor']
    idtel2f_infpunt = data['idtel2f_infpunt']
    idtel2f_infcor = data['idtel2f_infcor']
    idtel2m_infpunt = data['idtel2m_infpunt']
    idtel2m_infcor = data['idtel2m_infcor']
    idtel2s_infpunt = data['idtel2s_infpunt']
    idtel2s_infcor = data['idtel2s_infcor']
    idtel2p_infpunt = data['idtel2p_infpunt']
    idtel2p_infcor = data['idtel2p_infcor']
    idtel2t_infpunt = data['idtel2t_infpunt']
    idtel2t_infcor = data['idtel2t_infcor']
    idtel2rp_infpunt = data['idtel2rp_infpunt']
    idtel2rp_infcor = data['idtel2rp_infcor']
    idtel2sp_infpunt = data['idtel2sp_infpunt']
    idtel2sp_infcor = data['idtel2sp_infcor']
    idtel2sa_infpunt = data['idtel2sa_infpunt']
    idtel2sa_infcor = data['idtel2sa_infcor']
    idtel2rf_infpunt = data['idtel2rf_infpunt']
    idtel2rf_infcor = data['idtel2rf_infcor']
    idtel2rm_infpunt = data['idtel2rm_infpunt']
    idtel2rm_infcor = data['idtel2rm_infcor']
    idtel2rc_infpunt = data['idtel2rc_infpunt']
    idtel2trc_infcor = data['idtel2trc_infcor']
    idtel2fh_infpunt = data['idtel2fh_infpunt']
    idtel2fh_infcor = data['idtel2fh_infcor']
    idtel2tot_infpunt = data['idtel2tot_infpunt']
    idtel2tot_infcor = data['idtel2tot_infcor']
    pefes1ec_infpunt = data['pefes1ec_infpunt']
    pefes1ec_infcor = data['pefes1ec_infcor']
    pefes1rtu_infpunt = data['pefes1rtu_infpunt']
    pefes1rtu_infcor = data['pefes1rtu_infcor']
    pefes1d_infpunt = data['pefes1d_infpunt']
    pefes1d_infcor = data['pefes1d_infcor']
    pefes1sv_infpunt = data['pefes1sv_infpunt']
    pefes1sv_infcor = data['pefes1sv_infcor']
    pefes1aa_infpunt = data['pefes1aa_infpunt']
    pefes1aa_infcor = data['pefes1aa_infcor']
    pefes1sa_infpunt = data['pefes1sa_infpunt']
    pefes1sa_infcor = data['pefes1sa_infcor']
    pefes1clf_infpunt = data['pefes1clf_infpunt']
    pefes1clf_infcor = data['pefes1clf_infcor']
    pefes1tota_infpunt = data['pefes1tota_infpunt']
    pefes1tota_infcor = data['pefes1tota_infcor']
    pefem1co_infpunt = data['pefem1co_infpunt']
    pefem1co_infcor = data['pefem1co_infcor']
    pefem1com_infpunt = data['pefem1com_infpunt']
    pefem1com_infcor = data['pefem1com_infcor']
    pefem1n_infpunt = data['pefem1n_infpunt']
    pefem1n_infcor = data['pefem1n_infcor']
    pefem1desc_infpunt = data['pefem1desc_infpunt']
    pefem1desc_infcor = data['pefem1desc_infcor']
    pefem1arg_infpunt = data['pefem1arg_infpunt']
    pefem1arg_infcor = data['pefem1arg_infcor']
    pefem1totb_infpunt = data['pefem1totb_infpunt']
    pefem1totb_infcor = data['pefem1totb_infcor']
    pefe1totab_infpunt = data['pefe1totab_infpunt']
    pefe1totab_infcor = data['pefe1totab_infcor']
    pefe1ren_infpunt = data['pefe1ren_infpunt']
    pefes2mv_infpunt = data['pefes2mv_infpunt']
    pefes2mv_infcor = data['pefes2mv_infcor']
    pefes2sa_infpunt = data['pefes2sa_infpunt']
    pefes2sa_infcor = data['pefes2sa_infcor']
    pefes2ec_infpunt = data['pefes2ec_infpunt']
    pefes2ec_infcor = data['pefes2ec_infcor']
    pefes2lf_infpunt = data['pefes2lf_infpunt']
    pefes2lf_infcor = data['pefes2lf_infcor']
    pefes2tota_infpunt = data['pefes2tota_infpunt']
    pefes2tota_infcor = data['pefes2tota_infcor']
    pefem2co_infpunt = data['pefem2co_infpunt']
    pefem2co_infcor = data['pefem2co_infcor']
    pefem2ucs_infpunt = data['pefem2ucs_infpunt']
    pefem2ucs_infcor = data['pefem2ucs_infcor']
    pefem2md_infpunt = data['pefem2md_infpunt']
    pefem2md_infcor = data['pefem2md_infcor']
    pefem2com_infpunt = data['pefem2com_infpunt']
    pefem2com_infcor = data['pefem2com_infcor']
    pefem2totb_infpunt = data['pefem2totb_infpunt']
    pefem2totb_infcor = data['pefem2totb_infcor']
    pefep2sit_infpunt = data['pefep2sit_infpunt']
    pefep2sit_infcor = data['pefep2sit_infcor']
    pefep2totc_infpunt = data['pefep2totc_infpunt']
    pefep2totc_infcor = data['pefep2totc_infcor']
    pefe2totabc_infpunt = data['pefe2totabc_infpunt']
    pefe2totabc_infcor = data['pefe2totabc_infcor']
    pefe2ren_infpunt = data['pefe2ren_infpunt']
    predis_infpunt = data['predis_infpunt']
    predis_infcor = data['predis_infcor']
    predicl1_infpunt = data['predicl1_infpunt']
    predicl1_infcor = data['predicl1_infcor']
    predia_infpunt = data['predia_infpunt']
    predia_infcor = data['predia_infcor']
    predicl2_infpunt = data['predicl2_infpunt']
    predicl2_infcor = data['predicl2_infcor']
    prediinf_infpunt = data['prediinf_infpunt']
    prediinf_infcor = data['prediinf_infcor']
    preditota_infpunt = data['preditota_infpunt']
    preditota_infcor = data['preditota_infcor']
    prediptot_infpunt = data['prediptot_infpunt']
    prediptot_infcor = data['prediptot_infcor']
    predide_infpunt = data['predide_infpunt']
    predide_infcor = data['predide_infcor']
    predin_infpunt = data['predin_infpunt']
    predin_infcor = data['predin_infcor']
    preditotf_infpunt = data['preditotf_infpunt']
    preditotf_infcor = data['preditotf_infcor']
    predisitotc_infpunt = data['predisitotc_infpunt']
    predisitotc_infcor = data['predisitotc_infcor']
    predifpp = data['predifpp']
    predife = data['predife']
    predifom = data['predifom']
    predifpm = data['predifpm']
    predifm = data['predifm']
    predifapp = data['predifapp']
    predifcs = data['predifcs']
    predinprep = data['predinprep']
    predinnacc = data['predinnacc']
    predinnobs = data['predinnobs']
    predinres = data['predinres']
    predinepc = data['predinepc']
    predinfin = data['predinfin']
    predincoms = data['predincoms']
    predicte = data['predicte']
    predicre = data['predicre']
    predicrc = data['predicrc']
    predictm = data['predictm']
    predictd = data['predictd']
    predictem = data['predictem']
    predicrelt = data['predicrelt']
    predicrelc = data['predicrelc']
    predictipm = data['predictipm']
    predicntotn = data['predicntotn']
    habla = data['habla']
    nivel_fonetico = data['nivel_fonetico']
    nivel_semantico = data['nivel_semantico']
    nivel_morfosin = data['nivel_morfosin']
    nivel_pragmatico = data['nivel_pragmatico']
    sugerencias = data['sugerencias']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    par_eva_pai_comunicacional = data['par_eva_pai_comunicacional']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
    INSERT INTO evaluacion_fonoaudio (
    id_estudiante,
    rutdv,                   
    rut_evaluador,
    gestion,
    fecha_proceso,
    semestre,
    fecha_diagnostico,
    tipoevaluacion,
    par_reev,
    par_teprosif,
    par_tecal,
    par_stsgr,
    par_stsge,
    par_idtel,
    teprosif_infde,
    teprosif_infpun,
    teprosif_infren,
    tecal_global_infde,
    tecal_global_infpunt,
    tecal_global_infren,
    tecal_voc_infde,
    tecal_voc_infpunt,
    tecal_voc_infren,
    tecal_morf_infde,
    tecal_morf_infpunt,
    tecal_morf_infren,
    tecal_sint_infde,
    tecal_sint_infpunt,
    tecal_sint_infren,
    stsgr_infde,
    stsgr_infpunt,
    stsgr_infper,
    stsgr_infren,
    stsge_infde,
    stsge_infpunt,
    stsge_infper,
    stsge_infren,
    idtel1f_infpunt,
    idtel1f_infcor,
    idtel1m_infpunt,
    idtel1m_infcor,
    idtel1s_infpunt,
    idtel1s_infcor,
    idtel1p_infpunt,
    idtel1p_infcor,
    idtel1t_infpunt,
    idtel1t_infcor,
    idtel1rp_infpunt,
    idtel1rp_infcor,
    idtel1sp_infpunt,
    idtel1sp_infcor,
    idtel1sa_infpunt,
    idtel1sa_infcor,
    idtel1rf_infpunt,
    idtel1rf_infcor,
    idtel1rm_infpunt,
    idtel1rm_infcor,
    idtel1rc_infpunt,
    idtel1trc_infcor,
    idtel1fh_infpunt,
    idtel1fh_infcor,
    idtel1tot_infpunt,
    idtel1tot_infcor,
    idtel2f_infpunt,
    idtel2f_infcor,
    idtel2m_infpunt,
    idtel2m_infcor,
    idtel2s_infpunt,
    idtel2s_infcor,
    idtel2p_infpunt,
    idtel2p_infcor,
    idtel2t_infpunt,
    idtel2t_infcor,
    idtel2rp_infpunt,
    idtel2rp_infcor,
    idtel2sp_infpunt,
    idtel2sp_infcor,
    idtel2sa_infpunt,
    idtel2sa_infcor,
    idtel2rf_infpunt,
    idtel2rf_infcor,
    idtel2rm_infpunt,
    idtel2rm_infcor,
    idtel2rc_infpunt,
    idtel2trc_infcor,
    idtel2fh_infpunt,
    idtel2fh_infcor,
    idtel2tot_infpunt,
    idtel2tot_infcor,
    pefes1ec_infpunt,
    pefes1ec_infcor,
    pefes1rtu_infpunt,
    pefes1rtu_infcor,
    pefes1d_infpunt,
    pefes1d_infcor,
    pefes1sv_infpunt,
    pefes1sv_infcor,
    pefes1aa_infpunt,
    pefes1aa_infcor,
    pefes1sa_infpunt,
    pefes1sa_infcor,
    pefes1clf_infpunt,
    pefes1clf_infcor,
    pefes1tota_infpunt,
    pefes1tota_infcor,
    pefem1co_infpunt,
    pefem1co_infcor,
    pefem1com_infpunt,
    pefem1com_infcor,
    pefem1n_infpunt,
    pefem1n_infcor,
    pefem1desc_infpunt,
    pefem1desc_infcor,
    pefem1arg_infpunt,
    pefem1arg_infcor,
    pefem1totb_infpunt,
    pefem1totb_infcor,
    pefe1totab_infpunt,
    pefe1totab_infcor,
    pefe1ren_infpunt,
    pefes2mv_infpunt,
    pefes2mv_infcor,
    pefes2sa_infpunt,
    pefes2sa_infcor,
    pefes2ec_infpunt,
    pefes2ec_infcor,
    pefes2lf_infpunt,
    pefes2lf_infcor,
    pefes2tota_infpunt,
    pefes2tota_infcor,
    pefem2co_infpunt,
    pefem2co_infcor,
    pefem2ucs_infpunt,
    pefem2ucs_infcor,
    pefem2md_infpunt,
    pefem2md_infcor,
    pefem2com_infpunt,
    pefem2com_infcor,
    pefem2totb_infpunt,
    pefem2totb_infcor,
    pefep2sit_infpunt,
    pefep2sit_infcor,
    pefep2totc_infpunt,
    pefep2totc_infcor,
    pefe2totabc_infpunt,
    pefe2totabc_infcor,
    pefe2ren_infpunt,
    predis_infpunt,
    predis_infcor,
    predicl1_infpunt,
    predicl1_infcor,
    predia_infpunt,
    predia_infcor,
    predicl2_infpunt,
    predicl2_infcor,
    prediinf_infpunt,
    prediinf_infcor,
    preditota_infpunt,
    preditota_infcor,
    prediptot_infpunt,
    prediptot_infcor,
    predide_infpunt,
    predide_infcor,
    predin_infpunt,
    predin_infcor,
    preditotf_infpunt,
    preditotf_infcor,
    predisitotc_infpunt,
    predisitotc_infcor,
    predifpp,
    predife,
    predifom,
    predifpm,
    predifm,
    predifapp,
    predifcs,
    predinprep,
    predinnacc,
    predinnobs,
    predinres,
    predinepc,
    predinfin,
    predincoms,
    predicte,
    predicre,
    predicrc,
    predictm,
    predictd,
    predictem,
    predicrelt,
    predicrelc,
    predictipm,
    predicntotn,
    habla,
    nivel_fonetico,
    nivel_semantico,
    nivel_morfosin,
    nivel_pragmatico,
    sugerencias,
    fortalezas,
    debilidades,
    par_eva_pai_comunicacional,
    puntaje,
    estado
)
VALUES (
    %s, %s,%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,1
);
        """, (id_estudiante,rut, rut_evaluador, gestion, fecha_proceso, semestre, fecha_diagnostico, tipoevaluacion, par_reev, par_teprosif, par_tecal, par_stsgr, par_stsge, par_idtel, teprosif_infde, teprosif_infpun, teprosif_infren, tecal_global_infde, tecal_global_infpunt, tecal_global_infren, tecal_voc_infde, tecal_voc_infpunt, tecal_voc_infren, tecal_morf_infde, tecal_morf_infpunt, tecal_morf_infren, tecal_sint_infde, tecal_sint_infpunt, tecal_sint_infren, stsgr_infde, stsgr_infpunt, stsgr_infper, stsgr_infren, stsge_infde, stsge_infpunt, stsge_infper, stsge_infren, idtel1f_infpunt, idtel1f_infcor, idtel1m_infpunt, idtel1m_infcor, idtel1s_infpunt, idtel1s_infcor, idtel1p_infpunt, idtel1p_infcor, idtel1t_infpunt, idtel1t_infcor, idtel1rp_infpunt, idtel1rp_infcor, idtel1sp_infpunt, idtel1sp_infcor, idtel1sa_infpunt, idtel1sa_infcor, idtel1rf_infpunt, idtel1rf_infcor, idtel1rm_infpunt, idtel1rm_infcor, idtel1rc_infpunt, idtel1trc_infcor, idtel1fh_infpunt, idtel1fh_infcor, idtel1tot_infpunt, idtel1tot_infcor, idtel2f_infpunt, idtel2f_infcor, idtel2m_infpunt, idtel2m_infcor, idtel2s_infpunt, idtel2s_infcor, idtel2p_infpunt, idtel2p_infcor, idtel2t_infpunt, idtel2t_infcor, idtel2rp_infpunt, idtel2rp_infcor, idtel2sp_infpunt, idtel2sp_infcor, idtel2sa_infpunt, idtel2sa_infcor, idtel2rf_infpunt, idtel2rf_infcor, idtel2rm_infpunt, idtel2rm_infcor, idtel2rc_infpunt, idtel2trc_infcor, idtel2fh_infpunt, idtel2fh_infcor, idtel2tot_infpunt, idtel2tot_infcor, pefes1ec_infpunt, pefes1ec_infcor, pefes1rtu_infpunt, pefes1rtu_infcor, pefes1d_infpunt, pefes1d_infcor, pefes1sv_infpunt, pefes1sv_infcor, pefes1aa_infpunt, pefes1aa_infcor, pefes1sa_infpunt, pefes1sa_infcor, pefes1clf_infpunt, pefes1clf_infcor, pefes1tota_infpunt, pefes1tota_infcor, pefem1co_infpunt, pefem1co_infcor, pefem1com_infpunt, pefem1com_infcor, pefem1n_infpunt, pefem1n_infcor, pefem1desc_infpunt, pefem1desc_infcor, pefem1arg_infpunt, pefem1arg_infcor, pefem1totb_infpunt, pefem1totb_infcor, pefe1totab_infpunt, pefe1totab_infcor, pefe1ren_infpunt, pefes2mv_infpunt, pefes2mv_infcor, pefes2sa_infpunt, pefes2sa_infcor, pefes2ec_infpunt, pefes2ec_infcor, pefes2lf_infpunt, pefes2lf_infcor, pefes2tota_infpunt, pefes2tota_infcor, pefem2co_infpunt, pefem2co_infcor, pefem2ucs_infpunt, pefem2ucs_infcor, pefem2md_infpunt, pefem2md_infcor, pefem2com_infpunt, pefem2com_infcor, pefem2totb_infpunt, pefem2totb_infcor, pefep2sit_infpunt, pefep2sit_infcor, pefep2totc_infpunt, pefep2totc_infcor, pefe2totabc_infpunt, pefe2totabc_infcor, pefe2ren_infpunt, predis_infpunt, predis_infcor, predicl1_infpunt, predicl1_infcor, predia_infpunt, predia_infcor, predicl2_infpunt, predicl2_infcor, prediinf_infpunt, prediinf_infcor, preditota_infpunt, preditota_infcor, prediptot_infpunt, prediptot_infcor, predide_infpunt, predide_infcor, predin_infpunt, predin_infcor, preditotf_infpunt, preditotf_infcor, predisitotc_infpunt, predisitotc_infcor, predifpp, predife, predifom, predifpm, predifm, predifapp, predifcs, predinprep, predinnacc, predinnobs, predinres, predinepc, predinfin, predincoms, predicte, predicre, predicrc, predictm, predictd, predictem, predicrelt, predicrelc, predictipm, predicntotn, habla, nivel_fonetico, nivel_semantico, nivel_morfosin, nivel_pragmatico, sugerencias, fortalezas, debilidades, par_eva_pai_comunicacional, puntaje))
        conn.commit()
        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500



@evaluaciones_bp.route("/evaluaciones/agregar_tocup", methods=["POST"])
def insertar_tocup():
    print("Llega a update de la tabla evaluacion_fonoaudio")

    data = request.get_json()
    gestion = data['gestion']
    semestre = data['semestre']
    rut_evaluador = data['rut_evaluador']
    fecha_evaluacion = data['fecha_evaluacion']
    par_reev = data['par_reev']
    fortalezas = data['fortalezas']
    debilidades = data['debilidades']
    par_eva_pai_psicomotor = data['par_eva_pai_psicomotor']
    puntaje = data['puntaje']
    id_estudiante = data['id_estudiante']
    rutdv = data["rut"]
    cad= rutdv[:-2]
    rut = int(cad)

    try:
        conn = pymysql.connect(**current_app.config["DB_CONFIG"])
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        
        cursor.execute("""
    INSERT INTO evaluacion_tocup (
    rutdv,                   
    gestion,
    semestre,
    rut_evaluador,
    fecha_evaluacion,
    par_reev,
    fortalezas,
    debilidades,
    par_eva_pai_psicomotor,
    puntaje,
    id_estudiante,
    estado
)
VALUES (
     %s,%s, %s, %s, %s,
    %s, %s, %s,
    %s, %s,
    %s,1
);

        """, (rut,gestion, semestre, rut_evaluador, fecha_evaluacion,
        par_reev, fortalezas, debilidades,
        par_eva_pai_psicomotor, puntaje,
        id_estudiante))
        conn.commit()
        id_insertado = cursor.lastrowid
        print("Se insertó datos de valoracion con ID:", id_insertado)

        conn.close()
        return jsonify({"status": "ok"})

    except MySQLError as e:
        return jsonify({"status": "error", "mensaje": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error inesperado: {str(e)}"}), 500

@evaluaciones_bp.route("/evaluaciones/agregarlo_adir/<int:id>")
def agregar_adir(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    adir = cursor.fetchone()
    
    if adir:
        print("Resultado de la consulta:", adir)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_adir.html", adir=adir)

@evaluaciones_bp.route("/evaluaciones/agregarlo_tocup/<int:id>")
def agregar_tocup(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    tocup = cursor.fetchone()
    
    if tocup:
        print("Resultado de la consulta:", tocup)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_terapiaocupacional.html", tocup=tocup)


@evaluaciones_bp.route("/evaluaciones/agregarlo_ados/<int:id>")
def agregar_ados(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    ados = cursor.fetchone()
    
    if ados:
        print("Resultado de la consulta:", ados)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_ados.html", ados=ados)
 
@evaluaciones_bp.route("/evaluaciones/agregarlo_fonoaudio/<int:id>")
def agregar_fonoaudio(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    fonoaudio = cursor.fetchone()
    
    if fonoaudio:
        print("Resultado de la consulta:", fonoaudio)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_fonoaudiologica.html", fonoaudio=fonoaudio)
 
@evaluaciones_bp.route("/evaluaciones/agregarlo_psicope/<int:id>")
def agregar_psicope(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    psicope = cursor.fetchone()
    
    if psicope:
        print("Resultado de la consulta:", psicope)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_psicopedagogica.html", psicope=psicope)
 
@evaluaciones_bp.route("/evaluaciones/agregarlo_psico/<int:id>")
def agregar_psico(id):
    conn = g.db
    cursor = conn.cursor()
    print(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1"""  % (repr(id)))
    
    cursor.execute(""" select e.id_estudiante,e.nombre_completo,e.rutdv
    from centroenti.estudiante e 
    WHERE e.id_estudiante = %s and e.estado=1""", (id,))
    psico = cursor.fetchone()
    
    if psico:
        print("Resultado de la consulta:", psico)
    else:
        print("No se encontró ningún estudiante con ese ID.")

    return render_template("content/evaluaciones/agregar_psicologica.html", psico=psico) 


@evaluaciones_bp.route("/valoraciones/eliminar_adir/<int:id>", methods=["POST"])
def eliminar_adir(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE evaluacion_adir e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE evaluacion_adir e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})
@evaluaciones_bp.route("/valoraciones/eliminar_ados/<int:id>", methods=["POST"])
def eliminar_ados(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE evaluacion_ados e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE evaluacion_ados e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})
@evaluaciones_bp.route("/valoraciones/eliminar_fonoaudio/<int:id>", methods=["POST"])
def eliminar_fonoaudio(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE evaluacion_fonoaudio e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE evaluacion_fonoaudio e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})
@evaluaciones_bp.route("/valoraciones/eliminar_psicope/<int:id>", methods=["POST"])
def eliminar_psicope(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE evaluacion_psicope e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE evaluacion_psicope e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})
@evaluaciones_bp.route("/valoraciones/eliminar_psico/<int:id>", methods=["POST"])
def eliminar_psico(id):
    print("entra a eliminar datos valoracion")
    conn = g.db
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    print("Conexión activa:", g.get('db', None))
    print(""" UPDATE evaluacion_psico e  SET e.estado=0  WHERE e.id_estudiante = %s """ % (repr(id)))
    cursor.execute(""" UPDATE evaluacion_psico e  SET e.estado=0  WHERE e.id_estudiante=%s  """, (id))
    conn.commit()  
    if cursor.rowcount > 0:
        return jsonify({"status": "ok", "eliminado": True})
    else:
        return jsonify({"status": "ok", "eliminado": False})        
 