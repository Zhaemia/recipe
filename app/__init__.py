from flask import Flask, g, request, jsonify, current_app
from db import get_db, close_db
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from jwt import InvalidTokenError
from config import DevelopmentConfig, TestingConfig, ProductionConfig
import os, jwt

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



    @app.post("/register")
    def register():
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        # 1) Input validation
        if not username or not email or not password:
            return jsonify({"error": "username, email, and password are required"}), 400

        db = get_db()

        # 2) Hash the password
        password_hash = generate_password_hash(password)

        # 3) Try to insert into DB
        try:
            cursor = db.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, password_hash),
            )
            db.commit()
        except Exception:
            # Likely unique constraint on username or email
            return jsonify({"error": "username or email already exists"}), 409

        user_id = cursor.lastrowid

        # 4) Return safe response (no password, no hash)
        return (
            jsonify(
                {
                    "id": user_id,
                    "username": username,
                    "email": email,
                }
            ),
            201,
        )


    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        password = data.get("password")

        # 1) Basic validation
        if not username or not password:
            return jsonify({"error": "login failed"}), 401

        db = get_db()

        # 2) Look up user by username
        user = db.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        # 3) If user missing OR password check fails -> same 401
        if user is None or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "login failed"}), 401

        # 4) Success: issue a signed JWT carrying identity
        payload = {
            "sub": str(user["id"]),  # user id as string
            "username": user["username"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        }
        token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")

        return jsonify({"token": token}), 200



    @app.post("/recipes")
    def create_recipe():
        # 1) Read and validate Authorization header
        auth_header = request.headers.get("Authorization", "")

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header.removeprefix("Bearer ").strip()

        # 2) Verify the JWT
                # 2) Verify the JWT
        try:
            claims = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
            )
        except InvalidTokenError:
            # Covers bad signature, malformed token, expired token, etc.
            return jsonify({"error": "invalid or expired token"}), 401
        # 3) Get the authenticated user id from verified claims
        user_id_str = claims.get("sub")
        if user_id_str is None:
                return jsonify({"error": "token missing sub claim"}), 401
       
        try:
            user_id = int(user_id_str)
        except ValueError:
            return jsonify({"error": "invalid sub claim in token"}), 401
       
        # 4) Read and validate recipe data
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        instructions = data.get("instructions")

        if not title or not instructions:
            return jsonify({"error": "title and instructions are required"}), 400
       
        # 5) Insert recipe tied to authenticated user
        db = get_db()
        cursor = db.execute(
                'INSERT INTO recipes (title, instructions, user_id) VALUES (?, ?, ?)', (title, instructions, user_id),
               )
        db.commit()
       
        recipe_id = cursor.lastrowid
       
        return (
                jsonify(
                       {
                        "id": recipe_id,
                        "title": title,
                        "instructions": instructions,
                        "user_id": user_id,
                       }
                   ),
                   201,
               )
    return app