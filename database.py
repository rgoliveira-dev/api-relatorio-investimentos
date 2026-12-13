import os
import sqlite3

# Na Vercel só a pasta /tmp aceita escrita (e é zerada de tempos em tempos).
NOME_BANCO = "/tmp/investimentos.db" if os.environ.get("VERCEL") else "investimentos.db"

# Com um Postgres configurado (na Vercel: aba Storage, banco Neon gratuito), todas as
# instâncias da API usam o mesmo banco. Sem ele, vale o SQLite acima.
URL_POSTGRES = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")


class _CursorPostgres:
    """Deixa o cursor do psycopg com a mesma interface do sqlite3 usada em main.py.

    Troca os marcadores ? por %s e, em INSERT, usa RETURNING id para preencher
    lastrowid, que o Postgres não oferece.
    """

    def __init__(self, cursor):
        self._cursor = cursor
        self.lastrowid = None

    def execute(self, sql, parametros=()):
        sql = sql.replace("?", "%s")
        if sql.lstrip().upper().startswith("INSERT"):
            self._cursor.execute(sql.rstrip() + " RETURNING id", parametros)
            self.lastrowid = self._cursor.fetchone()["id"]
        else:
            self._cursor.execute(sql, parametros)

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    @property
    def rowcount(self):
        return self._cursor.rowcount


class _ConexaoPostgres:
    def __init__(self, url):
        import psycopg
        from psycopg.rows import dict_row

        self._conexao = psycopg.connect(url, row_factory=dict_row)

    def cursor(self):
        return _CursorPostgres(self._conexao.cursor())

    def commit(self):
        self._conexao.commit()

    def close(self):
        self._conexao.close()


def conectar():
    if URL_POSTGRES:
        return _ConexaoPostgres(URL_POSTGRES)
    conexao = sqlite3.connect(NOME_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao

def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()
    if URL_POSTGRES:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS investimentos (
                id SERIAL PRIMARY KEY,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                valor_aquisicao DOUBLE PRECISION NOT NULL,
                valor_atual DOUBLE PRECISION NOT NULL
            )
        """)
    else:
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
