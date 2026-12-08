from flask import Blueprint, request, jsonify, current_app
from jwt import InvalidTokenError
import jwt
from app.data.recipes_data import insert_recipe
from db import get_db  # or from app.db import get_db if you move it later
from app.services.recipe_service import create_recipe_for_user
# Good: blueprint name matches feature
recipes_bp = Blueprint("recipes", __name__)  # no url_prefix, we'll define /recipes on the route


@recipes_bp.post("/recipes")
def create_recipe():
    # 1) Read and validate Authorization header
    auth_header = request.headers.get("Authorization", "")

    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header.removeprefix("Bearer ").strip()

    # 2) Verify the JWT
    try:
        claims = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
        )
    except InvalidTokenError:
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

        # 5) Call service to create recipe
    recipe = create_recipe_for_user(title, instructions, user_id)

    return jsonify(recipe), 201
    