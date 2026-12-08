from flask import Blueprint, request, jsonify, current_app
from db import get_db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
from jwt import InvalidTokenError
import jwt
auth_bp = Blueprint("auth", __name__, url_prefix="")
@auth_bp.post("/register")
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
@auth_bp.post("/login")
def login():
    print("DEBUG: entered /login")  # <--- add this
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")
    print("DEBUG: payload", username, bool(password))  # <--- add this

    if not username or not password:
        print("DEBUG: failing basic validation")
        return jsonify({"error": "login failed"}), 401

    db = get_db()
    print("DEBUG: got db connection")  # <--- add this

    user = db.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    print("DEBUG: user row:", user)  # <--- add this

    if user is None or not check_password_hash(user["password_hash"], password):
        print("DEBUG: password check failed")
        return jsonify({"error": "login failed"}), 401

    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
    print("DEBUG: token generated")  # <--- add this

    return jsonify({"token": token}), 200