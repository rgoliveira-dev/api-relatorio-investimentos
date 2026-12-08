import pytest


def test_relatorio_carteira_vazia_devolve_zeros(client):
    """Carteira vazia é estado válido: 200 com zeros, sem divisão por zero."""
    resposta = client.get("/relatorio")
    assert resposta.status_code == 200
    assert resposta.json() == {
        "por_tipo": [],
        "total_aquisicao": 0,
        "total_atual": 0,
        "lucro": 0,
        "percentual_retorno": 0,
    }


def test_relatorio_agrega_por_tipo_com_lucro_e_prejuizo(client):
    carteira = [
        {"nome": "Tesouro Selic", "tipo": "renda_fixa", "valor_aquisicao": 1000.0, "valor_atual": 1100.0},
        {"nome": "CDB Banco X", "tipo": "renda_fixa", "valor_aquisicao": 500.0, "valor_atual": 550.0},
        {"nome": "PETR4", "tipo": "acao", "valor_aquisicao": 2000.0, "valor_atual": 1800.0},
        {"nome": "HGLG11", "tipo": "fii", "valor_aquisicao": 1500.0, "valor_atual": 1650.0},
    ]
    for item in carteira:
        assert client.post("/investimentos", json=item).status_code == 201

    corpo = client.get("/relatorio").json()

    assert corpo["total_aquisicao"] == 5000.0
    assert corpo["total_atual"] == 5100.0
    assert corpo["lucro"] == 100.0
    assert corpo["percentual_retorno"] == 2.0

    por_tipo = {linha["tipo"]: linha for linha in corpo["por_tipo"]}
    assert set(por_tipo) == {"renda_fixa", "acao", "fii"}
    assert por_tipo["renda_fixa"]["quantidade"] == 2
    assert por_tipo["renda_fixa"]["total_aquisicao"] == pytest.approx(1500.0)
    assert por_tipo["renda_fixa"]["total_atual"] == pytest.approx(1650.0)
    assert por_tipo["acao"]["total_atual"] == pytest.approx(1800.0)


def test_relatorio_reflete_remocao(client):
    resposta = client.post(
        "/investimentos",
        json={"nome": "PETR4", "tipo": "acao", "valor_aquisicao": 100.0, "valor_atual": 80.0},
    )
    client.delete(f"/investimentos/{resposta.json()['id']}")

    corpo = client.get("/relatorio").json()
    assert corpo["por_tipo"] == []
    assert corpo["total_aquisicao"] == 0
