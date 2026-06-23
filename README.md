# DataFlow Sentinel

Plataforma de qualidade e integracao de dados criada para demonstrar uma
aplicacao pratica de Python, SQL, ETL, APIs, arquitetura em camadas e analytics.

O projeto simula a conciliacao de dados descentralizados de clientes, vendas e
pagamentos. A cada execucao, o pipeline identifica inconsistencias, persiste o
historico e disponibiliza indicadores por API e dashboard.

## Problema de negocio

Empresas frequentemente recebem informacoes de planilhas, sistemas legados e
meios de pagamento diferentes. Sem uma camada de qualidade, surgem clientes
duplicados, vendas sem pagamento e divergencias financeiras.

O DataFlow Sentinel automatiza essa verificacao e cria rastreabilidade para cada
execucao.

## Funcionalidades

- Ingestao de arquivos CSV com pandas
- Validacao de qualidade por regras de negocio
- Conciliacao entre vendas e pagamentos
- Historico de execucoes e problemas encontrados
- API REST documentada automaticamente
- Dashboard com metricas e graficos
- SQLite para desenvolvimento e PostgreSQL via Docker
- Testes automatizados do pipeline e da API
- Integracao continua com GitHub Actions

## Regras implementadas

| Regra | Descricao | Severidade |
|---|---|---|
| `DUPLICATE_CUSTOMER` | Clientes com o mesmo email | Media |
| `INVALID_CUSTOMER_DATA` | Nome ou email invalido | Alta |
| `CUSTOMER_NOT_FOUND` | Venda vinculada a cliente inexistente | Alta |
| `PAYMENT_NOT_FOUND` | Venda sem pagamento | Alta |
| `PAYMENT_VALUE_MISMATCH` | Valor pago diferente da venda | Media |

## Arquitetura

```mermaid
flowchart LR
    A[CSV: clientes, vendas e pagamentos] --> B[Pipeline pandas]
    B --> C[Regras de qualidade]
    C --> D[(SQLite ou PostgreSQL)]
    D --> E[FastAPI]
    E --> F[Streamlit]
```

```text
app/
|-- api/            # Endpoints HTTP
|-- models/         # Entidades SQLAlchemy
|-- pipelines/      # Ingestao, transformacao e validacao
|-- repositories/   # Persistencia
|-- schemas/        # Contratos da API
`-- services/       # Casos de uso
```

## Execucao local

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Caso as dependencias ja estejam instaladas globalmente, atualize o ambiente para
evitar conflitos entre FastAPI, Streamlit e Starlette:

```powershell
pip install --upgrade -r requirements.txt
```

Inicie a API:

```powershell
uvicorn app.main:app --reload
```

Acesse:

- Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

Em outro terminal, inicie o dashboard:

```powershell
streamlit run dashboard/app.py
```

Dashboard: http://localhost:8501

## Execucao com Docker

```powershell
docker compose up --build
```

O Docker Compose inicia API, dashboard e PostgreSQL em containers isolados.

Acesse:

- Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health
- Dashboard: http://localhost:8501

Para parar os containers:

```powershell
docker compose down
```

## Testes

```powershell
python -m unittest discover -v
```

Ou, depois de instalar as dependencias:

```powershell
pytest
```

## Endpoints principais

| Metodo | Endpoint | Finalidade |
|---|---|---|
| `GET` | `/api/v1/health` | Verifica a disponibilidade |
| `POST` | `/api/v1/pipelines/sales/run` | Executa o pipeline |
| `GET` | `/api/v1/runs` | Lista as execucoes |
| `GET` | `/api/v1/runs/{id}` | Exibe detalhes e problemas |
| `GET` | `/api/v1/quality/summary` | Resume problemas por regra |

## Proximas evolucoes

- Upload de Excel e arquivos de layouts diferentes
- Agendamento de pipelines
- Autenticacao e perfis de acesso
- Alertas de qualidade por email ou webhook
- Deteccao de anomalias com Machine Learning
- Dashboard analitico em Power BI

## Objetivo profissional

Este projeto conecta experiencia em desenvolvimento de sistemas com engenharia
e analise de dados. Ele demonstra organizacao em camadas, integracao de fontes,
modelagem, regras de negocio, qualidade de dados, visualizacao e automacao.
