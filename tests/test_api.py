import os
from pathlib import Path
import unittest

os.environ["DATABASE_URL"] = "sqlite://"

from fastapi.testclient import TestClient

from app.config import configuracoes
from app.main import app


class ApiTest(unittest.TestCase):
    def setUp(self):
        object.__setattr__(configuracoes, "diretorio_dados", Path("data/samples"))
        self.contexto_cliente = TestClient(app)
        self.cliente = self.contexto_cliente.__enter__()

    def tearDown(self):
        self.contexto_cliente.__exit__(None, None, None)

    def test_endpoint_saude(self):
        resposta = self.cliente.get("/api/v1/health")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["status"], "ok")

    def test_executa_pipeline(self):
        resposta = self.cliente.post("/api/v1/pipelines/sales/run")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["issues_found"], 6)


if __name__ == "__main__":
    unittest.main()
