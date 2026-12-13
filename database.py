import os
import sqlite3

# Na Vercel só a pasta /tmp aceita escrita (e é zerada de tempos em tempos).
NOME_BANCO = "/tmp/investimentos.db" if os.environ.get("VERCEL") else "investimentos.db"

def conectar():
    conexao = sqlite3.connect(NOME_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao

def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS investimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            valor_aquisicao REAL NOT NULL,
            valor_atual REAL NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()