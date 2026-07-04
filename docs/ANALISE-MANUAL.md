# Análise manual dos 3 projetos-fixture (refactor-arch)

> Insumo para o README seção A (Análise Manual) e para o catálogo de anti-patterns (F01).
> Gerado por auditoria read-only dos fixtures pristinos. Cada finding tem `arquivo:linha`.

## Projeto 1 — code-smells-project (Python/Flask, e-commerce, monolito ~780 linhas)

**Stack:** Python 3 + Flask (+flask-cors), SQLite via `sqlite3` (sem ORM). Monolito de 4 arquivos
(`app.py`, `controllers.py`, `models.py`, `database.py`), sem camada de serviço, sem auth real.

| Sev      | Anti-pattern                          | Local                                                     | Descrição                                                                                              |
| -------- | ------------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| CRITICAL | SQL Injection                         | `models.py` (28,48,57,68,92,109,127,140,279-296…)         | Todo acesso a banco por concatenação de string com input do request; login vulnerável a `' OR '1'='1`. |
| CRITICAL | Endpoint SQL arbitrário sem auth      | `app.py:59-78`                                            | `POST /admin/query` executa SQL do body sem autenticação.                                              |
| CRITICAL | Secret hardcoded + exposto            | `app.py:7`, `controllers.py:289`                          | `SECRET_KEY` literal e devolvido no `GET /health`.                                                     |
| CRITICAL | Endpoint destrutivo sem auth          | `app.py:47-57`                                            | `POST /admin/reset-db` apaga todas as tabelas sem auth.                                                |
| CRITICAL | Senhas em plaintext                   | `database.py:75-83`, `models.py:83,99,109`                | Senhas sem hash, comparadas e serializadas em texto.                                                   |
| HIGH     | N+1 Query                             | `models.py:171-233`                                       | Listagem de pedidos com cursors aninhados (1+N+N\*M queries).                                          |
| HIGH     | Lógica de negócio em controller/model | `controllers.py:188-220`, `models.py:133-168,235-273`     | Cálculo de total, desconto, estoque e notificação fora de uma camada de serviço.                       |
| MEDIUM   | Validação ausente/inconsistente       | `controllers.py` (64-96,111-126,146-186)                  | Sem null-check de `get_json()`, categoria validada em criar mas não em atualizar.                      |
| MEDIUM   | Conexão global mutável thread-unsafe  | `database.py:4-86`                                        | Singleton com `check_same_thread=False` compartilhado entre threads.                                   |
| LOW      | Magic numbers/strings + duplicação    | `controllers.py:52,242`, `models.py:256-259`, `app.py:88` | Categorias/status/limiares de desconto soltos no código.                                               |
| LOW      | print como logging + PII em log       | `controllers.py` vários, `app.py`                         | Sem níveis; loga e-mail de login (enumeração de usuários).                                             |

## Projeto 2 — ecommerce-api-legacy (Node.js/Express, LMS+checkout ~180 linhas)

**Stack:** JavaScript + Express ^4.18, SQLite3 (`:memory:`). God Object `AppManager` acumula DB,
rotas, negócio, dados e auth.

| Sev      | Anti-pattern                             | Local                                    | Descrição                                                                                     |
| -------- | ---------------------------------------- | ---------------------------------------- | --------------------------------------------------------------------------------------------- |
| CRITICAL | Hardcoded credentials (chave `pk_live_`) | `src/utils.js:1-7`                       | Senha de banco, chave de gateway de pagamento de produção e SMTP no código.                   |
| CRITICAL | God Class / God Object                   | `src/AppManager.js:4-141`                | Uma classe faz init de DB, rotas, checkout, pagamento, relatório e delete.                    |
| CRITICAL | Broken crypto (base64 ≠ hash)            | `src/utils.js:17-23`, `AppManager.js:68` | `badCrypto` faz base64 reversível; senha default `123456`.                                    |
| HIGH     | Lógica de negócio em route handler       | `src/AppManager.js:28-78`                | `/api/checkout` com validação, criação de usuário, aprovação de pagamento e auditoria inline. |
| HIGH     | Endpoint admin sem auth                  | `src/AppManager.js:80-129`               | `/api/admin/financial-report` expõe dados financeiros sem credencial.                         |
| HIGH     | Sem integridade referencial (orphans)    | `src/AppManager.js:131-137`              | Delete de usuário deixa enrollments/payments órfãos; erro silenciado.                         |
| MEDIUM   | N+1 Query                                | `src/AppManager.js:83-128`               | Relatório financeiro: 1+C+C*E*2 queries.                                                      |
| MEDIUM   | Callback hell                            | `src/AppManager.js:37-77`                | Checkout com 5 níveis de callbacks aninhados.                                                 |
| MEDIUM   | Global mutable state                     | `src/utils.js:9-15`, `AppManager.js:59`  | `globalCache`/`totalRevenue` mutáveis sem TTL nem thread-safety.                              |
| LOW      | Naming críptico                          | `src/AppManager.js:29-34`                | `u`,`e`,`p`,`cid`,`cc` em vez de nomes de domínio.                                            |
| LOW      | PAN de cartão logado                     | `src/AppManager.js:45`                   | `console.log` imprime número do cartão + chave do gateway (viola PCI-DSS).                    |
| LOW      | Magic number                             | `src/AppManager.js:46`                   | Aprovação por `cc.startsWith("4")` sem constante.                                             |

## Projeto 3 — task-manager-api (Python/Flask, parcialmente organizado ~1158 linhas)

**Stack:** Python 3 + Flask 3.0 + Flask-SQLAlchemy 3.1 (SQLAlchemy 2.x) + Flask-CORS, SQLite em disco.
Tem pastas `models/`, `routes/`, `services/`, `utils/` — mas as fronteiras não são honradas: `routes/`
age como controller+service+DAO; `services/` e validadores do model existem mas não são chamados.

| Sev      | Anti-pattern                                    | Local                                                                        | Descrição                                                                            |
| -------- | ----------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| CRITICAL | Hardcoded credentials                           | `services/notification_service.py:9-10`, `app.py:13`                         | SMTP user/pass e `SECRET_KEY` literais.                                              |
| CRITICAL | Password hashing com MD5                        | `models/user.py:29,32`                                                       | MD5 sem salt; senhas do seed triviais.                                               |
| HIGH     | Fake JWT token (auth de mentira)                | `routes/user_routes.py:210`                                                  | Login devolve `fake-jwt-token-<id>`; nenhuma rota valida — API toda pública.         |
| HIGH     | Lógica de negócio nas routes                    | `task_routes.py:12-154`, `user_routes.py:134-151`, `report_routes.py:12-101` | Cálculo de overdue, cascade delete, agregações nos handlers; service layer ignorado. |
| HIGH     | N+1 Query                                       | `task_routes.py:42-57`, `user_routes.py:22`, `report_routes.py:53-68`        | `User.query.get`/`Category.query.get` e `len(u.tasks)` em loop.                      |
| MEDIUM   | **Deprecated API** (`Query.get()`)              | `task_routes.py`/`user_routes.py`/`report_routes.py` (13 ocorrências)        | `Model.query.get(pk)` removido na SQLAlchemy 2.0 → usar `db.session.get(Model, pk)`. |
| MEDIUM   | Hash de senha exposto na resposta               | `models/user.py:16-25`                                                       | `to_dict()` inclui `password`; vaza em POST/PUT/login.                               |
| MEDIUM   | Responsabilidade no blueprint errado            | `report_routes.py:157-223`                                                   | CRUD de Category dentro do blueprint de reports.                                     |
| LOW      | Dead code / abstração não usada                 | `task.py:38-60`, `helpers.py:57-108`, `notification_service.py`              | Validators, `is_overdue`, `process_task_data`, `NotificationService` nunca chamados. |
| LOW      | Bare `except:`                                  | 11 ocorrências (`task_routes`, `user_routes`, `report_routes`, `helpers`)    | Engole qualquer exceção, sem log estruturado.                                        |
| LOW      | Imports não usados + `type()` vs `isinstance()` | `app.py:7`, `task_routes.py:7`, `helpers.py:3-7`                             | Ruído; comparação não-idiomática.                                                    |

## Anti-patterns recorrentes — seed do catálogo F01 (>= 8, com APIs deprecated)

1. **Hardcoded Credentials / Secrets** — CRITICAL (P1, P2, P3)
2. **SQL Injection** (concatenação de string) — CRITICAL (P1)
3. **Broken/Weak Password Storage** (plaintext, base64, MD5) — CRITICAL (P1, P2, P3)
4. **God Class / God Object** — CRITICAL (P2; P1 monolito)
5. **Missing Authentication / Broken Access Control** (endpoints admin/destrutivos sem auth, fake token) — CRITICAL/HIGH (P1, P2, P3)
6. **Business Logic in Route Handler/Controller** — HIGH (P1, P2, P3)
7. **N+1 Query** — HIGH/MEDIUM (P1, P2, P3)
8. **Deprecated API usage** — MEDIUM (P3: `Query.get()` SQLAlchemy 2.x)
9. **Global Mutable State** — MEDIUM (P1, P2)
10. **Callback Hell** — MEDIUM (P2)
11. **Sensitive Data Exposure** (logs/respostas: senha, cartão, secret) — MEDIUM/LOW (P1, P2, P3)
12. **Missing/Inconsistent Input Validation** — MEDIUM (P1)
13. **Missing Referential Integrity / cascade** — HIGH (P2)
14. **Dead Code / Unused Abstraction** — LOW (P3)
15. **Bare except / Silent Exception Swallowing** — LOW (P1, P3)
16. **Magic Numbers / Strings** — LOW (P1, P2)
17. **Poor / Cryptic Naming** — LOW (P2)
18. **print-driven logging** — LOW (P1)

Cobertura de severidades: CRITICAL, HIGH, MEDIUM, LOW presentes; inclui detecção de **API deprecated**.
Cada projeto tem >= 5 findings com >= 1 CRITICAL/HIGH — atende o mínimo do enunciado por projeto.
