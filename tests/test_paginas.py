def test_raiz_no_navegador_mostra_pagina_inicial(client):
    resposta = client.get("/", headers={"Accept": "text/html,application/xhtml+xml"})
    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("text/html")
    assert "API Relatório de Investimentos" in resposta.text
    assert 'href="/docs"' in resposta.text
    assert "{{AVISO}}" not in resposta.text

    # O LinkedIn não pede HTML no Accept; sem isso ele recebia o JSON e o link ficava sem prévia.
    robo = client.get("/", headers={"Accept": "*/*", "User-Agent": "LinkedInBot/1.0"})
    assert robo.headers["content-type"].startswith("text/html")
    assert 'property="og:image"' in robo.text


def test_raiz_para_clientes_de_api_continua_json(client):
    resposta = client.get("/", headers={"Accept": "application/json"})
    assert resposta.json() == {"message": "Minha primeira API rodando!"}


def test_docs_com_tema_e_arquivos_estaticos(client):
    pagina = client.get("/docs")
    assert pagina.status_code == 200
    assert "/static/docs.css" in pagina.text

    for caminho in ["/static/docs.css", "/static/inicio.css", "/static/favicon.svg", "/static/og.png"]:
        assert client.get(caminho).status_code == 200, caminho
