from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base
from sqlalchemy_utils.types import ChoiceType
from database.db import conectar


# Create the SQLAlchemy engine and base class
engine = conectar()
# Base criation
Base = declarative_base()
# Create the tables in the database

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column("id",Integer, primary_key=True, autoincrement=True)
    name = Column("name",String(100), nullable=False)
    email = Column("email",String(100), unique=True, nullable=False)
    password_hash = Column("password_hash",String(255), nullable=False)
    admin = Column("admin",Boolean, default=False)
    active = Column("active",Boolean, default=True)

    def __init__(self, name, email, password_hash, admin=False, active=True):
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.admin = admin
        self.active = active

class Pedido(Base):
    __tablename__ = "pedidos"

    Status_pedido = (
        ("ENVIADO!", "ENVIADO!"),
        ("EM PROCESSAMENTO", "EM PROCESSAMENTO"),
        ("ENTREGUE", "ENTREGUE"),
    )

    id = Column("id",Integer, primary_key=True, autoincrement=True)
    usuario = Column("usuario", ForeignKey("usuarios.id"), nullable=False)
    status = Column("status", ChoiceType(choices = Status_pedido), nullable=False)
    email = Column("email",String(100), nullable=False)
    assunto = Column("assunto",String(100), nullable=False)
    mensagem = Column("mensagem",String(255), nullable=False)


    def __init__(self, usuario, status="ENVIADO!" , email=None, assunto=None, mensagem=None):
        self.usuario = usuario
        self.status = status
        self.email = email
        self.assunto = assunto
        self.mensagem = mensagem
