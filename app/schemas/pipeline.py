from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RespostaProblemaQualidade(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_code: str
    severity: str
    entity_type: str
    entity_id: str
    description: str


class RespostaExecucaoPipeline(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    source_name: str
    started_at: datetime
    finished_at: datetime | None
    records_processed: int
    issues_found: int
    error_message: str | None


class DetalheExecucaoPipeline(RespostaExecucaoPipeline):
    issues: list[RespostaProblemaQualidade]


class ResumoQualidadeResposta(BaseModel):
    rule_code: str
    severity: str
    total: int
