from pathlib import Path
import unittest

from app.pipelines.sales_pipeline import PipelineQualidadeVendas


class PipelineQualidadeVendasTest(unittest.TestCase):
    def setUp(self):
        self.pipeline = PipelineQualidadeVendas(Path("data/samples"))

    def test_processa_todos_os_registros(self):
        registros_processados, _ = self.pipeline.executar()
        self.assertEqual(registros_processados, 14)

    def test_detecta_regras_de_qualidade_esperadas(self):
        _, problemas = self.pipeline.executar()
        regras = {problema["rule_code"] for problema in problemas}

        self.assertEqual(
            regras,
            {
                "DUPLICATE_CUSTOMER",
                "INVALID_CUSTOMER_DATA",
                "CUSTOMER_NOT_FOUND",
                "PAYMENT_NOT_FOUND",
                "PAYMENT_VALUE_MISMATCH",
            },
        )
        self.assertEqual(len(problemas), 6)


if __name__ == "__main__":
    unittest.main()
