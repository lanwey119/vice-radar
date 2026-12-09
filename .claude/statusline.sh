#!/usr/bin/env bash
# Status line: modelo | contexto usado | límites 5h/7d | coste estimado (precio lista, no factura).
in=$(cat)
if command -v jq >/dev/null 2>&1; then
  jq -r '[
    "[" + (.model.display_name // "?") + "]",
    "ctx " + ((.context_window.used_percentage // 0) | floor | tostring) + "%",
    (if .rate_limits.five_hour.used_percentage then "5h " + (.rate_limits.five_hour.used_percentage|floor|tostring) + "%" else empty end),
    (if .rate_limits.seven_day.used_percentage then "7d " + (.rate_limits.seven_day.used_percentage|floor|tostring) + "%" else empty end)
  ] | join(" · ")' <<<"$in" 2>/dev/null || echo "[status n/d]"
else
  echo "[status: instala jq]"
fi
