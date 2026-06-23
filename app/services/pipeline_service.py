from pathlib import Path

from sqlalchemy.orm import Session

from app.pipelines.sales_pipeline import PipelineQualidadeVendas
from app.repositories.pipeline_repository import RepositorioPipeline


class ServicoPipeline:
    def __init__(self, db: Session):
        self.repositorio = RepositorioPipeline(db)

    def executar_pipeline_vendas(self, diretorio_dados: Path):
        execucao = self.repositorio.criar_execucao(nome_origem="sample-sales")
        try:
            registros_processados, problemas = PipelineQualidadeVendas(
                diretorio_dados
            ).executar()
            return self.repositorio.concluir_execucao(
                execucao, registros_processados, problemas
            )
        except Exception as erro:
            self.repositorio.falhar_execucao(execucao, str(erro))
            raise
