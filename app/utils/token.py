
import jwt


from flask import request, jsonify
from functools import wraps
from datetime import datetime, timedelta
from flask import current_app

#SECRET_KEY = current_app.config["SECRET_KEY"]

def generar_token(usuario,secret_key):
    payload = {
        "usuario": usuario,
        "exp": datetime.utcnow() + timedelta(hours=2)
    }
    token= jwt.encode(payload, secret_key, algorithm="HS256")
    print(token)
    return  token

def verificar_token(token,secret_key):
 
    try:
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # Token expirado
    except jwt.InvalidTokenError:
        return None  # Token inválido

""" 
def verificar_token(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].replace("Bearer ", "")
        if not token:
            return jsonify({'mensaje': 'Token requerido'}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            usuario = data['usuario']
        except jwt.ExpiredSignatureError:
            return jsonify({'mensaje': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'mensaje': 'Token inválido'}), 401
        return f(usuario, *args, **kwargs)
    return decorated """
