# Heurísticas de Análise de Projeto (Fase 1)

Detectar linguagem, framework, banco, domínio e arquitetura a partir de arquivos-pista. Agnóstico.

## Antes de contar: o que ignorar

Ao **contar arquivos** e mapear a estrutura, ignore dependências e artefatos gerados — senão a contagem
infla para milhares e a Fase 1 mente. **Nunca** conte (nem entre para analisar):
`node_modules/`, `.venv/`, `venv/`, `env/`, `dist/`, `build/`, `.git/`, `__pycache__/`, `.pytest_cache/`,
`.ruff_cache/`, `.mypy_cache/`, `coverage/`, `.next/`, `.cache/`, `vendor/`, minificados (`*.min.js`) e
lockfiles (`package-lock.json`, `yarn.lock`, `poetry.lock`). Conte apenas o **código-fonte do projeto**.

Conte o **código de teste à parte** do código de produção (`tests/`, `test/`, `__tests__/`, `spec/`,
`fixtures/`, `seed.py`): um segredo ou senha dentro de um fixture de teste **não** é finding CRITICAL de
produção — tratá-lo como tal gera falso-positivo (ver AST08 no `SECURITY.md`). Em arquivos grandes, leia
o **cabeçalho + grep dos sinais** em vez do arquivo inteiro, para não estourar o contexto.

## Linguagem

- **Manifests:** `requirements.txt`/`pyproject.toml`/`Pipfile` → Python; `package.json` → Node.js;
  `go.mod` → Go; `pom.xml`/`build.gradle` → Java; `composer.json` → PHP; `Gemfile` → Ruby.
- Reforce pela extensão dominante (`.py`, `.js`/`.ts`, …).
- **Monorepo/poliglota:** vários manifests em subpastas → trate como **N subprojetos** e analise por
  pacote; não amasse tudo num resumo único.

## Framework

- **Python:** import `flask` / `Flask(` → Flask; `fastapi` / `FastAPI(` → FastAPI; `django` → Django.
- **Node:** dep `express` → Express; `@nestjs/*` → NestJS; `koa`/`fastify`.
- **Versão:** pin no manifest (`Flask==3.0`, `"express": "^4.18"`).
- Confirme pelo entry point (`app.py`, `main.py`, `src/app.js`, `index.js`).
- **Leve a versão adiante:** ela decide quais anti-patterns se aplicam — `Query.get()` só é deprecated no
  SQLAlchemy 2.x; `flask.escape` e `before_first_request` saíram no Flask 3; body-parser é embutido no
  Express 4.16+. Não marque "deprecação" que não existe naquela versão.

## Banco de dados

Procure em **três frentes** — código, configuração/ambiente e migrations/schema (um banco pode estar
parametrizado por env e nem estar rodando/populado no fixture):

- **No código (drivers/ORM):**
  - Python: `sqlite3` + `*.db` → SQLite cru; `flask_sqlalchemy`/`sqlalchemy` → ORM; `psycopg2` → Postgres; `pymongo` → Mongo; `redis` → Redis.
  - Node: `sqlite3`/`better-sqlite3`; `pg` → Postgres; `mysql2`; `mongoose` → Mongo; ORMs: Prisma/Sequelize/TypeORM/Knex.
  - ORM vs SQL cru: `cursor.execute(` / concatenação de SQL (cru) vs modelos/migrations (ORM).
- **Na config/ambiente:** leia `.env.example`, `config.py`/`settings.py`, `config/*.js`, `knexfile.js`,
  `ormconfig.*`, `docker-compose.yml` e o manifest, procurando **strings de conexão** — `DATABASE_URL`,
  `DB_HOST`/`DB_URL`, `MONGO_URI`, e schemes `postgres://`, `mysql://`, `mongodb://`, `redis://`.
  **Registre o banco mesmo que não esteja ativo/populado** (ex.: Postgres no `.env` enquanto o fixture
  roda SQLite em memória).
- **Em migrations/schema:** `migrations/`, `alembic/`, `prisma/schema.prisma`, `*.sql` e migrations do
  Knex/Sequelize revelam o **engine** e o **esquema (tabelas/colunas)** mesmo sem o banco no ar.

## Domínio

Infira de tabelas/entidades/rotas: `produtos+pedidos+carrinho` → e-commerce; `courses+enrollment+payment`
→ LMS/checkout; `tasks+categories+users` → task manager. Use o **schema/migrations** (acima) como fonte
direta das entidades quando as rotas não bastarem.

## Arquitetura atual

Classifique com **sinais concretos de acoplamento**, não impressão. Conte as camadas (`models/`,
`routes|views/`, `controllers/`, `services/`, `middlewares/`) e verifique se as fronteiras são honradas:

- **Monolito:** sem pastas de camada; o mesmo arquivo abre conexão de banco + define rotas + tem regra de
  negócio + serializa. **Sinal forte:** um handler de rota faz `cursor.execute` / `Model.query` ou importa
  o driver de banco direto.
- **Parcial (camadas que vazam):** as pastas existem MAS as fronteiras não são honradas. **Sinais
  objetivos:** um arquivo de **rota/controller importa o driver/ORM e roda query direto**; o mesmo arquivo
  **instancia o model E a conexão**; existe `services/`/validators **definidos mas nunca importados** por
  nenhuma rota (camada morta); cálculo/regra de negócio dentro do handler.
- **Adequada (MVC/hexagonal):** rota → controller/serviço → repositório; nenhum handler toca no driver;
  config isolada; sem regra de negócio na borda HTTP.

**Método objetivo (grafo de imports):** para decidir "parcial vs adequada", verifique se algum arquivo de
`routes/`/`controllers/` **importa** o driver/ORM ou o módulo de conexão (`import psycopg2`,
`from db import ...`, `require('pg')`). Import da borda HTTP direto para a camada de dados = fronteira
vazando, mesmo que a query esteja uma função adiante.

Localize sempre: o **entry point**, onde ficam as **rotas**, onde fica o **acesso a dados** e onde (se)
fica a **config/segredos** — e anote **quais camadas se misturam**.

## Saída da Fase 1 (resumo legível)

Quando os sinais **conflitam** (dois frameworks, múltiplos entry points, ORM e SQL cru juntos), reporte
**confiança** e liste a evidência em vez de escolher em silêncio — uma Fase 1 errada envenena as Fases 2–3.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:     <linguagem>
Framework:    <framework> <versão>
Dependencies: <principais deps>
Database:     <banco(s) — do código, da config/env E de migrations/schema>
Domain:       <descrição do domínio>
Architecture: <monolito | parcial | adequada> — <camadas que se misturam>
Source files: <N> de produção (+ <T> de teste; excluindo deps e gerados)
DB tables:    <tabelas/entidades>
Confidence:   <alta | média | baixa> — <evidência; sinais conflitantes se houver>
================================
```
