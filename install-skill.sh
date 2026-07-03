#!/usr/bin/env bash
#
# install-skill.sh — instala a skill `refactor-arch` (fonte única) num projeto-alvo.
# Compatível com Claude Code e Gemini CLI (ambos usam SKILL.md + references/).
#
# Uso:
#   bash install-skill.sh <projeto-alvo> [--tool claude|gemini] [--force]
#
#   --tool claude  (default)  -> <alvo>/.claude/skills/refactor-arch/   (invoca com /refactor-arch)
#   --tool gemini             -> <alvo>/.gemini/skills/refactor-arch/   (+ commands/refactor-arch.toml)
#   --force                   -> sobrescreve sem aviso
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$SCRIPT_DIR/skill/refactor-arch"
SKILL_NAME="refactor-arch"

TARGET=""
TOOL="claude"
FORCE=0

usage() {
  echo "Uso: bash install-skill.sh <projeto-alvo> [--tool claude|gemini] [--force]" >&2
  exit 1
}

while [ $# -gt 0 ]; do
  case "$1" in
    --tool)  TOOL="${2:-}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    -h|--help) usage ;;
    -*) echo "Opção desconhecida: $1" >&2; usage ;;
    *) if [ -z "$TARGET" ]; then TARGET="$1"; shift; else echo "Argumento extra: $1" >&2; usage; fi ;;
  esac
done

[ -n "$TARGET" ] || usage
[ -d "$TARGET" ] || { echo "ERRO: projeto-alvo não existe: $TARGET" >&2; exit 1; }
[ -f "$SOURCE/SKILL.md" ] || { echo "ERRO: fonte da skill não encontrada em $SOURCE" >&2; exit 1; }

case "$TOOL" in
  claude) DEST="$TARGET/.claude/skills/$SKILL_NAME" ;;
  gemini) DEST="$TARGET/.gemini/skills/$SKILL_NAME" ;;
  *) echo "ERRO: --tool inválido: '$TOOL' (use claude|gemini)" >&2; exit 1 ;;
esac

if [ -d "$DEST" ] && [ "$FORCE" -eq 0 ]; then
  echo "AVISO: skill já existe em $DEST — sincronizando (idempotente; use --force para silenciar)."
fi

# Cópia idempotente: SKILL.md + SECURITY.md + references/ (remove references antigas para não deixar lixo).
mkdir -p "$DEST"
rm -rf "$DEST/references"
cp "$SOURCE/SKILL.md" "$DEST/SKILL.md"
[ -f "$SOURCE/SECURITY.md" ] && cp "$SOURCE/SECURITY.md" "$DEST/SECURITY.md"
cp -R "$SOURCE/references" "$DEST/references"
echo "OK: skill '$SKILL_NAME' instalada ($TOOL) em: $DEST"

if [ "$TOOL" = "gemini" ]; then
  # Gemini auto-ativa a skill pela descrição; este comando dá também o gatilho explícito /refactor-arch.
  CMD_DIR="$TARGET/.gemini/commands"
  mkdir -p "$CMD_DIR"
  cat > "$CMD_DIR/$SKILL_NAME.toml" <<'TOML'
description = "Audita e refatora o projeto para MVC (3 fases: análise, auditoria com confirmação, refatoração validada)."
prompt = """
Você é a skill refactor-arch. Siga rigorosamente o orquestrador e as referências:

@{.gemini/skills/refactor-arch/SKILL.md}

Execute as 3 fases em ordem. Na Fase 2, PARE e peça confirmação antes de modificar qualquer arquivo.
"""
TOML
  echo "OK: comando Gemini criado em $CMD_DIR/$SKILL_NAME.toml"
fi

echo ""
echo "Pronto. Para usar dentro de '$TARGET':"
if [ "$TOOL" = "claude" ]; then
  echo "  Claude Code:  /refactor-arch"
else
  echo "  Gemini CLI:   /refactor-arch  (ou auto-ativação pela descrição; veja /skills list)"
fi
