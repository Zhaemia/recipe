from app import create_app
from db import init_db, get_db
from werkzeug.security import generate_password_hash  # you already use this in auth

app = create_app("testing")
init_db(app)

with app.app_context():
    db = get_db()
    db.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("jamal", "jamal@example.com", generate_password_hash("testpass123")),
    )
    db.commit()

with app.test_client() as client:
    login_resp = client.post(
        "/login",
        json={"username": "jamal", "password": "testpass123"},
    )
    print("LOGIN STATUS:", login_resp.status_code)
    print("LOGIN JSON:", login_resp.get_json())