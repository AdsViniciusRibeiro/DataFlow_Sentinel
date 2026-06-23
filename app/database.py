from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import configuracoes


class ModeloBase(DeclarativeBase):
    pass


usa_sqlite = configuracoes.url_banco.startswith("sqlite")
argumentos_conexao = {"check_same_thread": False} if usa_sqlite else {}
opcoes_motor = (
    {"poolclass": StaticPool}
    if configuracoes.url_banco in {"sqlite://", "sqlite:///:memory:"}
    else {}
)

motor = create_engine(
    configuracoes.url_banco,
    connect_args=argumentos_conexao,
    **opcoes_motor,
)
SessaoLocal = sessionmaker(bind=motor, autoflush=False, expire_on_commit=False)


def obter_db():
    db = SessaoLocal()
    try:
        yield db
    finally:
        db.close()
