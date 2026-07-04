# Spec — F02: Heurísticas de Análise de Projeto

**Feature:** F02 · **provides:** regras de detecção (linguagem/framework/banco/arquitetura) · **consumes:** —

## Contexto

A Fase 1 precisa detectar a stack **sozinha**, sem configuração manual e sem assumir tecnologia, para que
a skill seja agnóstica. As heurísticas (`references/01-project-analysis.md`) usam arquivos-pista (manifests,
imports, layout) para inferir linguagem, framework, banco, domínio e arquitetura atual.

## Usuários

A skill na Fase 1 (produz o resumo `PHASE 1: PROJECT ANALYSIS`).

## Cenários

### Cenário 1: Projeto Python/Flask

- **Given** um projeto com `requirements.txt` e `import flask`
- **When** a Fase 1 roda
- **Then** detecta linguagem Python, framework Flask (+versão se houver pin) e imprime o resumo da stack.

### Cenário 2: Projeto Node/Express

- **Given** um projeto com `package.json` contendo `express`
- **When** a Fase 1 roda
- **Then** detecta JavaScript/Node.js + Express e o banco (ex.: `sqlite3`/`pg`/`mongoose`).

### Cenário 3: Arquitetura parcial vs monolito

- **Given** um projeto com pastas `models/`, `routes/`, `services/`
- **When** a Fase 1 mapeia a arquitetura
- **Then** classifica como "parcialmente organizado" e aponta onde as fronteiras vazam (ex.: negócio nas rotas).

## Critérios de Aceite

- [ ] Detecta linguagem, framework, banco e domínio nos 3 projetos-amostra.
- [ ] Distingue monolito de camadas parciais.
- [ ] Imprime um resumo legível (linguagem, framework+versão, banco, domínio, nº de arquivos, tabelas).

## Fora de Escopo

- Auditoria de problemas (Fase 2) — aqui só se detecta e mapeia.
