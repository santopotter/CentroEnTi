import pymysql
import mysql.connector
import os
from flask import g, current_app
from dotenv import load_dotenv

load_dotenv()

def init_db(app):
    def connect_db():
        try:
            conn =pymysql.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME"),
                port=int(os.getenv("DB_PORT", 3306)),
                cursorclass=pymysql.cursors.DictCursor
                )
            print("Conecto con la base")
            return conn
        except pymysql.Error as err:
            print(f"Error de conexión: {err}")
            return None


    @app.before_request
    def before_request():
        g.db = connect_db()

    @app.teardown_request
    def teardown_request(exception):
        db = g.pop('db', None)
        if db is not None:
            db.close()

