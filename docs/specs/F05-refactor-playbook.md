# Spec — F05: Playbook de Refatoração

**Feature:** F05 · **provides:** ≥8 transformações antes/depois · **consumes:** F01, F03

## Contexto

A Fase 3 precisa de padrões concretos de transformação para corrigir cada anti-pattern rumo ao MVC. O
playbook (`references/05-refactor-playbook.md`) traz transformações `T-NN` com exemplo antes/depois, cada
uma ligada a um anti-pattern (F01) e a uma regra MVC (F03).

## Usuários

A skill na Fase 3 (aplica as transformações apontadas no relatório).

## Cenários

### Cenário 1: Corrigir SQL Injection

- **Given** um achado `AP-02` (SQL Injection) no relatório
- **When** a Fase 3 consulta o playbook
- **Then** aplica `T-02` (query parametrizada / ORM) com o exemplo antes/depois.

### Cenário 2: Corrigir API deprecated

- **Given** um achado `AP-09` (`Query.get()`)
- **When** a Fase 3 consulta o playbook
- **Then** aplica `T-08` substituindo por `db.session.get(Model, pk)`.

### Cenário 3: Rastreabilidade

- **Given** qualquer transformação do playbook
- **When** ela é lida
- **Then** referencia um `AP-NN` do catálogo e uma camada/regra do MVC (F03).

## Critérios de Aceite

- [ ] ≥ 8 transformações (entrega 12) com exemplo antes/depois.
- [ ] Cada transformação rastreável a um anti-pattern (F01) e a uma regra MVC (F03).
- [ ] Cobre os casos críticos vistos nos fixtures (secret, SQLi, senha, God Class, auth, N+1, deprecated).

## Fora de Escopo

- Detecção (F01) e formato do relatório (F04).
