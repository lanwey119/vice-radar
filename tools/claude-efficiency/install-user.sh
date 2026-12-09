#!/usr/bin/env bash
# Instala el sistema de eficiencia a nivel de usuario (~/.claude). Idempotente y reversible (uninstall-user.sh).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; C="$HOME/.claude"; ts=$(date +%Y%m%d-%H%M%S); B="$C/backups/efficiency-$ts"
command -v jq >/dev/null || { echo "Falta jq"; exit 1; }
mkdir -p "$C/agents" "$C/profiles" "$B"
for f in settings.json CLAUDE.md agents/scout.md statusline.sh; do [ -e "$C/$f" ] && install -D -m 600 "$C/$f" "$B/$f"; done
echo "Copia de seguridad: $B"
# CLAUDE.md: bloque marcado (reemplaza si existe)
touch "$C/CLAUDE.md"; sed -i.bak '/<!-- claude-efficiency:start -->/,/<!-- claude-efficiency:end -->/d' "$C/CLAUDE.md" && rm -f "$C/CLAUDE.md.bak"
cat "$here/user-CLAUDE.md" >> "$C/CLAUDE.md"
install -m 755 "$here/statusline.sh" "$C/statusline.sh"
install -m 644 "$here/scout.md" "$C/agents/scout.md"
install -m 644 "$here"/profiles/*.json "$C/profiles/"
# settings.json: solo añade statusLine si no hay uno (conserva todo lo demás)
[ -s "$C/settings.json" ] || echo '{}' > "$C/settings.json"
tmp=$(mktemp); jq --arg cmd "bash $C/statusline.sh" 'if .statusLine then . else . + {statusLine:{type:"command",command:$cmd}} end' "$C/settings.json" > "$tmp" && mv "$tmp" "$C/settings.json"
# Alias de perfiles
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
  [ -f "$rc" ] || continue
  sed -i.bak '/# claude-efficiency:start/,/# claude-efficiency:end/d' "$rc" && rm -f "$rc.bak"
  cat >> "$rc" <<RC
# claude-efficiency:start
alias claude-eco='claude --settings $C/profiles/eco.json'
alias claude-bal='claude --settings $C/profiles/balanced.json'
alias claude-pro='claude --settings $C/profiles/pro.json'
# claude-efficiency:end
RC
done
echo "Listo. Abre una terminal nueva y usa claude-eco / claude-bal / claude-pro."
