from flask import Flask
from flask_login import LoginManager
from flask_cors import CORS
from .routes.database import init_db 
from .routes.auth import auth_bp

from .routes.rutas_comunes import main_bp
from .routes.familiares import familia_bp
from .routes.establecimientos import establecimientos_bp
from .routes.nacionalidad import nacionalidad_bp

from .routes.crud_estudiantes import crud_estudiantes_bp
from .routes.crud_antecedentes import crud_antecedentes_bp
from .routes.crud_familia import crud_familia_bp

from .routes.usuarios import usuarios_bp
from .routes.estudiantes import estudiantes_bp
from .routes.informes import informes_bp
from .routes.especialistas import especialistas_bp
from .routes.crud_valoraciones import crud_valoracion_bp
from .routes.cursos import cursos_bp
from .routes.evaluaciones import evaluaciones_bp
from .routes.registro import registro_bp
from .routes.pda import pda_bp




def create_app():
    app = Flask(__name__,template_folder="templates", static_folder="static")
    app.config.from_pyfile('../config.py')
    init_db(app)
    CORS(app)
    
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)  
    app.register_blueprint(establecimientos_bp)
    app.register_blueprint(nacionalidad_bp)
    app.register_blueprint(registro_bp)

    
    app.register_blueprint(familia_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(estudiantes_bp)
    app.register_blueprint(cursos_bp)

    app.register_blueprint(especialistas_bp)
    app.register_blueprint(evaluaciones_bp) 
    app.register_blueprint(crud_estudiantes_bp)
    app.register_blueprint(crud_antecedentes_bp)
    app.register_blueprint(crud_familia_bp)
    app.register_blueprint(crud_valoracion_bp)
    app.register_blueprint(informes_bp)
    app.register_blueprint(pda_bp)    
    
    
    return app
