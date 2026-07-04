# Spec — F07: Instalador (`install-skill.sh`)

**Feature:** F07 · **provides:** instalação da fonte única no alvo (Claude/Gemini) · **consumes:** F06

## Contexto

A skill é fonte única em `skill/refactor-arch/`. O instalador a copia para o projeto-alvo no path da
ferramenta escolhida, sem nunca editar a skill no alvo — é o que a torna **instalável e portável**.

## Usuários

O mantenedor que instala a skill num projeto; o harness (F08), que chama o instalador.

## Cenários

### Cenário 1: Instalar para Claude Code

- **Given** um projeto-alvo existente
- **When** rodo `bash install-skill.sh <alvo>`
- **Then** `SKILL.md` + `references/` são copiados para `<alvo>/.claude/skills/refactor-arch/`.

### Cenário 2: Instalar para Gemini CLI

- **Given** `--tool gemini`
- **When** rodo o instalador
- **Then** a skill vai para `<alvo>/.gemini/skills/refactor-arch/` **e** é criado `<alvo>/.gemini/commands/refactor-arch.toml` (gatilho `/refactor-arch`).

### Cenário 3: Idempotência

- **Given** a skill já instalada
- **When** rodo o instalador de novo
- **Then** ele re-sincroniza as referências sem quebrar (rodar 2× é seguro).

### Cenário 4: Alvo inválido

- **Given** um caminho de alvo que não existe
- **When** rodo o instalador
- **Then** ele falha com mensagem clara e código de erro ≠ 0.

## Critérios de Aceite

- [ ] Instala íntegro (SKILL.md + references) no path correto de cada ferramenta.
- [ ] Gemini recebe também o comando `/refactor-arch`.
- [ ] Idempotente; valida a existência do alvo.

## Fora de Escopo

- Publicação da skill num registro/marketplace (manual, fora do escopo).
