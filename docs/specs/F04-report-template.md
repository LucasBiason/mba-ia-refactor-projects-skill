# Spec — F04: Template do Relatório de Auditoria

**Feature:** F04 · **provides:** formato padronizado do relatório da Fase 2 · **consumes:** F01

## Contexto

A saída da Fase 2 precisa ser consistente, priorizável e rastreável. O template
(`references/03-report-template.md`) define o formato do relatório de auditoria e o gate de confirmação.

## Usuários

A skill na Fase 2 (gera o relatório neste formato) e o revisor que o aprova.

## Cenários

### Cenário 1: Relatório ordenado e rastreável

- **Given** os findings levantados na Fase 2
- **When** o relatório é montado
- **Then** traz cabeçalho (Projeto/Stack/Arquivos), sumário por severidade e findings **ordenados CRITICAL → LOW**, cada um com `AP-NN`, `arquivo:linha`, descrição, impacto e recomendação.

### Cenário 2: Gate de confirmação

- **Given** o relatório finalizado
- **When** a Fase 2 termina
- **Then** o rodapé pergunta `Proceed with refactoring (Phase 3)? [y/n]` e nada é modificado sem `y`.

### Cenário 3: Persistência

- **Given** o relatório do projeto N
- **When** a auditoria conclui
- **Then** é salvo em `reports/audit-project-N.md`.

## Critérios de Aceite

- [ ] Severidades idênticas às do catálogo (F01).
- [ ] Findings ordenados por severidade, cada um com `arquivo:linha`.
- [ ] Inclui o gate de confirmação humana.

## Fora de Escopo

- A lógica de detecção (F01) e a refatoração (F05/F06).
