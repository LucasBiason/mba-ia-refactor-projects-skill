# Heurísticas de Análise de Projeto (Fase 1)

Detectar linguagem, framework, banco, domínio e arquitetura a partir de arquivos-pista. Agnóstico.

## Linguagem

- **Manifests:** `requirements.txt`/`pyproject.toml`/`Pipfile` → Python; `package.json` → Node.js;
  `go.mod` → Go; `pom.xml`/`build.gradle` → Java; `composer.json` → PHP; `Gemfile` → Ruby.
- Reforce pela extensão dominante (`.py`, `.js`/`.ts`, …).

## Framework

- **Python:** import `flask` / `Flask(` → Flask; `fastapi` / `FastAPI(` → FastAPI; `django` → Django.
- **Node:** dep `express` → Express; `@nestjs/*` → NestJS; `koa`/`fastify`.
- **Versão:** pin no manifest (`Flask==3.0`, `"express": "^4.18"`).
- Confirme pelo entry point (`app.py`, `main.py`, `src/app.js`, `index.js`).

## Banco de dados

- **Python:** `sqlite3` + `*.db` → SQLite cru; `flask_sqlalchemy`/`sqlalchemy` → ORM; `psycopg2` → Postgres; `pymongo` → Mongo.
- **Node:** `sqlite3`/`better-sqlite3`; `pg` → Postgres; `mysql2`; `mongoose` → Mongo; ORMs: Prisma/Sequelize/TypeORM.
- **ORM vs SQL cru:** procure `cursor.execute(` / concatenação de SQL (cru) vs modelos/migrations (ORM).

## Domínio

Infira de tabelas/entidades/rotas: `produtos+pedidos+carrinho` → e-commerce; `courses+enrollment+payment`
→ LMS/checkout; `tasks+categories+users` → task manager.

## Arquitetura atual

- Conte arquivos-fonte e procure camadas: `models/`, `routes|views/`, `controllers/`, `services/`, `middlewares/`.
- **Monolito:** tudo em poucos arquivos (app + negócio + dados juntos).
- **Parcial:** tem pastas mas as fronteiras vazam (negócio nas rotas, validator/serviço definido e não usado).
- Localize: entry point, onde ficam as rotas, onde fica o acesso a dados, onde (se) fica a config/segredos.

## Saída da Fase 1 (resumo legível)

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:     <linguagem>
Framework:    <framework> <versão>
Dependencies: <principais deps>
Domain:       <descrição do domínio>
Architecture: <monolito | parcial | ...> — <observação>
Source files: <N> arquivos analisados
DB tables:    <tabelas/entidades>
================================
```
