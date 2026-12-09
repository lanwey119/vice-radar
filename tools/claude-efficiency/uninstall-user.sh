#!/usr/bin/env bash
# Revierte install-user.sh: quita bloques marcados, archivos instalados y el statusLine que apunta a este script.
set -euo pipefail
C="$HOME/.claude"
[ -f "$C/CLAUDE.md" ] && sed -i.bak '/<!-- claude-efficiency:start -->/,/<!-- claude-efficiency:end -->/d' "$C/CLAUDE.md" && rm -f "$C/CLAUDE.md.bak"
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do [ -f "$rc" ] && sed -i.bak '/# claude-efficiency:start/,/# claude-efficiency:end/d' "$rc" && rm -f "$rc.bak"; done
rm -f "$C/statusline.sh" "$C/agents/scout.md" "$C"/profiles/{eco,balanced,pro}.json
if [ -f "$C/settings.json" ] && command -v jq >/dev/null; then
  tmp=$(mktemp); jq 'if (.statusLine.command // "" | test("statusline.sh$")) then del(.statusLine) else . end' "$C/settings.json" > "$tmp" && mv "$tmp" "$C/settings.json"
fi
echo "Revertido. Copias previas en $C/backups/efficiency-*"
