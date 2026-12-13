import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from models import Investimento
import database
from database import conectar, criar_tabela

PASTA_STATIC = Path(__file__).parent / "static"

if database.URL_POSTGRES:
    AVISO_DADOS = (
        "Os dados ficam em um banco Postgres compartilhado. Como esta é uma demonstração "
        "pública, outras pessoas podem estar testando ao mesmo tempo."
    )
elif os.environ.get("VERCEL"):
    AVISO_DADOS = (
        "Modo demonstração: ainda sem banco compartilhado, os dados podem sumir "
        "ou variar entre uma requisição e outra."
    )
else:
    AVISO_DADOS = "Os dados ficam em SQLite, no arquivo investimentos.db."

DESCRICAO = """
API REST que registra uma carteira de investimentos e devolve um **relatório calculado**:
totais, lucro ou prejuízo e percentual de retorno, por tipo de ativo e da carteira inteira.

### Como testar em 3 passos

1. Abra **POST /investimentos**, clique em **Try it out** e depois em **Execute**. O corpo já vem preenchido com um exemplo.
2. Repita com outros ativos: troque o `nome`, o `tipo` (`acao`, `fii`, `renda_fixa`...) e os valores. Vale registrar um com prejuízo.
3. Abra **GET /relatorio** e clique em **Execute** para ver a carteira consolidada.

{aviso}

Feito por **Rodrigo Guimarães Oliveira** com Python, FastAPI, Pydantic, SQLite e Postgres ·
[Página inicial](/) ·
[Portfólio](https://rgoliveira-dev.github.io/) ·
[Código no GitHub](https://github.com/rgoliveira-dev/api-relatorio-investimentos)
""".format(aviso=AVISO_DADOS)

PAGINA_INICIAL = (PASTA_STATIC / "inicio.html").read_text(encoding="utf-8").replace("{{AVISO}}", AVISO_DADOS)

TAGS = [
    {"name": "Investimentos", "description": "Cadastro da carteira: criar, listar, buscar, atualizar e remover."},
    {"name": "Relatório", "description": "Carteira consolidada, calculada pelo banco a cada consulta."},
    {"name": "Sobre", "description": "Informações sobre a API."},
]

ERRO_404 = {404: {"description": "Investimento não encontrado"}}

EXEMPLO_RELATORIO = {
    200: {
        "description": "Carteira consolidada",
        "content": {
            "application/json": {
                "example": {
                    "por_tipo": [
                        {"tipo": "acao", "quantidade": 1, "total_aquisicao": 2000.0, "total_atual": 1800.0},
                        {"tipo": "renda_fixa", "quantidade": 2, "total_aquisicao": 1500.0, "total_atual": 1650.0},
                    ],
                    "total_aquisicao": 3500.0,
                    "total_atual": 3450.0,
                    "lucro": -50.0,
                    "percentual_retorno": -1.43,
                }
            }
        },
    }
}

app = FastAPI(
    title="API Relatório de Investimentos",
    description=DESCRICAO,
    version="1.0.0",
    openapi_tags=TAGS,
    docs_url=None,  # a página /docs é servida abaixo, com o tema do portfólio
)
app.mount("/static", StaticFiles(directory=PASTA_STATIC), name="static")
criar_tabela()  # garante que a tabela existe assim que o servidor sobe

@app.get("/docs", include_in_schema=False)
def documentacao():
    """Swagger UI com a identidade visual do portfólio (cores, fontes e favicon)."""
    pagina = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="API Relatório de Investimentos · Rodrigo Guimarães Oliveira",
        swagger_favicon_url="/static/favicon.svg",
        swagger_ui_parameters={
            "syntaxHighlight": {"theme": "nord"},
            "defaultModelsExpandDepth": 0,
            "docExpansion": "list",
            "displayRequestDuration": True,
            "tryItOutEnabled": True,
        },
    )
    html = pagina.body.decode("utf-8").replace(
        "</head>",
        '<link rel="stylesheet" href="/static/docs.css">\n'
        '<meta name="theme-color" content="#11151c">\n</head>',
    )
    return HTMLResponse(html)

# Robôs que montam a prévia de links (LinkedIn, WhatsApp etc.) nem sempre pedem HTML.
ROBOS_DE_PREVIA = ("linkedinbot", "facebookexternalhit", "twitterbot", "slackbot", "whatsapp", "telegrambot", "discordbot")

@app.get("/", tags=["Sobre"], summary="Boas-vindas")
def home(request: Request):
    # Quem abre o link no navegador vê a página inicial; quem chama a API recebe JSON.
    agente = request.headers.get("user-agent", "").lower()
    if "text/html" in request.headers.get("accept", "") or any(robo in agente for robo in ROBOS_DE_PREVIA):
        return HTMLResponse(PAGINA_INICIAL)
    return {"message": "Minha primeira API rodando!"}

@app.get("/sobre", tags=["Sobre"], summary="Sobre o autor e o projeto")
def sobre():
    return {
        "nome": "Rodrigo",
        "foco": "Engenharia de Software",
        "projeto": "API do relatório de investimentos"
    }

@app.get("/investimentos", tags=["Investimentos"], summary="Listar investimentos (filtro opcional por tipo)")
def listar_investimentos(tipo: str = None):
    conexao = conectar()
    cursor = conexao.cursor()
    if tipo:
        cursor.execute("SELECT * FROM investimentos WHERE tipo = ? ORDER BY id", (tipo,))
    else:
        cursor.execute("SELECT * FROM investimentos ORDER BY id")
    linhas = cursor.fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]

@app.get("/investimentos/{investimento_id}", tags=["Investimentos"], summary="Buscar um investimento", responses=ERRO_404)
def buscar_investimento(investimento_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM investimentos WHERE id = ?", (investimento_id,))
    linha = cursor.fetchone()
    conexao.close()
    if linha:
        return dict(linha)
    raise HTTPException(status_code=404, detail="Investimento não encontrado")

@app.post("/investimentos", status_code=201, tags=["Investimentos"], summary="Cadastrar um investimento")
def criar_investimento(investimento: Investimento):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        INSERT INTO investimentos (nome, tipo, valor_aquisicao, valor_atual)
        VALUES (?, ?, ?, ?)
    """, (investimento.nome, investimento.tipo, investimento.valor_aquisicao, investimento.valor_atual))
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return {"id": novo_id, **investimento.model_dump()}

@app.put("/investimentos/{investimento_id}", tags=["Investimentos"], summary="Atualizar um investimento", responses=ERRO_404)
def atualizar_investimento(investimento_id: int, investimento: Investimento):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        UPDATE investimentos SET nome = ?, tipo = ?, valor_aquisicao = ?, valor_atual = ?
        WHERE id = ?
    """, (investimento.nome, investimento.tipo, investimento.valor_aquisicao, investimento.valor_atual, investimento_id))
    conexao.commit()
    linhas_afetadas = cursor.rowcount
    conexao.close()
    if linhas_afetadas == 0:
        raise HTTPException(status_code=404, detail="Investimento não encontrado")
    return {"id": investimento_id, **investimento.model_dump()}

@app.delete("/investimentos/{investimento_id}", status_code=204, tags=["Investimentos"], summary="Remover um investimento", responses=ERRO_404)
def remover_investimento(investimento_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM investimentos WHERE id = ?", (investimento_id,))
    conexao.commit()
    linhas_afetadas = cursor.rowcount
    conexao.close()
    if linhas_afetadas == 0:
        raise HTTPException(status_code=404, detail="Investimento não encontrado")

@app.get("/relatorio", tags=["Relatório"], summary="Relatório consolidado da carteira", responses=EXEMPLO_RELATORIO)
def relatorio():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT tipo, COUNT(*) AS quantidade, SUM(valor_aquisicao) AS total_aquisicao, SUM(valor_atual) AS total_atual
        FROM investimentos
        GROUP BY tipo
        ORDER BY tipo
    """)
    por_tipo = [dict(linha) for linha in cursor.fetchall()]

    cursor.execute("SELECT SUM(valor_aquisicao) AS total_aquisicao, SUM(valor_atual) AS total_atual FROM investimentos")
    totais = dict(cursor.fetchone())
    conexao.close()

    total_aquisicao = totais["total_aquisicao"] or 0
    total_atual = totais["total_atual"] or 0
    lucro = total_atual - total_aquisicao
    percentual = (lucro / total_aquisicao * 100) if total_aquisicao > 0 else 0

    return {
        "por_tipo": por_tipo,
        "total_aquisicao": round(total_aquisicao, 2),
        "total_atual": round(total_atual, 2),
        "lucro": round(lucro, 2),
        "percentual_retorno": round(percentual, 2)
    }