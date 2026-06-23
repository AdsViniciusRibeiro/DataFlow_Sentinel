from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import configuracoes
from app.database import obter_db
from app.repositories.pipeline_repository import RepositorioPipeline
from app.schemas.pipeline import (
    DetalheExecucaoPipeline,
    RespostaExecucaoPipeline,
    ResumoQualidadeResposta,
)
from app.services.pipeline_service import ServicoPipeline

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "service": configuracoes.nome_app}


@router.post(
    "/pipelines/sales/run",
    response_model=DetalheExecucaoPipeline,
    status_code=status.HTTP_201_CREATED,
)
def executar_pipeline_vendas(db: Session = Depends(obter_db)):
    try:
        return ServicoPipeline(db).executar_pipeline_vendas(
            configuracoes.diretorio_dados
        )
    except FileNotFoundError as erro:
        raise HTTPException(status_code=422, detail=str(erro)) from erro


@router.get("/runs", response_model=list[RespostaExecucaoPipeline])
def listar_execucoes(db: Session = Depends(obter_db)):
    return RepositorioPipeline(db).listar_execucoes()


@router.get("/runs/{id_execucao}", response_model=DetalheExecucaoPipeline)
def buscar_execucao(id_execucao: int, db: Session = Depends(obter_db)):
    execucao = RepositorioPipeline(db).buscar_execucao(id_execucao)
    if execucao is None:
        raise HTTPException(status_code=404, detail="Execucao nao encontrada.")
    return execucao


@router.get(
    "/quality/summary", response_model=list[ResumoQualidadeResposta]
)
def resumo_qualidade(db: Session = Depends(obter_db)):
    return RepositorioPipeline(db).resumo_qualidade()
