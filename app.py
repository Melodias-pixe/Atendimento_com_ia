from flask import Flask, render_template, request, redirect, session
from werkzeug.security import check_password_hash, generate_password_hash
import os
import sqlite3

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]  #set the secret key for session management
#route for the home page
@app.route("/")
def index():
    #render the login.html template
    return render_template("Login.html")

@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("index.html")


#route for the cadastro page
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        #get the form data in variables
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]


        #create password hash using generate_password_hash
        password_hash = generate_password_hash(password)

        try:
            with sqlite3.connect("dados.db") as conn:
                conn.execute("""
                    INSERT INTO usuarios (name, email, password_hash)
                    VALUES (?, ?, ?)
                """, (name, email, password_hash))
        except sqlite3.IntegrityError:
            return render_template("Cadastro.html", error="Username or Email already registered.")

        return redirect("/login")

    #render the cadastro.html template
    return render_template("Cadastro.html")


#route for the login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["name"]
        password = request.form["password"]

        with sqlite3.connect("dados.db") as conn:
            cursor = conn.execute("""
                SELECT id, name, password_hash FROM usuarios WHERE name = ?
            """, (name,))
            user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            return redirect("/home")
        return render_template("Login.html", error="Username or password incorrect.")

    return render_template("Login.html")


#table creation
def criar_tabela():
    with sqlite3.connect("dados.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL UNIQUE CHECK (length(name) <= 100),
                email VARCHAR(100) NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)


if __name__ == "__main__":
    #run the app in debug mode, final all time
    criar_tabela()
    app.run(debug=True)


