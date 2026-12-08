from flask import Flask, g, request, jsonify, current_app
from db import get_db, close_db
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from jwt import InvalidTokenError
from config import DevelopmentConfig, TestingConfig, ProductionConfig
import os, jwt
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp


load_dotenv()

def create_app(config_name):
    app = Flask(__name__)

    configs = {
        "production": ProductionConfig,
        'development': DevelopmentConfig,
        'testing': TestingConfig
    }

    configuration = configs[config_name]
    app.config.from_object(configuration)
    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp)

    if not app.config.get("JWT_SECRET"):
        raise RuntimeError("JWT_SECRET is required but missing. Set it in your environment or .env file.")
    @app.teardown_appcontext
    def teardown_db(exception):
        close_db()

    @app.cli.command("init-db")
    def init_db_command():
        db = get_db()
        with app.open_resource("schema.sql") as f:
            sql_script = f.read().decode("utf8")
            print("Running schema.sql:")
            print(sql_script)
            db.executescript(sql_script)
        print("Initialized the database.")

    @app.route("/")
    def index():
        return {"message": "Recipe API is running"}

    
    return app