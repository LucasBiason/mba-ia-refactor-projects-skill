# tests-e2e — Harness de validação da skill `refactor-arch`

Prova, de forma reprodutível, que a skill funciona de ponta a ponta nos 3 projetos-amostra.

## Estrutura

```
tests-e2e/
├── inputs/      # INSUMOS: os 3 projetos legados pristinos (o "ANTES"). Read-only — nunca editar.
│   ├── code-smells-project/    # Python/Flask — e-commerce (monolito)
│   ├── ecommerce-api-legacy/   # Node.js/Express — LMS com checkout (God Object)
│   └── task-manager-api/       # Python/Flask — task manager (parcialmente organizado)
├── outputs/     # SAÍDA: cópia dos inputs + skill instalada + refatorado (o "DEPOIS"). Gerado.
└── run_e2e.py   # prepara (--reset) e valida (boot + endpoints)
```

## Fluxo completo, passo a passo (execução manual da skill)

### 1. Preparar o "depois" a partir do pristino

```bash
python tests-e2e/run_e2e.py --reset            # Claude Code
python tests-e2e/run_e2e.py --reset --tool gemini   # Gemini CLI
```

Isso **apaga `outputs/`**, recria a partir de `inputs/` (pristino) e instala a skill
(`.claude/skills/refactor-arch/`, ou `.gemini/skills/…`) em cada projeto.

### 2. Rodar a skill em cada projeto — as 3 fases, com a pausa

Entre em cada projeto e invoque a skill:

```bash
cd tests-e2e/outputs/code-smells-project
claude "/refactor-arch"      # no Gemini CLI: /refactor-arch (ou auto-ativação pela descrição)
```

- **Fase 1 (Análise):** imprime o resumo da stack (linguagem, framework, banco, arquitetura).
- **Fase 2 (Auditoria):** gera o relatório em `reports/audit-project-<N>.md` e **PARA**, perguntando
  `Proceed with refactoring (Phase 3)? [y/n]`. **Revise o relatório antes de responder.**
- **Fase 3 (Refatoração):** só após `y` — reestrutura para MVC e valida boot + endpoints.

Repita para `outputs/ecommerce-api-legacy` e `outputs/task-manager-api`.

### 3. Validação automática final

```bash
python tests-e2e/run_e2e.py
```

Para cada projeto: instala dependências, **sobe a app numa porta exclusiva** e faz o probe HTTP.
Esperado: **3/3** com rota pública `200` e rota protegida `401`. Sai com código `!= 0` se algo falhar.

## Portas de teste (e o "orfanato de porta")

Cada projeto sobe numa **porta física distinta** no harness:

| Projeto              | Porta (harness) | Rota pública (200) | Rota protegida (401)              |
| -------------------- | --------------- | ------------------ | --------------------------------- |
| code-smells-project  | 5001            | `GET /produtos`    | —                                 |
| ecommerce-api-legacy | 5002            | `GET /api/courses` | `GET /api/admin/financial-report` |
| task-manager-api     | 5003            | `GET /tasks`       | `POST /tasks`                     |

**Por que portas distintas:** se dois apps usassem a mesma porta (ex.: 5000) e um processo antigo
ficasse preso nela — comum com o **reloader do Flask em debug**, cujo processo-filho sobrevive ao
`kill` do pai — o probe do projeto seguinte bateria no app errado, e um `404` poderia passar por engano.
Por isso o harness: sobe cada app com `PORT=<porta>` e `FLASK_DEBUG=0` (sem reloader), no seu próprio
process group, e ao final **mata o process group inteiro** (`os.killpg`) — encerrando também os filhos
do reloader. O probe cobra o código exato (200/401); `404`/`405`/`5xx` **reprovam**.

> **Importante:** se você mudar a porta no código de um projeto, alinhe a porta correspondente no array
> `PROJECTS` do `run_e2e.py`.

## Antes / depois

O "antes" são os `inputs/` (e o histórico git); o "depois" são os `outputs/`. O `diff` entre as duas
pastas é a evidência da refatoração. Os relatórios de auditoria ficam em `../reports/`.
