from app.extensions import db

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key = True, nullable = False)
    username = db.Column(db.String, unique = True, nullable = False)
    email = db.Column(db.String, unique = True, nullable = False)
    password_hash= db.Column(db.String,  nullable = False)
    
 

class Recipe(db.Model):
    __tablename__  = "recipes"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable = False)
    instuctions = db.Column(db.String)
    title = db.Column(db.String)

   