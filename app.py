from flask import Flask, url_for, redirect
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.order_routes import order_bp
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "pages" / "templates"),
    static_folder=str(BASE_DIR / "pages" / "static"),
    )

app.register_blueprint(auth_bp)     # /routes  /routes/home  /routes/cadastro  /routes/login  /routes/logout
app.register_blueprint(admin_bp)    # /admin
app.register_blueprint(order_bp)    # /order/routes

@app.route("/")
def raiz():
    return redirect(url_for("auth.login"))  # redirect to the login page

if __name__ == "__main__":
    app.run(debug=True)     # in production: remove debug=True and use gunicorn
