# Spec — F06: SKILL.md (orquestrador das 3 fases)

**Feature:** F06 · **provides:** a skill `refactor-arch` (3 fases) · **consumes:** F01–F05

## Contexto

O `SKILL.md` é o cérebro da skill: orquestra Análise → Auditoria → Refatoração, apontando para a
referência certa em cada fase (carga sob demanda). É o ponto onde os dois gates do produto vivem:
**confirmação humana** (Fase 2) e **validação real** (Fase 3).

## Usuários

A ferramenta de agente (Claude Code / Gemini CLI) que carrega e executa a skill; o dev que a invoca.

## Cenários

### Cenário 1: Fase 1 imprime a stack

- **Given** um projeto-alvo com a skill instalada
- **When** o usuário invoca `/refactor-arch`
- **Then** a Fase 1 detecta a stack (via F02) e imprime o resumo `PHASE 1: PROJECT ANALYSIS`.

### Cenário 2: Fase 2 pausa para confirmação

- **Given** a Fase 1 concluída
- **When** a Fase 2 gera o relatório de auditoria
- **Then** a skill **para** e pergunta `Proceed with refactoring (Phase 3)? [y/n]` — e **não modifica nenhum arquivo** sem `y`.

### Cenário 3: Fase 3 valida de verdade

- **Given** confirmação `y` do humano
- **When** a Fase 3 refatora para MVC
- **Then** a skill **sobe a aplicação e exercita os endpoints** e só declara `PHASE 3: REFACTORING COMPLETE` após a execução real.

## Critérios de Aceite

- [ ] 3 fases sequenciais, cada uma referenciando o arquivo correto (F01–F05), rastreável.
- [ ] Fase 2 sempre pausa antes de modificar (gate humano).
- [ ] Fase 3 só declara sucesso após boot + endpoints reais.
- [ ] Frontmatter `name`/`description` compatível com Claude Code e Gemini Agent Skills.

## Fora de Escopo

- A instalação (F07) e a validação automatizada externa (F08).
