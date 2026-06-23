from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Configuracoes:
    nome_app: str = "DataFlow Sentinel"
    versao_app: str = "0.1.0"
    url_banco: str = os.getenv(
        "DATABASE_URL", "sqlite:///./dataflow_sentinel.db"
    )
    diretorio_dados: Path = Path(os.getenv("DATA_DIR", "./data/samples"))


configuracoes = Configuracoes()
