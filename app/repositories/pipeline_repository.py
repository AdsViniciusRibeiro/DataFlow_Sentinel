from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import ExecucaoPipeline, ProblemaQualidade


class RepositorioPipeline:
    def __init__(self, db: Session):
        self.db = db

    ##Grava a execução no banco de dados source_name e status os demais vem como default.
    def criar_execucao(self, nome_origem: str) -> ExecucaoPipeline:
        execucao = ExecucaoPipeline(source_name=nome_origem, status="running")
        self.db.add(execucao)
        self.db.commit()
        self.db.refresh(execucao)
        return execucao

    def concluir_execucao(
        self,
        execucao: ExecucaoPipeline,
        registros_processados: int,
        problemas: list[dict[str, str]],
    ) -> ExecucaoPipeline:
        for problema in problemas:
            self.db.add(ProblemaQualidade(run_id=execucao.id, **problema))
        
        execucao.status = "completed"
        execucao.finished_at = datetime.now(UTC)
        execucao.records_processed = registros_processados
        execucao.issues_found = len(problemas)
        self.db.commit()
        self.db.refresh(execucao)
        return execucao

    def falhar_execucao(
        self, execucao: ExecucaoPipeline, mensagem: str
    ) -> ExecucaoPipeline:
        execucao.status = "failed"
        execucao.finished_at = datetime.now(UTC)
        execucao.error_message = mensagem
        self.db.commit()
        self.db.refresh(execucao)
        return execucao

    def listar_execucoes(self) -> list[ExecucaoPipeline]:
        consulta = select(ExecucaoPipeline).order_by(ExecucaoPipeline.started_at.desc())
        return list(self.db.scalars(consulta))

    def buscar_execucao(self, id_execucao: int) -> ExecucaoPipeline | None:
        return self.db.get(ExecucaoPipeline, id_execucao)

    def resumo_qualidade(self) -> list[dict[str, str | int]]:
        consulta = (
            select(
                ProblemaQualidade.rule_code,
                ProblemaQualidade.severity,
                func.count(ProblemaQualidade.id).label("total"),
            )
            .group_by(ProblemaQualidade.rule_code, ProblemaQualidade.severity)
            .order_by(func.count(ProblemaQualidade.id).desc())
        )
        return [
            {
                "rule_code": linha.rule_code,
                "severity": linha.severity,
                "total": linha.total,
            }
            for linha in self.db.execute(consulta)
        ]
