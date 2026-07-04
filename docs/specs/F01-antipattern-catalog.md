# Spec — F01: Catálogo de Anti-Patterns

**Feature:** F01 · **provides:** catálogo de anti-patterns (≥8, severidades, sinais acionáveis, APIs deprecated) · **consumes:** —

## Contexto

A Fase 2 (auditoria) precisa de uma base de conhecimento que diga **o que procurar** e **como classificar**.
Sem isso, a detecção vira "código ruim" — vago e não acionável. O catálogo (`references/02-antipattern-catalog.md`)
encapsula esse conhecimento, derivado da análise real dos 3 projetos-amostra e complementado com code
smells clássicos de manutenibilidade (Fowler, _Refactoring_).

## Usuários

A própria skill na Fase 2 (consulta o catálogo para gerar findings) e o desenvolvedor/revisor que lê o relatório.

## Cenários

### Cenário 1: Credencial hardcoded vira CRITICAL

- **Given** um arquivo com `SECRET_KEY = "..."` literal (ou senha/chave em código)
- **When** a Fase 2 cruza o código contra o catálogo
- **Then** o achado é classificado como `AP-01` / CRITICAL, com `arquivo:linha` e a recomendação de mover para config + env.

### Cenário 2: API deprecated é detectada

- **Given** uso de `Model.query.get(pk)` (removido na SQLAlchemy 2.x)
- **When** o catálogo é aplicado
- **Then** é sinalizado `AP-09` (Deprecated API) / MEDIUM, recomendando o equivalente moderno (`db.session.get`).

### Cenário 3: Cobertura de severidades

- **Given** um projeto com problemas variados
- **When** o catálogo é consultado
- **Then** há anti-patterns disponíveis em **todos os níveis** (CRITICAL, HIGH, MEDIUM, LOW) para classificar cada achado.

### Cenário 4: Code smell de manutenibilidade (Fowler)

- **Given** a mesma lógica de validação duplicada em vários handlers
- **When** o catálogo é aplicado
- **Then** é sinalizado `AP-19` (Duplicated Code) / MEDIUM, com a recomendação de extrair a função e reutilizar.

## Critérios de Aceite

- [ ] ≥ 8 anti-patterns no catálogo (entrega 26), com pelo menos um de cada severidade.
- [ ] Inclui detecção de **APIs deprecated**.
- [ ] Cada item tem um **sinal de detecção acionável** (o que procurar), não descrição genérica.
- [ ] Cada item aponta o alvo de refatoração (rastreável ao playbook F05).

## Fora de Escopo

- A correção em si (responsabilidade do playbook — F05).
- Regras específicas de um único framework (o catálogo é agnóstico).
