def test_home(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "message" in resposta.json()


def test_sobre(client):
    resposta = client.get("/sobre")
    assert resposta.status_code == 200
    assert resposta.json()["projeto"] == "API do relatório de investimentos"


def test_lista_vazia(client):
    resposta = client.get("/investimentos")
    assert resposta.status_code == 200
    assert resposta.json() == []


def test_criar_investimento_devolve_201_e_id(client, investimento):
    resposta = client.post("/investimentos", json=investimento)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] == 1
    assert corpo["nome"] == investimento["nome"]


def test_criar_investimento_invalido_devolve_422(client):
    resposta = client.post("/investimentos", json={"nome": "Sem valores"})
    assert resposta.status_code == 422


def test_criar_com_valor_nao_numerico_devolve_422(client, investimento):
    investimento["valor_atual"] = "muito"
    resposta = client.post("/investimentos", json=investimento)
    assert resposta.status_code == 422


def test_buscar_por_id(client, investimento):
    novo_id = client.post("/investimentos", json=investimento).json()["id"]
    resposta = client.get(f"/investimentos/{novo_id}")
    assert resposta.status_code == 200
    assert resposta.json() == {"id": novo_id, **investimento}


def test_buscar_inexistente_devolve_404(client):
    resposta = client.get("/investimentos/999")
    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Investimento não encontrado"


def test_filtro_por_tipo(client, investimento):
    client.post("/investimentos", json=investimento)
    client.post("/investimentos", json={**investimento, "nome": "PETR4", "tipo": "acao"})

    resposta = client.get("/investimentos", params={"tipo": "acao"})
    assert resposta.status_code == 200
    nomes = [item["nome"] for item in resposta.json()]
    assert nomes == ["PETR4"]


def test_atualizar_investimento(client, investimento):
    novo_id = client.post("/investimentos", json=investimento).json()["id"]
    alterado = {**investimento, "valor_atual": 1250.0}

    resposta = client.put(f"/investimentos/{novo_id}", json=alterado)
    assert resposta.status_code == 200
    assert client.get(f"/investimentos/{novo_id}").json()["valor_atual"] == 1250.0


def test_atualizar_inexistente_devolve_404(client, investimento):
    resposta = client.put("/investimentos/999", json=investimento)
    assert resposta.status_code == 404


def test_remover_investimento(client, investimento):
    novo_id = client.post("/investimentos", json=investimento).json()["id"]

    resposta = client.delete(f"/investimentos/{novo_id}")
    assert resposta.status_code == 204
    assert client.get(f"/investimentos/{novo_id}").status_code == 404


def test_remover_inexistente_devolve_404(client):
    resposta = client.delete("/investimentos/999")
    assert resposta.status_code == 404


def test_listagem_mantem_ordem_de_cadastro_apos_atualizacao(client, investimento):
    """No Postgres, um UPDATE muda a posição física da linha; a listagem usa ORDER BY id."""
    for nome in ["A", "B", "C"]:
        client.post("/investimentos", json={**investimento, "nome": nome})
    client.put("/investimentos/1", json={**investimento, "nome": "A", "valor_atual": 1.0})

    nomes = [item["nome"] for item in client.get("/investimentos").json()]
    assert nomes == ["A", "B", "C"]
