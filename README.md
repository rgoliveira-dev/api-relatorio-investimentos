# 📊 API do Relatório de Investimentos

Projeto Âncora 3 — fecha o Bloco 3 (FastAPI) e o Ciclo 2 (Web e Backend) inteiro. Uma API REST completa, com persistência real em banco de dados, que gerencia uma carteira de investimentos e devolve um relatório agregado calculado.

## O que faz

- CRUD completo de investimentos (criar, listar, buscar, atualizar, remover) — validado por Pydantic, persistido em SQLite.
- Rota de relatório (`/relatorio`) que agrega os dados por tipo de ativo e calcula lucro/prejuízo e percentual de retorno da carteira inteira.
- Dados sobrevivem a reinícios do servidor — nada vive só em memória.

## Endpoints

| Método | Rota | O que faz | Status de sucesso |
|---|---|---|---|
| GET | `/` | Mensagem de boas-vindas | 200 |
| GET | `/sobre` | Dados sobre o autor/projeto | 200 |
| GET | `/investimentos` | Lista todos os investimentos (filtro opcional `?tipo=`) | 200 |
| GET | `/investimentos/{id}` | Busca um investimento específico | 200 / 404 |
| POST | `/investimentos` | Cria um investimento novo | 201 |
| PUT | `/investimentos/{id}` | Atualiza um investimento existente | 200 / 404 |
| DELETE | `/investimentos/{id}` | Remove um investimento | 204 / 404 |
| GET | `/relatorio` | Relatório agregado: totais, lucro, % de retorno, detalhamento por tipo | 200 |

## Como rodar

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn
uvicorn main:app --reload
```

Depois, acesse `http://127.0.0.1:8000/docs` pra testar tudo pela interface Swagger automática.

## Conceitos aplicados

- Rotas REST completas (`GET`/`POST`/`PUT`/`DELETE`) com status code correto por verbo (201/200/204/404)
- Validação automática de corpo de requisição com Pydantic (`Investimento(BaseModel)`)
- Path parameters (identificar recurso) x query parameters (filtro opcional)
- `HTTPException` pra respostas de erro corretas, em vez de "sucesso" disfarçado
- Persistência real em SQLite, sobrevivendo a reinícios do servidor
- Agregação SQL (`SUM`, `COUNT`, `GROUP BY`) exposta como endpoint calculado
- Separação de responsabilidades em arquivos (`main.py` / `models.py` / `database.py`)

## Arquitetura

Ver [`ARQUITETURA.md`](./ARQUITETURA.md) para o fluxo completo, o schema do banco e as decisões de projeto.

---

*Projeto Âncora 3 — Diário Técnico DevOS-Rodrigo — Bloco 3 (FastAPI) / Ciclo 2 — Web e Backend.*
