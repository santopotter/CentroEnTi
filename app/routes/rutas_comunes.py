from flask import Blueprint, render_template
from app.routes.auth import login_required

from flask import Blueprint, request, jsonify
from flask import render_template
from flask import current_app
import mysql.connector
import pymysql

main_bp = Blueprint('rutas_comunes', __name__)

@main_bp.route("/base")
def base():
    return render_template("base.html")

@main_bp.route("/estudiante")
@login_required
def estudiantes():
    return render_template("content/estudiantes/estudiantes.html")
 

@main_bp.route("/listado_estudiantes")
@login_required
def listado_estudiantes():
    return render_template("content/estudiantes/listado_estudiantes.html")


@main_bp.route("/crud_estudiantes")
@login_required
def  crud_estudiantes():
    return render_template("content/estudiantes/crud_estudiantes.html")    


@main_bp.route("/crud_antecedentes")
@login_required
def crud_antecedentes():
    return render_template("content/antecedentes/crud_antecedentes.html")

@main_bp.route("/registro")
@login_required
def registro():
    return render_template("content/registro/listado_registro.html")

@main_bp.route("/crud_familia")
@login_required
def crud_familia():
    return render_template("content/familia/crud_familia.html")

@main_bp.route("/listado_cursos")
@login_required
def listado_cursos():
    return render_template("content/cursos/listado_cursos.html")

@main_bp.route("/listado_establecimientos")
@login_required
def listado_establecimientos():
    return render_template("content/establecimientos/listado_establecimientos.html")

@main_bp.route("/generar_informe")
@login_required
def generar_informe():
    return render_template("content/informes/generar_informe.html")

@main_bp.route("/subir_plantilla")
def subir_plantilla():
    return render_template("content/informes/subir_plantilla.html")

@main_bp.route("/listado_especialistas")
@login_required
def listado_especialistas():
    return render_template("content/especialistas/listado_especialistas.html")

@main_bp.route("/especialistas")
@login_required
def especialistas():
    return render_template("content/especialistas/especialistas.html")

@main_bp.route("/listado_familia")
@login_required
def listado_familia():
    return render_template("content/familia/listado_familia.html")

@main_bp.route("/valoraciones")
@login_required
def crud_valoraciones():
    return render_template("content/valoraciones/valoraciones.html")

@main_bp.route("/listado_psicologicos")
@login_required
def listado_psicologicos():
    return render_template("content/evaluaciones/listado_eval_psicologicos.html")

@main_bp.route("/listado_fonoaudiologicos")
@login_required
def listado_fonoaudiologicos():
    return render_template("content/evaluaciones/listado_eval_fonoaudiologicos.html")

@main_bp.route("/listado_terapiaocupacional")
@login_required
def listado_terapiaocupacional():
    return render_template("content/evaluaciones/listado_eval_terapiaocupacional.html")

@main_bp.route("/listado_psicopedagogicos")
@login_required
def listado_psicopedagogicos():
    return render_template("content/evaluaciones/listado_eval_psicopedagogicos.html")

@main_bp.route("/listado_transdiciplinarios")
@login_required
def listado_transdiciplinarios():
    return render_template("content/evaluaciones/listado_eval_transdiciplinarios.html")

@main_bp.route("/listado_ados2")
@login_required
def listado_ados2():
    print("llega aqui")
    return render_template("content/evaluaciones/listado_eval_ados.html")

@main_bp.route("/listado_adirr")
@login_required
def listado_adirr():
    return render_template("content/evaluaciones/listado_eval_adir.html")


@main_bp.route("/crud_psicologicos")
@login_required
def crud_psicologicos():
    return render_template("content/evaluaciones/crud_eval_psicologicos.html")

@main_bp.route("/crud_fonoaudiologicos")
@login_required
def crud_fonoaudiologicos():
    return render_template("content/evaluaciones/crud_eval_fonoaudiologicos.html")

@main_bp.route("/crud_terapiaocupacional")
@login_required
def crud_terapiaocupacional():
    return render_template("content/evaluaciones/crud_eval_terapiaocupacional.html")

@main_bp.route("/crud_psicopedagogicos")
@login_required
def crud_psicopedagogicos():
    return render_template("content/evaluaciones/crud_eval_psicopedagogicos.html")

@main_bp.route("/crud_transdiciplinarios")
@login_required
def crud_transdiciplinarios():
    return render_template("content/evaluaciones/crud_eval_transdiciplinarios.html")

@main_bp.route("/crud_ados2")
@login_required
def crud_ados2():
    print("llega aqui")
    return render_template("content/evaluaciones/crud_eval_ados.html")

@main_bp.route("/crud_adirr")
@login_required
def crud_adirr():
    return render_template("content/evaluaciones/crud_eval_adir.html")

@main_bp.route("/fonoaudio")
def fonoaudio():
    return render_template("fonoaudio.html")

@main_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@main_bp.route("/perfil")
def perfil():
    return render_template("perfil.html")

@main_bp.route("/informes")
@login_required
def informes():
    return render_template("content/informes/generar_informes.html")    

@main_bp.route("/pda")
@login_required
def pda():
    return render_template("content/pda/pda.html")

@main_bp.route("/listado_valoraciones")
@login_required
def listado_valoraciones():
    return render_template("content/valoraciones/listado_valoraciones.html") 

@main_bp.route("/logout")
def logout():
    return render_template("login.html")  # O redireccionar si limpias sesión/token
