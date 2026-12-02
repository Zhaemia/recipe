# Refactor Plan

## 1. Responsibility inventory for app.py

1. Flask app & teardown setup
2. Env & secret config
3. CLI database init
4. HTTP routes & request handling
5. Auth & JWT logic
6. Direct DB access (SQL)

**Total responsibilities in `app.py`: 6**

## 2. Target package layout


recipe-box/
├─ wsgi.py
├─ .env
├─ .env.example
├─ requirements.txt
├─ instance/
│  └─ recipes.db
└─ app/
   ├─ __init__.py
   ├─ config.py
   ├─ db.py
   ├─ models.py
   ├─ services/
   ├─ routes/
   └─ middleware.py

## 3. Acceptance list (public API contract)

1. GET / → 200
   - Response JSON: {"message": "Recipe API is running"}

2. POST /register → 201
   - Request JSON: {"username": "...", "email": "...", "password": "..."}
   - Response JSON: includes id, username, email (no password or password_hash)
   - 400 if username, email, or password is missing/invalid
   - 409 if username or email already exists

3. POST /login → 200
   - Request JSON: {"username": "...", "password": "..."}
   - Response JSON: includes {"token": "..."}
   - 401 if credentials are missing or invalid

4. POST /recipes → 201 (requires Authorization: Bearer <token>)
   - Request JSON: {"title": "...", "instructions": "..."}
   - Response JSON: includes id, title, instructions, user_id (from verified token sub)
   - 401 if Authorization header is missing/malformed or token is invalid/expired
   - 400 if title or instructions is missing

**Total acceptance items: 4**