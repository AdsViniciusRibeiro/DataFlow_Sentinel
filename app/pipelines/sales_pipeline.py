from pathlib import Path

import pandas as pd


ARQUIVOS_OBRIGATORIOS = ("customers.csv", "sales.csv", "payments.csv")


class PipelineQualidadeVendas:
    def __init__(self, diretorio_dados: Path):
        self.diretorio_dados = diretorio_dados

    def executar(self) -> tuple[int, list[dict[str, str]]]:
        self._validar_arquivos()
        clientes = pd.read_csv(self.diretorio_dados / "customers.csv", dtype=str)
        vendas = pd.read_csv(self.diretorio_dados / "sales.csv")
        pagamentos = pd.read_csv(self.diretorio_dados / "payments.csv")

        vendas["sale_id"] = vendas["sale_id"].astype(str)
        vendas["customer_id"] = vendas["customer_id"].astype(str)
        pagamentos["sale_id"] = pagamentos["sale_id"].astype(str)

        problemas: list[dict[str, str]] = []
        problemas.extend(self._clientes_duplicados(clientes))
        problemas.extend(self._dados_cliente_invalidos(clientes))
        problemas.extend(self._vendas_sem_cliente(vendas, clientes))
        problemas.extend(self._vendas_sem_pagamento(vendas, pagamentos))
        problemas.extend(self._divergencia_valor_pagamento(vendas, pagamentos))

        registros_processados = len(clientes) + len(vendas) + len(pagamentos)
        return registros_processados, problemas

    def _validar_arquivos(self) -> None:
        ausentes = [
            nome_arquivo
            for nome_arquivo in ARQUIVOS_OBRIGATORIOS
            if not (self.diretorio_dados / nome_arquivo).exists()
        ]
        if ausentes:
            raise FileNotFoundError(
                f"Arquivos obrigatorios ausentes: {', '.join(ausentes)}"
            )

    @staticmethod
    def _problema(
        codigo_regra: str,
        severidade: str,
        tipo_entidade: str,
        id_entidade: str,
        descricao: str,
    ) -> dict[str, str]:
        return {
            "rule_code": codigo_regra,
            "severity": severidade,
            "entity_type": tipo_entidade,
            "entity_id": id_entidade,
            "description": descricao,
        }

    def _clientes_duplicados(self, clientes: pd.DataFrame) -> list[dict[str, str]]:
        email_normalizado = clientes["email"].str.strip().str.lower()
        duplicados = clientes[email_normalizado.duplicated(keep=False)]
        return [
            self._problema(
                "DUPLICATE_CUSTOMER",
                "medium",
                "customer",
                str(linha.customer_id),
                f"Email duplicado: {linha.email}",
            )
            for linha in duplicados.itertuples()
        ]

    def _dados_cliente_invalidos(self, clientes: pd.DataFrame) -> list[dict[str, str]]:
        invalidos = clientes[
            clientes["name"].isna()
            | clientes["name"].str.strip().eq("")
            | clientes["email"].isna()
            | ~clientes["email"].str.contains("@", na=False)
        ]
        return [
            self._problema(
                "INVALID_CUSTOMER_DATA",
                "high",
                "customer",
                str(linha.customer_id),
                "Nome ou email obrigatorio esta invalido.",
            )
            for linha in invalidos.itertuples()
        ]

    def _vendas_sem_cliente(self, vendas: pd.DataFrame, clientes: pd.DataFrame) -> list[dict[str, str]]:
        clientes_conhecidos = set(clientes["customer_id"])
        invalidas = vendas[~vendas["customer_id"].isin(clientes_conhecidos)]
        return [
            self._problema(
                "CUSTOMER_NOT_FOUND",
                "high",
                "sale",
                linha.sale_id,
                f"Cliente {linha.customer_id} nao encontrado.",
            )
            for linha in invalidas.itertuples()
        ]

    def _vendas_sem_pagamento(
        self, vendas: pd.DataFrame, pagamentos: pd.DataFrame
    ) -> list[dict[str, str]]:
        vendas_pagas = set(pagamentos["sale_id"])
        invalidas = vendas[~vendas["sale_id"].isin(vendas_pagas)]
        return [
            self._problema(
                "PAYMENT_NOT_FOUND",
                "high",
                "sale",
                linha.sale_id,
                "Venda sem pagamento correspondente.",
            )
            for linha in invalidas.itertuples()
        ]

    def _divergencia_valor_pagamento(
        self, vendas: pd.DataFrame, pagamentos: pd.DataFrame
    ) -> list[dict[str, str]]:
        comparacao = vendas.merge(
            pagamentos, on="sale_id", how="inner", suffixes=("_sale", "_payment")
        )
        divergentes = comparacao[
            (comparacao["amount_sale"] - comparacao["amount_payment"]).abs() > 0.01
        ]
        return [
            self._problema(
                "PAYMENT_VALUE_MISMATCH",
                "medium",
                "sale",
                linha.sale_id,
                (
                    f"Venda no valor de {linha.amount_sale:.2f}, "
                    f"pagamento de {linha.amount_payment:.2f}."
                ),
            )
            for linha in divergentes.itertuples()
        ]
