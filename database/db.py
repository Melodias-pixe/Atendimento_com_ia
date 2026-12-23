import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def conectar():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "usuarios"),
    )


def buscar_um(sql, params=()):
    """Run a SELECT and return the first row (or None if there is none)."""
    conn = conectar()
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.fetchone()
        finally:
            cursor.close()
    finally:
        conn.close()            # always closes, even if an error happens


def executar(sql, params=()):
    """Run an INSERT/UPDATE and commit. Without the commit nothing is saved."""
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
