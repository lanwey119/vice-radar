# Sistema de eficiencia Claude Code (2026-12-09)

## Auditoría (evidencia)
| Elemento | Estado |
|---|---|
| Claude Code | v2.1.340 (sesión cloud efímera; `~/.claude` se pierde al cerrar) |
| Modelo sesión | Opus 5.5, esfuerzo por defecto `medium` |
| Instrucciones | AGENTS.md 7,3 KB (~1,9k tokens) cargado siempre; docs/*.md (~30 KB) solo bajo demanda. Sin CLAUDE.md |
| Settings | Solo `launcher-settings.json` gestionado por la plataforma (hooks Stop/SessionStart, no editable). Sin settings de proyecto |
| Conectores | ElevenLabs (~230 herramientas), vidIQ (~130), Gmail, Gemini Trading (sin relación con el proyecto), HyperFrames, Claude Docs, artifacts |
| Memoria | Ninguna persistente |
| Caché | Funciona: 1.ª petición de esta sesión 61.059 leídos de caché + 23.437 escritos |

**Medido (transcript de sesión y `claude -p --output-format json`):**
- Contexto fijo de arranque de la sesión cloud con todos los conectores: **84.496 tokens** antes de trabajar.
- Sesión `claude -p` en este repo con la nueva configuración: **27.802 tokens** (13.958 caché + ~13.844 nuevos). La diferencia (~57k) viene de prompt cloud + definiciones de conectores/plataforma; no es un A/B limpio de conectores, pero señala el mayor foco.
- 20 peticiones de esta auditoría = 2,09 M tokens leídos de caché: **cada ronda de herramientas reenvía todo el contexto**. Agrupar llamadas pesa más que acortar respuestas.

Focos de gasto, por orden: (1) conectores no usados en cada sesión, (2) muchas rondas de herramientas, (3) Opus por defecto para todo, (4) AGENTS.md empuja a lanzar tandas de agentes (pensado para Codex), (5) sesiones largas sin `/clear`.

## Cambios
| Ruta | Qué |
|---|---|
| `.claude/settings.json` | BALANCED por defecto: `model: sonnet`, `effortLevel: medium`, status line |
| `.claude/profiles/{eco,balanced,pro}.json` | ECO haiku/low · BALANCED sonnet/medium · PRO opus/high |
| `.claude/rules/efficiency.md` | Protocolo (~400 tokens). Va en `rules/` para cargarse junto a AGENTS.md (un CLAUDE.md lo desactivaría) |
| `.claude/agents/scout.md` | Subagente de búsqueda solo lectura en Haiku/low |
| `.claude/STATE.md` | Memoria compacta (objetivo, arquitectura, decisiones, pendiente, siguiente acción); se lee bajo demanda |
| `.claude/statusline.sh` | Modelo · % contexto · % límite 5h/7d |
| `tools/claude-efficiency/` | Instalador/desinstalador para tu máquina (`~/.claude`) |

## Pruebas
- PASS `claude -p --settings .claude/profiles/eco.json` → respondió con `claude-haiku-5-5`, 4 tokens de salida, 0,003 USD a precio lista.
- PASS `claude -p` sin flags → `claude-sonnet-5-5` y citó `scout` y `.claude/STATE.md` (reglas cargadas).
- PASS status line con JSON de ejemplo. PASS install-user.sh ×2 (idempotente, conserva settings/CLAUDE.md previos) + uninstall-user.sh (restaura).
- UNVERIFIED: % de ahorro de cuota de suscripción. No hay A/B de tareas equivalentes todavía; no se inventa cifra. Referencia de precio de lista: Haiku y Sonnet cuestan bastante menos por token que Opus (ver platform.claude.com/docs pricing); el ahorro real depende de la mezcla de tareas.

## Uso de perfiles
- Por defecto (BALANCED): `claude`
- ECO: `claude --settings .claude/profiles/eco.json` (o alias `claude-eco` tras instalar)
- PRO: `claude --settings .claude/profiles/pro.json` (alias `claude-pro`)
- En sesión: `/model` y `/effort` (elige antes de empezar; cambiar a mitad invalida caché). Cloud/web: elige el modelo en el selector al crear la sesión.
- `/usage` muestra el desglose del plan; `/context` qué ocupa el contexto.

## Acción manual recomendada (mayor ahorro, no automatizable desde aquí)
Desactiva en claude.ai → Settings → Connectors (o `/mcp` en local) los conectores que no uses en cada tarea: Gemini Trading, Gmail, ElevenLabs, HyperFrames, vidIQ. Actívalos solo en sesiones de producción de vídeo.

## Herramientas externas (evaluadas, NO instaladas)
| Herramienta | Versión | Licencia | Qué hace | Veredicto |
|---|---|---|---|---|
| RTK (rtk-ai/rtk) | tag v1.3.0 | Apache-2.0 + BUSL-1.1 | Hook que reescribe comandos bash para comprimir su salida | Candidata a prueba local. Cifras (“hasta 90%”) autodeclaradas. Parte BUSL |
| Context Mode (mksglu/context-mode) | v2.2.9 | Elastic 2.0 (no OSI) | Plugin/MCP que ejecuta en sandbox e indexa salidas en SQLite | Útil para logs grandes; licencia restrictiva; añade otro MCP |
| Caveman (JuliusBrussee/caveman) | v5.1.0 | Apache-2.0 | Skill/CLI de respuestas telegráficas + lectura reducida | Solapa con `rules/efficiency.md`; probar solo con A/B |
No se instalaron: el contenedor es efímero, no se auditó su código y las mejoras publicadas no están verificadas por nosotros. Para probar una: instalar en local, repetir la misma tarea 3 veces con y sin ella y comparar `/usage` y `--output-format json` (usage/total_cost_usd). Conservar solo si baja el total por tarea sin fallar pruebas. Ninguna requiere proxy externo de credenciales; descartar cualquiera que lo haga.

## Medir ahorro (A/B)
`claude -p "<tarea fija>" --output-format json --settings <perfil> | jq '{m:(.modelUsage|keys),u:.usage,c:.total_cost_usd,t:.duration_ms,turns:.num_turns}'`
Registrar tokens nuevos, salida, caché leída/escrita, modelo, coste lista, turnos y resultado de pruebas. El coste lista ≠ cuota de suscripción; la cuota se ve en `/usage`.

## Revertir
- Proyecto: `git revert <commit>` o borrar `.claude/` y este documento.
- Usuario: `tools/claude-efficiency/uninstall-user.sh` (copias en `~/.claude/backups/efficiency-*`).
