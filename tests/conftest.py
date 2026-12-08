import pytest
from fastapi.testclient import TestClient

import database


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Cliente de teste com um banco SQLite novo e isolado para cada teste.

    O banco real (investimentos.db) nunca é tocado: o caminho do banco é
    trocado por um arquivo temporário antes de a aplicação ser importada.
    """
    monkeypatch.setattr(database, "NOME_BANCO", str(tmp_path / "teste.db"))
    import main  # importado aqui para usar o banco temporário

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
