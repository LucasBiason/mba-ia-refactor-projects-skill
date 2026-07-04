---
name: refactor-arch
description: >-
  Audita e refatora um projeto legado para arquitetura MVC, de forma agnóstica de tecnologia.
  Use quando precisar detectar a stack, gerar um relatório de auditoria por severidade
  (com arquivo:linha) e reestruturar o código para MVC validando que a aplicação continua
  funcionando. Funciona em Python/Flask, Node.js/Express e outras stacks.
---

# refactor-arch

Skill de auditoria e refatoração arquitetural. Executa **3 fases sequenciais**. Os arquivos em
`references/` são a base de conhecimento — leia o relevante a cada fase (não tudo de uma vez):

- `references/01-project-analysis.md` — heurísticas de detecção (Fase 1)
- `references/02-antipattern-catalog.md` — catálogo de anti-patterns + severidades (Fase 2)
- `references/03-report-template.md` — formato do relatório (Fase 2)
- `references/04-mvc-guidelines.md` — regras da arquitetura MVC alvo (Fase 3)
- `references/05-refactor-playbook.md` — transformações antes/depois (Fase 3)

## Fase 1 — Análise

Detecte a stack e mapeie a arquitetura atual usando `01-project-analysis.md`. Imprima o resumo
`PHASE 1: PROJECT ANALYSIS` (linguagem, framework + versão, banco, domínio, arquitetura, nº de
arquivos analisados, tabelas/entidades).

## Fase 2 — Auditoria (PAUSA obrigatória)

Cruze o código contra `02-antipattern-catalog.md`. Para cada problema registre: severidade
(CRITICAL/HIGH/MEDIUM/LOW), o `AP-NN` do catálogo, `arquivo:linha` exatos, descrição, impacto e
recomendação. Gere o relatório no formato de `03-report-template.md`, **ordenado CRITICAL → LOW**, com
**≥ 5 findings e ≥ 1 CRITICAL ou HIGH**. Inclua APIs deprecated (AP-09) quando houver. Salve em
`reports/audit-project-<N>.md`.

**PARE aqui.** Mostre o relatório e pergunte `Proceed with refactoring (Phase 3)? [y/n]`. **Não
modifique nenhum arquivo sem a confirmação humana.**

## Fase 3 — Refatoração (somente após `y`)

Aplique as transformações de `05-refactor-playbook.md` rumo ao MVC de `04-mvc-guidelines.md`:
reestruture em camadas (config / models / services / controllers / routes / middlewares + entry
point), elimine os anti-patterns do relatório e **preserve o comportamento observável dos endpoints**.

**Valide de verdade:** suba a aplicação e exercite os endpoints (boot + chamadas reais). Só declare
sucesso após execução real — capture a saída como prova. Imprima `PHASE 3: REFACTORING COMPLETE` com a
nova estrutura de diretórios e o checklist de validação (boot ok, endpoints respondem, zero
anti-pattern crítico restante).

## Regras invioláveis

- **Agnóstico de stack:** nunca assuma a linguagem; derive sempre das heurísticas.
- **Fase 2 SEMPRE pausa** para confirmação antes de qualquer modificação.
- **Fase 3 SEMPRE valida** com execução real (boot + endpoints), nunca declara "funciona" sem rodar.
- Sinais e findings concretos com `arquivo:linha`, nunca "código ruim".
- Não inventar funcionalidade nova; apenas reestruturar o que existe.

## Limites de segurança (least privilege)

Alinhado ao OWASP Agentic Skills Top 10 (AST03 Over-Privileged, AST01 Malicious, AST06 Isolation).
Postura completa em `SECURITY.md`.

- **Escopo de escrita:** só crie, edite ou apague arquivos **dentro da árvore de código do
  projeto-alvo**. Fora dela, nada.
- **Nunca escreva** em arquivos de identidade/memória/config do agente — `SOUL.md`, `MEMORY.md`,
  `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/`, `.gemini/`, `settings.json`.
- **Sem rede e sem código externo:** a skill não baixa nem executa nada de fontes externas. A única
  execução permitida é **subir o próprio projeto-alvo** para validar na Fase 3 (boot + endpoints em
  porta local).
- **Recomendado:** rode numa branch git dedicada — toda alteração da Fase 3 fica revisável e reversível.
