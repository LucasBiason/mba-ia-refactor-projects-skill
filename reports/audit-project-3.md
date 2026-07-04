# Relatório de Auditoria — task-manager-api

Saída das Fases 1 e 2 da skill `refactor-arch`. Este relatório não modifica nada; aguarda a Fase 3.

## Fase 1 — Análise

| Atributo    | Valor                                                                                                                                                                |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Linguagem   | Python                                                                                                                                                               |
| Framework   | Flask 3.0 + Flask-SQLAlchemy 3.1 + Flask-CORS                                                                                                                        |
| Banco       | SQLite (`tasks.db`) via SQLAlchemy (ORM)                                                                                                                             |
| Domínio     | Task Manager (User, Task, Category)                                                                                                                                  |
| Arquitetura | Parcialmente organizado: pastas `models/`, `routes/`, `services/`, `utils/` — mas as fronteiras vazam (negócio nas rotas; service/validators definidos e não usados) |
| Arquivos    | ~1158 linhas (models, routes, services, utils + app.py, database.py, seed.py)                                                                                        |
| Tabelas     | users, tasks, categories                                                                                                                                             |

## Fase 2 — Auditoria

**11 achados** — CRITICAL: 2 · HIGH: 3 · MEDIUM: 3 · LOW: 3.

| #   | Severidade | Anti-pattern                                                  | Local                                              |
| --- | ---------- | ------------------------------------------------------------- | -------------------------------------------------- |
| 1   | CRITICAL   | Credenciais hardcoded (SMTP/SECRET_KEY) (AP-01)               | services/notification_service.py:9-10; app.py:13   |
| 2   | CRITICAL   | Hash de senha com MD5 (AP-03)                                 | models/user.py:29,32                               |
| 3   | HIGH       | Token JWT falso (auth de mentira) (AP-05)                     | routes/user_routes.py:210                          |
| 4   | HIGH       | Lógica de negócio nas rotas (AP-06)                           | routes/task_routes.py; report_routes.py            |
| 5   | HIGH       | N+1 em get_tasks/get_users/report (AP-07)                     | task_routes.py:42-57; user_routes.py:22            |
| 6   | MEDIUM     | API deprecated `Query.get()` (13x) (AP-09)                    | routes/*.py                                        |
| 7   | MEDIUM     | Hash de senha exposto na resposta (AP-12)                     | models/user.py:16-25                               |
| 8   | MEDIUM     | CRUD de categoria no blueprint de reports (AP-26)             | routes/report_routes.py:157-223                    |
| 9   | LOW        | Dead code / abstração não usada (AP-16)                       | task.py:38-60; helpers.py; notification_service.py |
| 10  | LOW        | Bare `except:` (11x) (AP-15)                                  | task_routes.py, user_routes.py, report_routes.py   |
| 11  | LOW        | Imports não usados + `type()` vs `isinstance()` (AP-16/AP-17) | app.py:7; helpers.py:3-7                           |

## Detalhamento

#### 1. Credenciais hardcoded — CRITICAL (AP-01)

- **Local:** services/notification_service.py:9-10; app.py:13
- **Descrição:** SMTP user/pass e `SECRET_KEY` literais no código.
- **Impacto:** vazamento ao publicar; chave de sessão previsível permite forjar cookies.
- **Correção:** T-01 — variáveis de ambiente (`python-dotenv` já é dependência).

#### 2. Hash de senha com MD5 — CRITICAL (AP-03)

- **Local:** models/user.py:29,32
- **Descrição:** `hashlib.md5` para armazenar/verificar senha (sem salt, sem custo).
- **Impacto:** dump do banco expõe senhas em segundos.
- **Correção:** T-03 — `werkzeug.security` (bcrypt/scrypt).

#### 3. Token JWT falso — HIGH (AP-05)

- **Local:** routes/user_routes.py:210
- **Descrição:** login devolve `fake-jwt-token-<id>`; nenhuma rota valida.
- **Impacto:** API inteira pública de fato; sem controle de acesso.
- **Correção:** T-05 — JWT real (`flask-jwt-extended`) + `@jwt_required` nas rotas sensíveis.

#### 4. Lógica de negócio nas rotas — HIGH (AP-06)

- **Local:** routes/task_routes.py:12-154; report_routes.py:12-101
- **Descrição:** cálculo de overdue, cascade delete e agregações nos handlers; service layer ignorado.
- **Impacto:** impossível testar sem contexto Flask; duplicação.
- **Correção:** T-06 — extrair para services; handlers só (de)serializam.

#### 5. N+1 Query — HIGH (AP-07)

- **Local:** routes/task_routes.py:42-57; user_routes.py:22; report_routes.py:53-68
- **Descrição:** `User.query.get`/`Category.query.get` e `len(u.tasks)` dentro de loops.
- **Impacto:** degradação exponencial.
- **Correção:** T-07 — `joinedload`/`selectinload`; agregação com `func.count`.

#### 6. API deprecated — MEDIUM (AP-09)

- **Local:** routes/*.py (13 ocorrências de `Model.query.get(pk)`)
- **Descrição:** `Query.get()` removido na SQLAlchemy 2.0 (usada pela Flask-SQLAlchemy 3.1).
- **Impacto:** dívida técnica; quebra em versões futuras.
- **Correção:** T-08 — `db.session.get(Model, pk)`.

#### 7. Hash de senha exposto na resposta — MEDIUM (AP-12)

- **Local:** models/user.py:16-25
- **Descrição:** `to_dict()` inclui `password`; vaza em POST/PUT/login.
- **Impacto:** permite ataque offline ao hash.
- **Correção:** remover `password` da serialização; schema de saída separado.

#### 8. CRUD de categoria no blueprint de reports — MEDIUM (AP-26)

- **Local:** routes/report_routes.py:157-223
- **Descrição:** CRUD de Category dentro do blueprint `reports`, sem relação semântica.
- **Impacto:** responsabilidade fora do lugar; difícil descoberta.
- **Correção:** extrair `routes/category_routes.py`.

#### 9. Dead code / abstração não usada — LOW (AP-16)

- **Local:** models/task.py:38-60; utils/helpers.py:57-108; services/notification_service.py
- **Descrição:** validators, `is_overdue`, `process_task_data`, `NotificationService` nunca chamados.
- **Impacto:** código enganoso; superfície de manutenção sem benefício.
- **Correção:** ligar as abstrações (usar nos handlers via service) ou remover.

#### 10. Bare `except:` — LOW (AP-15)

- **Local:** task_routes.py, user_routes.py, report_routes.py, helpers.py (11 ocorrências)
- **Descrição:** `except:` engole qualquer exceção, sem log estruturado.
- **Impacto:** bugs silenciosos em produção.
- **Correção:** `except Exception as e` + handler global; logger.

#### 11. Imports não usados e `type()` vs `isinstance()` — LOW (AP-16/AP-17)

- **Local:** app.py:7; routes/task_routes.py:7; utils/helpers.py:3-7
- **Descrição:** `sys`, `json` importados e não usados; `type(x) == list`.
- **Impacto:** ruído; não-idiomático.
- **Correção:** remover imports mortos; usar `isinstance`.

## Gate — Fase 3

Critérios atingidos (11 achados; CRITICAL/HIGH presentes). A Fase 3 melhora a estrutura (services de verdade,
JWT, ORM moderno) sem quebrar os endpoints — validado por boot + endpoints.
