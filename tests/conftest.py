import os

import pytest
from fastapi.testclient import TestClient

import database

# Para rodar a suíte também contra um Postgres de verdade:
#   TEST_POSTGRES_URL=postgresql://usuario:senha@localhost:5432/banco pytest
URL_POSTGRES_TESTE = os.environ.get("TEST_POSTGRES_URL")
BANCOS = ["sqlite"] + (["postgres"] if URL_POSTGRES_TESTE else [])


@pytest.fixture(params=BANCOS)
def client(request, tmp_path, monkeypatch):
    """Cliente de teste com um banco novo e isolado para cada teste.

    No SQLite, o banco real (investimentos.db) nunca é tocado: o caminho do
    banco é trocado por um arquivo temporário antes de a aplicação ser
    importada. No Postgres, a tabela é apagada e recriada a cada teste.
    """
    if request.param == "postgres":
        monkeypatch.setattr(database, "URL_POSTGRES", URL_POSTGRES_TESTE)
        conexao = database.conectar()
        conexao.cursor().execute("DROP TABLE IF EXISTS investimentos")
        conexao.commit()
        conexao.close()
    else:
        monkeypatch.setattr(database, "URL_POSTGRES", None)
        monkeypatch.setattr(database, "NOME_BANCO", str(tmp_path / "teste.db"))
    import main  # importado aqui para usar o banco do teste

    database.criar_tabela()
    with TestClient(main.app) as cliente:
        yield cliente


@pytest.fixture
def investimento():
    return {
        "nome": "Tesouro Selic 2029",
        "tipo": "renda_fixa",
        "valor_aquisicao": 1000.0,
        "valor_atual": 1100.0,
    }
