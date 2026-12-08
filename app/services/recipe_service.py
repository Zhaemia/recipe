from typing import Dict, Any

from db import get_db
from app.data.recipes_data import insert_recipe


def create_recipe_for_user(title: str, instructions: str, user_id: int) -> Dict[str, Any]:
    db = get_db()
    recipe_id = insert_recipe(db, title, instructions, user_id)

    return {
        "id": recipe_id,
        "title": title,
        "instructions": instructions,
        "user_id": user_id,
    }