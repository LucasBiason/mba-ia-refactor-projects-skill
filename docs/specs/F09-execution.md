# Spec — F09: Execução nos 3 projetos + relatórios

**Feature:** F09 · **provides:** outputs refatorados + `reports/audit-project-{1,2,3}.md` · **consumes:** F06, F08

## Contexto

É a prova de que a skill é agnóstica e funciona de ponta a ponta: rodar `/refactor-arch` nos 3
projetos-amostra (2 Python/Flask + 1 Node/Express) e gerar as evidências (relatórios + código refatorado
validado). O dono revisa cada relatório antes de autorizar a refatoração daquele projeto.

## Usuários

O dono (revisa e aprova cada relatório); o avaliador (confere os resultados).

## Cenários

### Cenário 1: Auditoria por projeto (com gate)

- **Given** a skill instalada no projeto N
- **When** rodo `/refactor-arch` e ele chega à Fase 2
- **Then** gera `reports/audit-project-N.md` com **≥ 5 findings** e **≥ 1 CRITICAL/HIGH**, e pede confirmação.

### Cenário 2: Revisão humana antes de refatorar

- **Given** o relatório do projeto N gerado
- **When** o dono revisa e responde `y`
- **Then** a Fase 3 refatora; sem `y`, nada é modificado naquele projeto.

### Cenário 3: App funciona após refatorar (3/3)

- **Given** o projeto N refatorado em `outputs/`
- **When** o harness valida
- **Then** a aplicação sobe e os endpoints respondem — para os 3 projetos.

## Critérios de Aceite

- [ ] 3/3: Fase 1 detecta a stack corretamente.
- [ ] 3/3: Fase 2 com ≥ 5 findings e ≥ 1 CRITICAL/HIGH, e gate de confirmação.
- [ ] 3/3: Fase 3 deixa a aplicação subindo e respondendo (validado pelo harness).
- [ ] 3 relatórios em `reports/` no formato do template (F04).

## Fora de Escopo

- Adicionar funcionalidade nova aos projetos (só reestruturar para MVC).
