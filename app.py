from flask import Flask
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.order_routes import order_bp

app = Flask(__name__)

app.register_blueprint(auth_bp)     # /  /home  /cadastro  /login  /logout
app.register_blueprint(admin_bp)    # /admin
app.register_blueprint(order_bp)    # order routes

if __name__ == "__main__":
    app.run(debug=True)     # in production: remove debug=True and use gunicorn
