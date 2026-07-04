# Spec — F08: Harness E2E (`tests-e2e/run_e2e.py`)

**Feature:** F08 · **provides:** inputs/outputs + validação boot/endpoints · **consumes:** F07

## Contexto

A validação não pode depender da declaração do agente. O harness recria a saída a partir dos insumos,
instala a skill e **sobe as aplicações de verdade** para conferir que os endpoints respondem — é a fonte
de verdade do "depois".

## Usuários

Quem valida a refatoração (dev/avaliador) e o processo de execução (F09).

## Cenários

### Cenário 1: Preparar os outputs

- **Given** os 3 projetos pristinos em `tests-e2e/inputs/`
- **When** rodo `python tests-e2e/run_e2e.py --reset`
- **Then** `tests-e2e/outputs/` é recriado a partir dos inputs e a skill é instalada em cada projeto.

### Cenário 2: Validar boot + endpoints

- **Given** os projetos refatorados em `outputs/`
- **When** rodo `python tests-e2e/run_e2e.py`
- **Then** cada app é iniciada, um endpoint é chamado via `curl`, e o resultado é PASS/FAIL por projeto.

### Cenário 3: Falha derruba o harness

- **Given** um projeto que não sobe ou cujo endpoint não responde
- **When** a validação roda
- **Then** o harness sai com código ≠ 0 (não mascara a falha).

## Critérios de Aceite

- [ ] `--reset` prepara os 3 outputs com a skill instalada.
- [ ] A validação cobre os 3 projetos (boot + endpoint).
- [ ] Sai com código ≠ 0 se qualquer projeto falhar.

## Fora de Escopo

- A refatoração em si (passo assistido pelo agente, entre `--reset` e a validação).
