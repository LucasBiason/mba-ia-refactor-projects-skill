# refactor-arch — como a skill funciona

Skill (Claude Code / Gemini CLI) que **audita e refatora um projeto legado para o padrão MVC**, de forma
**agnóstica de tecnologia**. Este documento explica o funcionamento de forma didática; o comportamento
executável vive em [`SKILL.md`](SKILL.md) e nos arquivos de [`references/`](references/).

## Sumário

- [1. A ideia central](#1-a-ideia-central)
- [2. Anatomia da skill](#2-anatomia-da-skill)
- [3. Fluxo de execução (diagrama)](#3-fluxo-de-execução-diagrama)
- [4. As 3 fases em detalhe](#4-as-3-fases-em-detalhe)
- [5. As duas regras invioláveis](#5-as-duas-regras-invioláveis)
- [6. Como instalar e usar](#6-como-instalar-e-usar)
- [7. A arquitetura-alvo (MVC)](#7-a-arquitetura-alvo-mvc)

---

## 1. A ideia central

Sanear um projeto legado é um trabalho que normalmente depende da experiência de um sênior: reconhecer os
problemas, priorizá-los e reestruturar sem quebrar. A skill **encapsula esse conhecimento** em arquivos de
referência e o executa em **3 fases sequenciais**, guiada por dois princípios que dão confiança ao resultado:

- **Gate humano** — a skill **pausa** e mostra o relatório **antes** de tocar em qualquer arquivo.
- **Validação real** — no fim, ela **sobe a aplicação e exercita os endpoints**; só declara sucesso após
  execução de verdade, nunca por "achismo".

## 2. Anatomia da skill

O `SKILL.md` é o **orquestrador**: define a ordem das fases e aponta **qual referência ler em cada uma**.
As referências são carregadas **sob demanda** (_progressive disclosure_) — a skill só lê o arquivo da fase
atual, mantendo o contexto do agente leve.

```mermaid
flowchart LR
    SKILL["SKILL.md<br/>(orquestrador das 3 fases)"]

    subgraph REF["references/ — carregadas sob demanda"]
        R1["01-project-analysis<br/>heurísticas de detecção"]
        R2["02-antipattern-catalog<br/>26 anti-patterns + severidade"]
        R3["03-report-template<br/>formato do relatório"]
        R4["04-mvc-guidelines<br/>arquitetura MVC alvo"]
        R5["05-refactor-playbook<br/>12 transformações antes/depois"]
    end

    SKILL -->|Fase 1| R1
    SKILL -->|Fase 2| R2
    SKILL -->|Fase 2| R3
    SKILL -->|Fase 3| R4
    SKILL -->|Fase 3| R5

    R2 -. severidades .-> R3
    R2 -. cada AP-NN .-> R5
    R4 -. cada regra .-> R5
```

| Arquivo                     | Papel                                                          | Usado na |
| --------------------------- | -------------------------------------------------------------- | -------- |
| `SKILL.md`                  | orquestrador das 3 fases                                       | todas    |
| `01-project-analysis.md`    | heurísticas: linguagem, framework, banco, domínio, arquitetura | Fase 1   |
| `02-antipattern-catalog.md` | 26 anti-patterns com severidade e sinal de detecção            | Fase 2   |
| `03-report-template.md`     | formato padronizado do relatório de auditoria                  | Fase 2   |
| `04-mvc-guidelines.md`      | regras das camadas MVC (o alvo da refatoração)                 | Fase 3   |
| `05-refactor-playbook.md`   | 12 transformações antes/depois, uma por anti-pattern           | Fase 3   |

Fora do fluxo de fases, a skill traz `SECURITY.md` (postura de segurança / auditoria OWASP Agentic Skills
Top 10) e este `README.md`. Nenhum dos dois é lido em runtime — são documentação; o instalador copia
`SKILL.md`, `SECURITY.md` e `references/` para o alvo (não o `README.md`).

## 3. Fluxo de execução (diagrama)

```mermaid
flowchart TD
    START([Dev roda /refactor-arch no projeto]) --> P1

    subgraph P1["FASE 1 — Análise (read-only)"]
        direction TB
        P1a[Ignora node_modules / .venv / dist / caches] --> P1b[Detecta linguagem, framework e versão]
        P1b --> P1c[Detecta banco: no código E no .env/config]
        P1c --> P1d[Classifica arquitetura por sinais de acoplamento]
        P1d --> P1e[/Imprime PHASE 1: PROJECT ANALYSIS/]
    end
    P1 --> P2

    subgraph P2["FASE 2 — Auditoria (read-only)"]
        direction TB
        P2a[Cruza o código contra os 26 anti-patterns] --> P2b[Cada achado: severidade + AP-NN + arquivo:linha]
        P2b --> P2c[Ordena CRITICAL → LOW no template]
        P2c --> P2d[(Salva reports/audit-project-N.md)]
    end
    P2 --> GATE{{"PAUSA obrigatória:<br/>Proceed with refactoring? [y/n]"}}
    GATE -- "n" --> HALT([Encerra. Nenhum arquivo é tocado.])
    GATE -- "y" --> P3

    subgraph P3["FASE 3 — Refatoração (modifica o código)"]
        direction TB
        P3a[Cria camadas MVC:<br/>config / models / services / controllers / routes / middlewares] --> P3b[Aplica a transformação T-NN de cada anti-pattern]
        P3b --> P3c[Sobe a app e exercita os endpoints]
        P3c --> CHECK{Boot OK e<br/>endpoints respondem?}
        CHECK -- "não — ajusta e repete (2–4x)" --> P3b
        CHECK -- "sim" --> P3d[/Imprime PHASE 3: REFACTORING COMPLETE/]
    end
    P3 --> DONE([Projeto em MVC, validado])
```

## 4. As 3 fases em detalhe

### Fase 1 — Análise _(não modifica nada)_

Detecta a **stack** e mapeia a **arquitetura atual**, usando `01-project-analysis.md`. Pontos-chave:

- **Ignora dependências e artefatos** (`node_modules/`, `.venv/`, `dist/`, caches) ao contar arquivos —
  senão a contagem infla e mente.
- Detecta o **banco em duas frentes**: pelos drivers/ORM no código **e** por strings de conexão em
  `.env`/`config`/`docker-compose` (pega um Postgres declarado só por env, por exemplo).
- Classifica a arquitetura por **sinais concretos de acoplamento** (ex.: um handler de rota que faz
  `cursor.execute`/`Model.query`), não por impressão.
- **Saída:** o bloco `PHASE 1: PROJECT ANALYSIS`.

### Fase 2 — Auditoria _(não modifica nada — e pausa no fim)_

Cruza o código contra o **catálogo de 26 anti-patterns** (`02-antipattern-catalog.md`) e monta o relatório
no formato de `03-report-template.md`:

- Cada achado leva **severidade** (CRITICAL/HIGH/MEDIUM/LOW), o **`AP-NN`** do catálogo, o **`arquivo:linha`**
  exato, o impacto e a correção.
- Os achados são **ordenados por severidade** (CRITICAL → LOW).
- **Saída:** `reports/audit-project-N.md`.
- **Gate:** a skill **para** e pergunta `Proceed with refactoring (Phase 3)? [y/n]`. Sem `y`, nada é modificado.

### Fase 3 — Refatoração _(só após o `y` — aqui o código muda)_

Aplica o **playbook** (`05-refactor-playbook.md`) rumo às **guidelines MVC** (`04-mvc-guidelines.md`):

- Reestrutura em camadas (config, models/repositórios, services, controllers, routes/views, middlewares,
  entry point), eliminando os anti-patterns do relatório e **preservando o comportamento dos endpoints**.
- **Valida de verdade:** sobe a app e chama os endpoints; se algo falha, ajusta e repete (2–4 iterações
  são normais).
- **Saída:** o bloco `PHASE 3: REFACTORING COMPLETE` com a nova estrutura e o checklist de validação.

## 5. As duas regras invioláveis

1. **A Fase 2 sempre pausa** para confirmação humana antes de modificar qualquer arquivo — ninguém
   refatora às cegas.
2. **A Fase 3 só declara sucesso após execução real** (a app sobe e os endpoints respondem) — a evidência
   é objetiva, não uma afirmação do agente.

## 6. Como instalar e usar

```bash
# Instalar a skill num projeto-alvo
bash install-skill.sh caminho/do/projeto                 # Claude Code (padrão)
bash install-skill.sh caminho/do/projeto --tool gemini   # Gemini CLI

# Usar: dentro do projeto, invoque a skill
/refactor-arch      # no Gemini, também auto-ativa pela descrição
```

Validação reprodutível dos projetos-amostra (no repositório): `python tests-e2e/run_e2e.py`.

## 7. A arquitetura-alvo (MVC)

O destino da Fase 3 (detalhado em `04-mvc-guidelines.md`):

| Camada                    | Responsabilidade                                                       |
| ------------------------- | ---------------------------------------------------------------------- |
| **Config**                | settings e segredos via ambiente (nada hardcoded)                      |
| **Models / Repositories** | acesso a dados (queries parametrizadas / ORM); sem HTTP nem negócio    |
| **Services**              | regras de negócio e casos de uso; reutilizáveis; sem HTTP              |
| **Controllers**           | orquestram: recebem input validado, chamam serviços, devolvem resposta |
| **Routes / Views**        | camada HTTP: recebem o request, chamam o controller, serializam        |
| **Middlewares**           | auth e tratamento de erro centralizado                                 |
| **Entry point**           | composition root: cria o app e conecta as camadas                      |

Severidades usadas na auditoria, ancoradas em MVC + SOLID: **CRITICAL** (segurança/arquitetura graves) ·
**HIGH** (violações fortes de MVC/SOLID) · **MEDIUM** (padronização/performance) · **LOW** (legibilidade).
