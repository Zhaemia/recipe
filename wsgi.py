from app import create_app

app = create_app("development")

'''
run app:
    export FLASK_APP=wsgi
    flask run --port 5001
'''