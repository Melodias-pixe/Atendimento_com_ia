"""
app.py - Cadastro e login com autenticação por token JWT.

COMO A AUTENTICAÇÃO FUNCIONA (visão geral)
------------------------------------------
1. LOGIN:       o usuário envia nome e senha. Se a senha confere com o hash do
                banco, o servidor CRIA um token (texto assinado com a chave
                secreta) e o entrega ao navegador dentro de um cookie.
2. A CADA ACESSO a uma página protegida, o servidor:
      a) VERIFICA se o token existe no cookie;
      b) VALIDA o token: confere a assinatura com a chave secreta e se não
         expirou (um token adulterado ou vencido é recusado);
      c) CONSULTA o banco: o usuário ainda existe? É admin?
3. Se qualquer etapa falhar, a pessoa é mandada de volta ao login.

Por que o "é admin?" vem do banco e não de dentro do token?
O token continua válido até expirar. Se o admin fosse gravado nele, uma pessoa
rebaixada continuaria como admin até o token vencer. Consultando o banco a cada
acesso, a mudança vale na hora.
"""

from flask import Flask, render_template, request, redirect, abort, g
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from datetime import datetime, timedelta, timezone
import os
import jwt
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


# configs

SECRET_KEY = os.getenv("SECRET_KEY")
DB_PASSWORD = os.getenv("DB_PASSWORD") # password is required; if not set, the app will crash on startup


ALGORITMO = "HS256"                     # token algorithm (HMAC-SHA256)
TOKEN_HORAS = 1                         # token value in hours (1 hour = 3600 seconds)
COOKIE_NOME = "token_navegator"         # name token in navegator

COOKIE_SECURE = os.getenv("COOKIE_SECURE") == "1"

# Data Base

def conectar():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "usuarios")
    )



def buscar_um(sql, params=()):
    conn = conectar()
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.fetchone()
        finally:
            cursor.close()
    finally:
        conn.close()

def executar(sql, params=()):
    conn = conectar()
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            conn.commit()
        finally:
            cursor.close()
    finally:
        conn.close()


# tokens creation and validation
def criar_token(user_id):
    agora = datetime.now(timezone.utc)
    payload = { "sub": str(user_id), "iat": agora, "exp": agora + timedelta(hours=TOKEN_HORAS),}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITMO)

def identificar_usuario():

    # first path verification - check if the token exists in the cookie
    token = request.cookies.get(COOKIE_NOME)
    if not token:
        return None, "ausente"

    # second path validation - check if the token is valid (signature and expiration)
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITMO],             # só aceita o algoritmo esperado
            options={"require": ["exp", "sub"]} # exige esses campos no token
        )
    except jwt.ExpiredSignatureError:
        return None, "expirado"
    except jwt.InvalidTokenError:
        return None, "invalido"

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        return None, "invalido"

    # third path verification - check if the user still exists in the database
    linha = buscar_um(
        "SELECT id, nome, is_admin FROM clientes WHERE id = %s", (user_id,)
    )
    if linha is None:
        return None, "usuario_inexistente"

    return {"id": linha[0], "nome": linha[1], "is_admin": bool(linha[2])}, None


# rotes protected by login and admin decorators

def login_required(view):
    """Só deixa passar quem tem um token válido. Os demais vão para o login."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        usuario, motivo = identificar_usuario()

        if usuario is None:
            destino = "/login?expirou=1" if motivo == "expirado" else "/login"
            resposta = redirect(destino)
            if motivo != "ausente":
                resposta.delete_cookie(COOKIE_NOME)  # clean the cookie if the token is invalid or expired
            return resposta

        g.usuario = usuario     # save the user in the global context for this request
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    # admin rotes are protected by login_required, so we can assume the user is logged in
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not g.usuario["is_admin"]:
            abort(403)          # logged in but not admin: forbidden
        return view(*args, **kwargs)
    return wrapped


def destino_do_usuario(usuario):
    """Admins vão para o painel; clientes comuns vão para a home."""
    return "/admin" if usuario["is_admin"] else "/home"


# Rotes

@app.route("/")
def index():
    # if the user is logged in, redirect to the appropriate page; otherwise, show the login page
    usuario, _ = identificar_usuario()
    if usuario:
        return redirect(destino_do_usuario(usuario))
    return render_template("Login.html")


@app.route("/home")
@login_required
def home():
    return render_template("index.html", usuario=g.usuario)


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        # hash the password before storing it in the database
        password_hash = generate_password_hash(password)

        try:
            executar(
                "INSERT INTO clientes (nome, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, password_hash)
            )
        except mysql.connector.IntegrityError:
            # name and email must be unique; if they are already registered, show an error message
            return render_template(
                "Cadastro.html", error="Username or Email already registered."
            )

        return redirect("/login")

    return render_template("Cadastro.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["name"]
        password = request.form["password"]

        linha = buscar_um(
            "SELECT id, nome, password_hash, is_admin FROM clientes WHERE nome = %s",
            (name,)
        )

        # the password is checked against the hash stored in the database; this way we don't reveal to attackers which names are registered.
        if linha and check_password_hash(linha[2], password):
            usuario = {"id": linha[0], "nome": linha[1], "is_admin": bool(linha[3])}

            # create a response that redirects the user to the appropriate page and sets a cookie with the token
            resposta = redirect(destino_do_usuario(usuario))
            resposta.set_cookie(
                COOKIE_NOME,
                criar_token(usuario["id"]),
                max_age=TOKEN_HORAS * 3600,  # clear the cookie after the token expires (in seconds)
                httponly=True,   # javascript cannot read the cookie (mitigates XSS attacks)
                samesite="Lax",  # the cookie is sent only for same-site requests (mitigates CSRF attacks) 
                secure=COOKIE_SECURE,
            )
            return resposta

        return render_template("Login.html", error="Username or password incorrect.")

    # if the user is redirected to the login page due to an expired token, show a message; otherwise, no error message is shown.
    erro = "Session expired. Please log in again." if request.args.get("expirou") else None
    return render_template("Login.html", error=erro)


@app.route("/logout")
def logout():
    # exiting the session is done by deleting the cookie; the token will expire on its own after a while.
    resposta = redirect("/login")
    resposta.delete_cookie(COOKIE_NOME)
    return resposta


@app.route("/admin")           
@admin_required                
def admin():
    return render_template("admin.html", usuario=g.usuario)


# admin promotion

def promover_admin():
    admin_name = os.getenv("ADMIN_NAME")
    if not admin_name:
        return
    executar("UPDATE clientes SET is_admin = 1 WHERE nome = %s", (admin_name,))

promover_admin()

if __name__ == "__main__":
    
    app.run(debug=True)     # em produção: tire o debug=True e use gunicorn