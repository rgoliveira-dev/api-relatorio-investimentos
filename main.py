from fastapi import FastAPI, HTTPException
from models import Investimento
from database import conectar, criar_tabela

app = FastAPI()
criar_tabela()  # garante que a tabela existe assim que o servidor sobe

@app.get("/")
def home():
    return {"message": "Minha primeira API rodando!"}

@app.get("/sobre")
def sobre():
    return {
        "nome": "Rodrigo",
        "foco": "Engenharia de Software",
        "projeto": "API do relatório de investimentos"
    }

@app.get("/investimentos")
def listar_investimentos(tipo: str = None):
    conexao = conectar()
    cursor = conexao.cursor()
    if tipo:
        cursor.execute("SELECT * FROM investimentos WHERE tipo = ?", (tipo,))
    else:
        cursor.execute("SELECT * FROM investimentos")
    linhas = cursor.fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]

@app.get("/investimentos/{investimento_id}")
def buscar_investimento(investimento_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM investimentos WHERE id = ?", (investimento_id,))
    linha = cursor.fetchone()
    conexao.close()
    if linha:
        return dict(linha)
    raise HTTPException(status_code=404, detail="Investimento não encontrado")

@app.post("/investimentos", status_code=201)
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
    return {"id": novo_id, **investimento.dict()}

@app.put("/investimentos/{investimento_id}")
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
    return {"id": investimento_id, **investimento.dict()}

@app.delete("/investimentos/{investimento_id}", status_code=204)
def remover_investimento(investimento_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM investimentos WHERE id = ?", (investimento_id,))
    conexao.commit()
    linhas_afetadas = cursor.rowcount
    conexao.close()
    if linhas_afetadas == 0:
        raise HTTPException(status_code=404, detail="Investimento não encontrado")

@app.get("/relatorio")
def relatorio():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT tipo, COUNT(*) AS quantidade, SUM(valor_aquisicao) AS total_aquisicao, SUM(valor_atual) AS total_atual
        FROM investimentos
        GROUP BY tipo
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