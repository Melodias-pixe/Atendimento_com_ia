import os
import jwt
from functools import wraps
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from flask import request, redirect, abort, url_for, g

from database.db import buscar_um

load_dotenv()


SECRET_KEY = os.environ["SECRET_KEY"]
DB_SEARCH_ADM = os.environ["DB_SEARCH_ADM"]

ALGORITMO = "HS256"
TOKEN_HORAS = 1
COOKIE_NOME = "token_navegator"
COOKIE_SECURE = os.getenv("COOKIE_SECURE") == "1"


def criar_token(user_id):
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": agora,
        "exp": agora + timedelta(hours=TOKEN_HORAS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITMO)


def identificar_usuario():
    token = request.cookies.get(COOKIE_NOME)
    if not token:
        return None, "ausente"

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITMO],
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        return None, "expirado"
    except jwt.InvalidTokenError:
        return None, "invalido"

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        return None, "invalido"

    # expected columns from DB_SEARCH_ADM: (id, name, admin, active)
    linha = buscar_um(DB_SEARCH_ADM, (user_id,))
    if linha is None:
        return None, "usuario_inexistente"

    if not bool(linha[3]):
        return None, "inativo"

    return {
        "id": linha[0],
        "name": linha[1],
        "is_admin": bool(linha[2]),
        "active": bool(linha[3]),
    }, None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        usuario, motivo = identificar_usuario()

        if usuario is None:
            destino = url_for("auth.login", expirou=1) if motivo == "expirado" else url_for("auth.login")
            resposta = redirect(destino)
            if motivo != "ausente":
                resposta.delete_cookie(COOKIE_NOME)   # clear the bad token
            return resposta

        g.usuario = usuario
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not g.usuario["is_admin"]:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def destino_do_usuario(usuario):
    return url_for("admin.dashboard") if usuario["is_admin"] else url_for("auth.home")
