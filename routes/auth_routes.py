import os
import mysql.connector
from dotenv import load_dotenv
from flask import Blueprint, render_template, request, redirect, url_for, g
from werkzeug.security import check_password_hash, generate_password_hash
from database.db import buscar_um, executar
from auth import (
    criar_token, identificar_usuario, login_required, destino_do_usuario,
    COOKIE_NOME, TOKEN_HORAS, COOKIE_SECURE,
)

load_dotenv()

DB_INSERT_CLIENTE = os.environ["DB_INSERT_CLIENTE"]
DB_SEARCH_CLIENTE = os.environ["DB_SEARCH_CLIENTE"]

auth_bp = Blueprint("auth", __name__, url_prefix="/routes")  # prefix for all routes in this blueprint


@auth_bp.route("/")
def index():
    # logged in -> go to the right page; otherwise show the login page
    usuario, _ = identificar_usuario()
    if usuario:
        return redirect(destino_do_usuario(usuario))
    return render_template("Login.html")


@auth_bp.route("/home")
@login_required
def home():
    return render_template("index.html", usuario=g.usuario)


@auth_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        if len(password) < 8:
            return render_template(
                "Cadastro.html", digitos="Password must be at least 8 characters long."
            )

        # never store the plain password: the hash cannot be reversed
        password_hash = generate_password_hash(password)

        try:
            # inserts (name, email, password_hash) with default admin=False, active=True
            executar(DB_INSERT_CLIENTE, (name, email, password_hash))
        except mysql.connector.IntegrityError:
            # email is UNIQUE in the table
            return render_template(
                "Cadastro.html", error="Email already registered."
            )

        return redirect(url_for("auth.login"))

    return render_template("Cadastro.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["name"]
        password = request.form["password"]

        # expected columns from DB_SEARCH_CLIENTE: (id, name, password_hash, admin, active)
        linha = buscar_um(DB_SEARCH_CLIENTE, (name,))

        # same message for "user does not exist" and "wrong password", so
        # attackers cannot discover which names are registered
        if linha and check_password_hash(linha[2], password):
            if not bool(linha[4]):
                return render_template("Login.html", error="This account is inactive.")

            usuario = {
                "id": linha[0],
                "name": linha[1],
                "is_admin": bool(linha[3]),
                "active": bool(linha[4]),
            }

            # redirect to the right page and hand the token over in a cookie
            resposta = redirect(destino_do_usuario(usuario))
            resposta.set_cookie(
                COOKIE_NOME,
                criar_token(usuario["id"]),
                max_age=TOKEN_HORAS * 3600,  # cookie disappears when the token expires
                httponly=True,   # JavaScript cannot read the cookie (mitigates XSS)
                samesite="Lax",  # not sent on requests from other sites (mitigates CSRF)
                secure=COOKIE_SECURE,
            )
            return resposta

        return render_template("Login.html", error="Username or password incorrect.")

    # reached here because the token expired? show a message
    erro = "Session expired. Please log in again." if request.args.get("expirou") else None
    return render_template("Login.html", error=erro)


@auth_bp.route("/logout")
def logout():
    # logging out = deleting the cookie (the token itself lives until it expires)
    resposta = redirect(url_for("auth.login"))
    resposta.delete_cookie(COOKIE_NOME)
    return resposta
