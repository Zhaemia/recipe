from db import get_db  # you might use this later or remove it if unused


def insert_recipe(db, title: str, instructions: str, user_id: int) -> int:
    """
    Insert a recipe row and return its new id.
    """
    cursor = db.execute(
        "INSERT INTO recipes (title, instructions, user_id) VALUES (?, ?, ?)",
        (title, instructions, user_id),
    )
    db.commit()
    return cursor.lastrowid