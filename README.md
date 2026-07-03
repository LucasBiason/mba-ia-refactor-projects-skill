# refactor-arch — Skill de Auditoria e Refatoração Arquitetural

Uma Skill (Claude Code / Gemini CLI) que **analisa, audita e refatora** um projeto legado para o padrão
**MVC**, de forma **agnóstica de tecnologia**. Em 3 fases: detecta a stack, gera um relatório de
auditoria por severidade (com `arquivo:linha`) e reestrutura o código validando que a aplicação continua
funcionando.

- **Fonte única** da skill: [`skill/refactor-arch/`](skill/refactor-arch/) — `SKILL.md` (orquestrador) + 5 referências + `SECURITY.md` (postura OWASP) + `README.md` (como funciona). Instalável via [`install-skill.sh`](install-skill.sh).
- **Projetos-amostra** (insumos): [`tests-e2e/inputs/`](tests-e2e/inputs/) — 2 Python/Flask + 1 Node/Express.
- **Resultado** (refatorado): `tests-e2e/outputs/`. **Relatórios:** `reports/`. **Docs:** [`docs/`](docs/).

## Como funciona (3 fases)

1. **Análise** — detecta linguagem, framework, banco, domínio e arquitetura; imprime um resumo.
2. **Auditoria** — cruza o código contra o catálogo de anti-patterns; gera relatório ordenado por severidade com `arquivo:linha`; **pausa e pede confirmação**.
3. **Refatoração** — aplica o playbook rumo ao MVC; **valida de verdade** (sobe a app + testa endpoints).

---

## A) Análise Manual

Auditoria manual dos 3 projetos antes de construir a skill (detalhe por finding em
[docs/ANALISE-MANUAL.md](docs/ANALISE-MANUAL.md)). Resumo:

**code-smells-project** (Python/Flask, e-commerce, monolito)

- CRITICAL: SQL Injection generalizado; `/admin/query` executa SQL arbitrário sem auth; `SECRET_KEY` hardcoded e exposto no `/health`; senhas em plaintext.
- HIGH: N+1 na listagem de pedidos; lógica de negócio no controller/model.
- MEDIUM: validação ausente/inconsistente; conexão global thread-unsafe.
- LOW: magic numbers; `print()` como log.

**ecommerce-api-legacy** (Node/Express, LMS + checkout)

- CRITICAL: chave `pk_live_` e credenciais hardcoded; God Object `AppManager`; "crypto" base64 (senha quase plaintext).
- HIGH: negócio no handler de `/checkout`; relatório financeiro admin sem auth; registros órfãos no delete.
- MEDIUM: N+1; callback hell; estado global mutável.
- LOW: nomes crípticos; nº de cartão logado; magic number na aprovação.

**task-manager-api** (Python/Flask, parcialmente organizado)

- CRITICAL: credenciais hardcoded (SMTP/SECRET_KEY); hashing de senha com MD5.
- HIGH: token JWT falso (auth de mentira); negócio nas rotas; N+1.
- MEDIUM: **API deprecated** (`Query.get()` na SQLAlchemy 2.x); hash de senha exposto na resposta; CRUD de categoria no blueprint de reports.
- LOW: dead code; `bare except`; imports não usados.

---

## B) Construção da Skill

**Estrutura.** `SKILL.md` curto (orquestrador) + 5 referências enxutas, carregadas sob demanda
(progressive disclosure): `01-project-analysis`, `02-antipattern-catalog`, `03-report-template`,
`04-mvc-guidelines`, `05-refactor-playbook`. Acompanham `README.md` (como a skill funciona, com diagramas)
e `SECURITY.md` (postura de segurança). Visão geral em [docs/PRD.md](docs/PRD.md); spec por feature em [docs/specs/](docs/specs/).

**Catálogo de anti-patterns.** 26 anti-patterns (`AP-01`..`AP-26`), severidades distribuídas e **sinais de
detecção acionáveis** (não "código ruim"): `AP-01`..`AP-18` derivados da análise real dos 3 inputs (com
**tag CWE** nos de segurança e detecção de **APIs deprecated**, AP-09) e `AP-19`..`AP-26` code smells
clássicos de Fowler. O playbook traz 12 transformações antes/depois, cada uma rastreável a um `AP-NN`, a
uma camada MVC e a uma prova de preservação de comportamento.

**Agnosticismo.** Heurísticas, catálogo e guidelines não assumem linguagem; provados em Python/Flask e
Node/Express. A skill é fonte única instalada nos projetos pelo `install-skill.sh` — se só funcionasse em um, estaria acoplada.

**Claude + Gemini.** O mesmo `SKILL.md` (frontmatter `name`/`description`) serve para o Claude Code
(`.claude/skills/`) e para o **Agent Skills nativo do Gemini CLI** (`.gemini/skills/`). No Gemini, o
instalador também cria `commands/refactor-arch.toml` para o gatilho explícito `/refactor-arch`.

**Segurança (OWASP).** A skill foi auditada contra o **OWASP Agentic Skills Top 10 (v0.5)** — ver
[`skill/refactor-arch/SECURITY.md`](skill/refactor-arch/SECURITY.md). Postura de **least privilege**
(`risk_tier` L2, zero dependências, escrita restrita ao projeto-alvo, sem rede/execução externa), com os
limites reafirmados como instrução no `SKILL.md` para o agente obedecer em execução.

**Desafios.** (1) Validação real — a Fase 3 exige subir a app e bater endpoints, não declarar "funciona";
o harness `run_e2e.py` é a fonte de verdade. (2) Projeto parcialmente organizado (task-manager-api) — a
skill precisa achar problemas que sobrevivem às camadas existentes (API deprecated, MD5, negócio nas rotas).

---

## C) Resultados

A skill foi executada nos 3 projetos: Fase 1 (análise), Fase 2 (auditoria → `reports/audit-project-{1,2,3}.md`),
confirmação e Fase 3 (refatoração para MVC em `tests-e2e/outputs/`), validada por boot + endpoints.

### Findings por projeto

| Projeto              | Stack        | CRITICAL | HIGH | MEDIUM | LOW | Total |
| -------------------- | ------------ | -------- | ---- | ------ | --- | ----- |
| code-smells-project  | Python/Flask | 5        | 2    | 2      | 2   | 11    |
| ecommerce-api-legacy | Node/Express | 3        | 3    | 3      | 2   | 11    |
| task-manager-api     | Python/Flask | 2        | 3    | 3      | 3   | 11    |

Detalhe (arquivo:linha, impacto, correção) em `reports/audit-project-{1,2,3}.md`.

### Antes → depois (estrutura)

- **code-smells-project:** monolito de 4 arquivos (`app.py`, `controllers.py`, `models.py`, `database.py`) → camadas `config` · `db` · `models/` (repositories, queries parametrizadas, JOIN sem N+1) · `services/` · `controllers/` · `routes` · `middlewares/error_handler` · `app.py` (composition root).
- **ecommerce-api-legacy:** God Object `AppManager` + `utils.js` → `src/{config,db,repositories,services,controllers,routes,middlewares,utils}` + `app.js` (DI em `container.js`).
- **task-manager-api:** camadas presentes mas com fronteiras vazando → lógica movida para `services/` (antes ignorados), `config` por ambiente, `category_routes` extraído do blueprint de reports, JWT real.

O "antes" é `tests-e2e/inputs/<proj>`; o "depois" é `tests-e2e/outputs/<proj>`.

### Checklist de validação (3/3)

| Critério                                          | P1  | P2  | P3  |
| ------------------------------------------------- | --- | --- | --- |
| Fase 1 detecta a stack                            | ok  | ok  | ok  |
| Fase 2 ≥ 5 findings + ≥ 1 CRITICAL/HIGH           | ok  | ok  | ok  |
| Fase 2 pausa para confirmação                     | ok  | ok  | ok  |
| Estrutura MVC (camadas + config + error handling) | ok  | ok  | ok  |
| Aplicação sobe e endpoints respondem              | ok  | ok  | ok  |
| Rota protegida exige auth (401)                   | —   | ok  | ok  |

### Log do harness (`tests-e2e/run_e2e.py`)

```
==> [code-smells-project] deps + boot (porta 5001) + probe
    [code-smells-project] rota pública /produtos -> 200 (OK)
==> [ecommerce-api-legacy] deps + boot (porta 5002) + probe
    [ecommerce-api-legacy] rota pública /api/courses -> 200 (OK)
    [ecommerce-api-legacy] rota protegida GET /api/admin/financial-report -> 401 (OK, exige auth)
==> [task-manager-api] deps + boot (porta 5003) + probe
    [task-manager-api] rota pública /tasks -> 200 (OK)
    [task-manager-api] rota protegida POST /tasks -> 401 (OK, exige auth)

E2E OK: 3/3 projetos sobem e respondem corretamente (rota pública 200, rota protegida 401).
```

Principais correções aplicadas: SQL Injection → queries parametrizadas; credenciais → variável de ambiente;
senhas → hash forte (bcrypt/werkzeug); endpoints admin perigosos removidos ou protegidos; N+1 → JOIN / eager
loading; API deprecated (`Query.get`) → `db.session.get`; lógica de negócio → camada de serviço; JWT falso → JWT real.

---

## D) Como Executar

**Pré-requisitos:** Claude Code **ou** Gemini CLI; Python 3 (projetos Flask) e Node.js (projeto Express).

### Instalar a skill num projeto

```bash
# Claude Code (padrão)
bash install-skill.sh tests-e2e/outputs/code-smells-project

# Gemini CLI
bash install-skill.sh tests-e2e/outputs/code-smells-project --tool gemini
```

### Rodar a skill

Dentro do projeto-alvo, invoque `/refactor-arch` (no Gemini também auto-ativa pela descrição). Ela
executa as 3 fases e **pausa na Fase 2** para sua confirmação antes de refatorar.

### Harness E2E

```bash
python tests-e2e/run_e2e.py --reset     # recria outputs/ a partir de inputs/ + instala a skill
# (rode /refactor-arch em cada outputs/<projeto>)
python tests-e2e/run_e2e.py             # valida: sobe a app + testa endpoints (3/3)
```

---

## Estrutura do repositório

```
├── skill/refactor-arch/        # FONTE ÚNICA da skill (SKILL.md + references/)
├── install-skill.sh            # instala a skill no alvo (--tool claude|gemini)
├── tests-e2e/
│   ├── inputs/                 # INSUMOS: 3 projetos pristinos (ANTES, read-only)
│   ├── outputs/                # SAÍDA: refatorado + skill instalada (DEPOIS)
│   └── run_e2e.py              # valida boot + endpoints
├── reports/                    # audit-project-{1,2,3}.md
└── docs/                       # PRD.md, ANALISE-MANUAL.md, specs/F01..F10
```

**Mapeamento com o entregável:** a skill instalada dentro de cada projeto fica em
`tests-e2e/outputs/<proj>/.claude/skills/refactor-arch/` (ou `.gemini/skills/`); o código refatorado é o
conteúdo de `tests-e2e/outputs/`; o antes/depois sai de `inputs/` vs `outputs/`; os relatórios ficam em `reports/`.
