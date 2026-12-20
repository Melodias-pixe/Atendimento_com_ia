from flask import Flask, render_template, request, redirect
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

app = Flask(__name__)
#route for the home page
@app.route("/")
def index():
    #render the index.html template
    return render_template("index.html")


#route for the cadastro page
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        #get the form data in variables
        nome = request.form["nome"]
        email = request.form["email"]
        senha = request.form["senha"]


        #create senha_hash using generate_password_hash
        senha_hash = generate_password_hash(senha)

        try:
            with sqlite3.connect("dados.db") as conn:
                conn.execute("""
                    INSERT INTO usuarios (nome, email, senha_hash)
                    VALUES (?, ?, ?)
                """, (nome, email, senha_hash))
        except sqlite3.IntegrityError:
            return render_template("cadastro.html", erro="Nome ou E-mail já cadastrado.")

        return redirect("/")

    #render the cadastro.html template
    return render_template("cadastro.html")


#route for the login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nome = request.form["nome"]
        senha = request.form["senha"]

        with sqlite3.connect("dados.db") as conn:
            cursor = conn.execute("""
                SELECT id, nome, senha_hash FROM usuarios WHERE nome = ?
            """, (nome,))
            # first line verifies if the user exists, second line checks if the password is correct
            user = cursor.fetchone()

        if user and check_password_hash(user[2], senha):
            return redirect("/")
        return render_template("login.html", erro="Nome ou senha incorretos.")

    #render the login.html template
    return render_template("login.html")


#table creation
def criar_tabela():
    with sqlite3.connect("dados.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(100) NOT NULL UNIQUE CHECK (length(nome) <= 100),
                email VARCHAR(100) NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL
            )
        """)


if __name__ == "__main__":
    #run the app in debug mode, final all time
    criar_tabela()
    app.run(debug=True)


