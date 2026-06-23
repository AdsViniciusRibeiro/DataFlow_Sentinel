from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.config import configuracoes
from app.database import ModeloBase, motor


@asynccontextmanager
async def ciclo_vida(_: FastAPI):
    ModeloBase.metadata.create_all(bind=motor)
    yield


app = FastAPI(
    title=configuracoes.nome_app,
    version=configuracoes.versao_app,
    description=(
        "Plataforma demonstrativa para ingestao, conciliacao "
        "e monitoramento da qualidade de dados."
    ),
    lifespan=ciclo_vida,
)
app.include_router(router, prefix="/api/v1")
