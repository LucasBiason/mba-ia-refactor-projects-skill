# Spec — F10: Documentação (README + PRD + specs)

**Feature:** F10 · **provides:** README + PRD + specs · **consumes:** F09

## Contexto

Fecha o pacote do produto com documentação completa e navegável, ligando o trabalho às evidências da execução.

## Usuários

O avaliador e qualquer pessoa que adote a skill.

## Cenários

### Cenário 1: README com as 4 seções

- **Given** o projeto pronto
- **When** abro o `README.md`
- **Then** encontro **A) Análise Manual**, **B) Construção da Skill**, **C) Resultados** e **D) Como Executar** (Claude e Gemini).

### Cenário 2: Resultados reais na seção C

- **Given** a execução concluída (F09)
- **When** a seção C é preenchida
- **Then** traz findings por projeto, antes/depois (`inputs` vs `outputs`), checklist de validação e logs do harness.

### Cenário 3: Rastreabilidade

- **Given** a documentação
- **When** alguém quer entender uma feature
- **Then** o PRD (HUB) liga à spec correspondente em `docs/specs/`, que descreve cenários e critérios.

## Critérios de Aceite

- [ ] README com as 4 seções preenchidas.
- [ ] PRD no formato padrão + 10 specs (uma por feature) com Given/When/Then.
- [ ] Instruções de instalação/execução para Claude e Gemini.

## Fora de Escopo

- Geração automática de documentação (manual, revisada por humano).
