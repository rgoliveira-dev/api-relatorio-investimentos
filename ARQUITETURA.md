# 🏗️ Arquitetura — API do Relatório de Investimentos

Projeto Âncora 3 (Bloco 3 — FastAPI). Fecha o Ciclo 2 inteiro: junta HTTP/APIs (Bloco 2), SQL (Bloco 1) e FastAPI (Bloco 3) num projeto só.

## Estrutura de arquivos

```
api-relatorio/
├── main.py         → rotas (usa models.py e database.py)
├── models.py       → validação (Investimento, Pydantic)
├── database.py     → conexão e schema (sqlite3 local, Postgres quando há DATABASE_URL)
├── static/         → página inicial, tema do /docs, fontes e favicon
├── tests/          → testes automatizados (pytest)
├── .github/workflows/testes.yml → roda os testes em SQLite e em Postgres a cada push
└── investimentos.db → arquivo do banco (gerado em runtime, não versionado)
```

Cada arquivo tem uma responsabilidade só — se a validação mudar, mexe só em `models.py`; se o schema do banco mudar, só em `database.py`; rotas nunca sabem os detalhes de como o SQL é montado, só chamam `conectar()`.

## Fluxo de uma requisição

```
Cliente (Swagger UI / curl / app)
        │
        ▼
  FastAPI (main.py) — valida a rota e o corpo (Pydantic, models.py)
        │
        ▼
  database.py — abre conexão SQLite nova
        │
        ▼
  investimentos.db (disco) — executa o SQL, comita se necessário
        │
        ▼
  conexão fecha, dado volta como dict → JSON pro cliente
```

Cada requisição abre e fecha sua própria conexão — nenhuma conexão fica presa entre requisições (ver "Decisões de projeto").

## Schema do banco

```sql
CREATE TABLE investimentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    tipo TEXT NOT NULL,
    valor_aquisicao REAL NOT NULL,
    valor_atual REAL NOT NULL
)
```

Criada automaticamente na subida do servidor (`criar_tabela()` chamada em `main.py`, antes de qualquer rota atender requisições).

## A rota `/relatorio`

A única rota que não é CRUD direto — faz duas queries:

1. `SELECT tipo, COUNT(*), SUM(valor_aquisicao), SUM(valor_atual) ... GROUP BY tipo` — detalhamento por tipo de ativo.
2. `SELECT SUM(valor_aquisicao), SUM(valor_atual) FROM investimentos` (sem agrupar) — totais gerais da carteira.

A partir dos totais, calcula `lucro = total_atual - total_aquisicao` e `percentual_retorno = lucro / total_aquisicao * 100`, com duas blindagens:

- `totais["total_aquisicao"] or 0` — trata o `NULL` que o SQL devolve quando a tabela está vazia (`SUM` de zero linhas não é `0`, é `NULL`/`None`).
- `if total_aquisicao > 0 else 0` — evita `ZeroDivisionError` (e um `500` pro cliente) quando a carteira está vazia.

## Decisões de projeto

- **SQLite puro (`sqlite3`), sem ORM:** nesse estágio de aprendizado, escrever o SQL na mão reforça o que foi aprendido no Bloco 1 (SQL 01-06) em vez de esconder atrás de abstração. Um ORM (SQLAlchemy) é o passo natural de evolução, não um requisito aqui.
- **Conexão nova por requisição, não uma conexão global:** o FastAPI/uvicorn pode atender requisições concorrentes (threads/tasks diferentes); uma conexão SQLite não é seguramente compartilhável entre threads por padrão. Abrir/fechar por requisição isola cada uma e evita o problema — além de não segurar um recurso além do necessário.
- **`sqlite3.Row` como `row_factory`:** cada linha do banco vira algo que aceita `dict(linha)`, eliminando a necessidade de montar o JSON de resposta campo por campo.
- **`cursor.rowcount` como trava de segurança:** em `PUT`/`DELETE`, `rowcount == 0` decide entre devolver sucesso e levantar `HTTPException(404)` — sem isso, um update/delete que não afeta nada "funcionaria" silenciosamente.
- **Relatório calculado no servidor, não no cliente:** quem consome a API recebe totais e percentuais prontos, sem precisar buscar todos os investimentos e fazer a conta do lado de fora.

## Próximos passos (evolução)

- Trocar `sqlite3` puro por SQLAlchemy — mesmo modelo de dados, camada de abstração mais robusta.
- Autenticação (API keys, do Bloco 2) pra proteger as rotas de escrita.
- ~~Deploy real~~ feito em dezembro de 2026, na Vercel: https://api-relatorio-investimentos.vercel.app (ver a seção abaixo).

## Evolução: testes, Postgres e deploy (dezembro de 2026)

- **Testes automatizados:** 20 testes com pytest e o `TestClient` do FastAPI cobrem CRUD, validação (422), 404, filtro por tipo, relatório, páginas e a ordem da listagem. Cada teste usa um banco novo, então nenhum depende do outro.
- **Dois bancos, um código só:** sem `DATABASE_URL`, a API usa SQLite como antes. Com `DATABASE_URL` (ou `POSTGRES_URL`), `database.py` conecta no Postgres com psycopg e adapta as diferenças: placeholder `?` vira `%s`, e o `id` do INSERT vem de `RETURNING id` em vez de `lastrowid`. As rotas não mudaram.
- **Por que Postgres no deploy:** na Vercel cada requisição pode cair numa instância diferente, e cada instância tinha o próprio SQLite em `/tmp`. Um investimento cadastrado sumia na listagem seguinte. Um banco compartilhado (Neon Postgres, integração da Vercel) resolveu.
- **`ORDER BY` explícito:** SQLite costuma devolver as linhas na ordem do `id`, Postgres não garante ordem nenhuma (um registro atualizado ia para o fim). A listagem passou a usar `ORDER BY id` e o relatório `ORDER BY tipo`, com teste cobrindo o caso.
- **CI:** o workflow sobe um Postgres 16 como serviço e roda a mesma suíte nos dois bancos.

---

*Nota de arquitetura — Projeto Âncora 3, Diário Técnico DevOS-Rodrigo — Ciclo 2 (Web e Backend).*
