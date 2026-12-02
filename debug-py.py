from db import get_db

db = get_db()

rows = db.execute(
    "SELECT id, username, email, password_hash FROM users"
).fetchall()

print("Users in DB:")
for row in rows:
    print(dict(row))
    