# 📊 API do Relatório de Investimentos

Projeto Âncora 3 — fecha o Bloco 3 (FastAPI) e o Ciclo 2 (Web e Backend) inteiro. Uma API REST completa, com persistência real em banco de dados, que gerencia uma carteira de investimentos e devolve um relatório agregado calculado.

## Demonstração ao vivo

**[api-relatorio-investimentos.vercel.app](https://api-relatorio-investimentos.vercel.app)** · página inicial com o roteiro de teste.<br>
**[/docs](https://api-relatorio-investimentos.vercel.app/docs)** · documentação interativa para testar todos os endpoints no navegador.

A API está publicada na Vercel, no plano gratuito, e cada push na `main` gera um novo deploy. O banco da demonstração é público e pode ser zerado de tempos em tempos, então não registre dados reais.

## O que faz

- CRUD completo de investimentos (criar, listar, buscar, atualizar, remover) — validado por Pydantic, persistido em SQLite.
- Rota de relatório (`/relatorio`) que agrega os dados por tipo de ativo e calcula lucro/prejuízo e percentual de retorno da carteira inteira.
- Dados sobrevivem a reinícios do servidor — nada vive só em memória.

## Endpoints

| Método | Rota | O que faz | Status de sucesso |
|---|---|---|---|
| GET | `/` | Mensagem de boas-vindas em JSON; no navegador, a página inicial | 200 |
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
.\venv\Scripts\Activate.ps1   # no Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Depois, acesse `http://127.0.0.1:8000/docs` pra testar tudo pela interface Swagger automática.

A página `/docs` usa a mesma identidade visual do meu [portfólio](https://rgoliveira-dev.github.io/): paleta escura, fontes IBM Plex e favicon próprios (em `static/`). Ela traz um roteiro de teste em 3 passos, os endpoints agrupados (Investimentos, Relatório e Sobre) e exemplos já preenchidos no corpo das requisições e na resposta do relatório.

A raiz `/` responde conforme quem pede: um navegador (cabeçalho `Accept: text/html`) recebe a página inicial em `static/inicio.html`; qualquer cliente de API continua recebendo o JSON de boas-vindas.

## Banco de dados

- **No seu computador:** SQLite, no arquivo `investimentos.db`. Nada para configurar.
- **Com Postgres:** se a variável `DATABASE_URL` (ou `POSTGRES_URL`) existir, a API usa esse banco. É o caso da demonstração na Vercel, ligada a um Postgres gratuito da Neon pela aba Storage do projeto.
- **Na Vercel sem Postgres:** o SQLite vai para `/tmp`, a única pasta gravável lá. Funciona, mas cada instância da função tem o seu próprio arquivo, então os dados podem sumir ou variar entre requisições. A página inicial e o `/docs` avisam quando a API está nesse modo.

## Testes automatizados

```bash
pip install -r requirements-dev.txt
pytest -v
```

São 20 testes com `pytest` e o `TestClient` do FastAPI, em `tests/`:

- CRUD completo, incluindo os 404 de buscar, atualizar e remover um id que não existe.
- Validação do Pydantic: corpo incompleto ou valor não numérico devolve 422.
- Filtro `?tipo=` na listagem.
- `/relatorio` com carteira vazia (200 com zeros, sem divisão por zero) e com carteira mista de lucro e prejuízo, conferindo totais, lucro, percentual e agregação por tipo.
- Listagem na ordem de cadastro, mesmo depois de uma atualização.
- Página inicial para navegadores, JSON para clientes de API e arquivos do tema do `/docs`.

Cada teste roda com um banco SQLite novo em pasta temporária, então o `investimentos.db` local nunca é alterado. Para rodar a mesma suíte também contra um Postgres:

```bash
TEST_POSTGRES_URL=postgresql://usuario:senha@localhost:5432/banco pytest -v
```

O GitHub Actions roda a suíte nos dois bancos a cada push na `main` e em cada pull request (`.github/workflows/testes.yml`).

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

## Decisões e aprendizados

> Projeto de estudo do meu percurso de transição para engenharia de software. As decisões abaixo foram registradas no meu diário técnico no dia em que o projeto foi construído.

- **Duas queries no `/relatorio`, não uma.** Uma agrupada por tipo (`GROUP BY`) para o detalhamento, outra sem agrupar para o total geral. Dava para somar os subtotais em Python a partir do resultado agrupado, mas seria mais frágil com float — deixei a soma com o banco.
- **`SUM()` numa tabela vazia devolve `NULL`, não `0`.** Em Python isso vira `None` e quebra qualquer conta aritmética. Resolvido com `totais["total_aquisicao"] or 0`. Não era óbvio para mim — apareceu ao testar a carteira vazia.
- **Carteira vazia é estado válido, não bug.** Sem blindagem, `0/0` levanta `ZeroDivisionError` e o FastAPI devolve um 500 genérico para quem chamou. Com a guarda, devolve 200 com zeros. Testei os dois casos ao vivo: carteira com três tipos (misturando lucro e prejuízo) e carteira vazia.
- **A API entrega informação calculada, não dado cru.** O `/relatorio` já devolve totais, lucro e percentual de retorno, em vez de obrigar quem consome a refazer a conta do lado de fora.
- **`HTTPException` com 404 em vez de devolver `None`.** Um recurso que não existe precisa dizer isso no status, não devolver "sucesso" com corpo vazio.
- **Arquivos separados por responsabilidade** — `main.py` (rotas), `models.py` (validação Pydantic), `database.py` (conexão e schema).

### Cuidados na publicação

Criei o `.git` isolado dentro da pasta do projeto antes de qualquer commit, para o projeto não ser engolido pelo repositório do meu vault de estudos. O `.gitignore` exclui `venv/`, `__pycache__/` e o próprio `investimentos.db` — dado gerado em tempo de execução não se versiona.

### Deploy na Vercel (dezembro de 2026)

- **Uma função serverless não é um servidor.** No primeiro deploy, cada instância da Vercel tinha o seu próprio SQLite em `/tmp`. Com 10 cadastros em paralelo, as listagens seguintes devolviam 3, 2 ou 0 itens, conforme a instância que respondia. A correção foi um banco compartilhado (Postgres) quando há `DATABASE_URL`, mantendo o SQLite para rodar localmente.
- **Postgres não garante ordem sem `ORDER BY`.** Depois de um `UPDATE`, a linha atualizada ia para o fim da listagem. As consultas agora ordenam por `id` e o relatório por `tipo`, com um teste cobrindo o caso.
