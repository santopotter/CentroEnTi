from flask import Blueprint, render_template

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
def estudiantes():
    return render_template("content/estudiantes/estudiantes.html")
 

@main_bp.route("/listado_estudiantes")
def listado_estudiantes():
    return render_template("content/estudiantes/listado_estudiantes.html")

@main_bp.route("/crud_estudiantes")
def  crud_estudiantes():
    return render_template("content/estudiantes/crud_estudiantes.html")    


@main_bp.route("/crud_antecedentes")
def crud_antecedentes():
    return render_template("content/antecedentes/crud_antecedentes.html")

@main_bp.route("/registro")
def registro():
    return render_template("content/registro/listado_registro.html")

@main_bp.route("/crud_familia")
def crud_familia():
    return render_template("content/familia/crud_familia.html")

@main_bp.route("/listado_cursos")
def listado_cursos():
    return render_template("content/cursos/listado_cursos.html")

@main_bp.route("/listado_establecimientos")
def listado_establecimientos():
    return render_template("content/establecimientos/listado_establecimientos.html")

@main_bp.route("/generar_informe")
def generar_informe():
    return render_template("content/informes/generar_informe.html")

@main_bp.route("/subir_plantilla")
def subir_plantilla():
    return render_template("content/informes/subir_plantilla.html")

@main_bp.route("/listado_especialistas")
def listado_especialistas():
    return render_template("content/especialistas/listado_especialistas.html")

@main_bp.route("/listado_familia")
def listado_familia():
    return render_template("content/familia/listado_familia.html")

@main_bp.route("/valoraciones")
def crud_valoraciones():
    return render_template("content/valoraciones/valoraciones.html")

@main_bp.route("/listado_psicologicos")
def listado_psicologicos():
    return render_template("content/evaluaciones/listado_eval_psicologicos.html")

@main_bp.route("/listado_fonoaudiologicos")
def listado_fonoaudiologicos():
    return render_template("content/evaluaciones/listado_eval_fonoaudiologicos.html")

@main_bp.route("/listado_terapiaocupacional")
def listado_terapiaocupacional():
    return render_template("content/evaluaciones/listado_eval_terapiaocupacional.html")

@main_bp.route("/listado_psicopedagogicos")
def listado_psicopedagogicos():
    return render_template("content/evaluaciones/listado_eval_psicopedagogicos.html")

@main_bp.route("/listado_transdiciplinarios")
def listado_transdiciplinarios():
    return render_template("content/evaluaciones/listado_eval_transdiciplinarios.html")

@main_bp.route("/listado_ados2")
def listado_ados2():
    print("llega aqui")
    return render_template("content/evaluaciones/listado_eval_ados.html")

@main_bp.route("/listado_adirr")
def listado_adirr():
    return render_template("content/evaluaciones/listado_eval_adir.html")


@main_bp.route("/crud_psicologicos")
def crud_psicologicos():
    return render_template("content/evaluaciones/crud_eval_psicologicos.html")

@main_bp.route("/crud_fonoaudiologicos")
def crud_fonoaudiologicos():
    return render_template("content/evaluaciones/crud_eval_fonoaudiologicos.html")

@main_bp.route("/crud_terapiaocupacional")
def crud_terapiaocupacional():
    return render_template("content/evaluaciones/crud_eval_terapiaocupacional.html")

@main_bp.route("/crud_psicopedagogicos")
def crud_psicopedagogicos():
    return render_template("content/evaluaciones/crud_eval_psicopedagogicos.html")

@main_bp.route("/crud_transdiciplinarios")
def crud_transdiciplinarios():
    return render_template("content/evaluaciones/crud_eval_transdiciplinarios.html")

@main_bp.route("/crud_ados2")
def crud_ados2():
    print("llega aqui")
    return render_template("content/evaluaciones/crud_eval_ados.html")

@main_bp.route("/crud_adirr")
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
def informes():
    return render_template("content/informes/generar_informes.html")


@main_bp.route("/logout")
def logout():
    return render_template("login.html")  # O redireccionar si limpias sesión/token
