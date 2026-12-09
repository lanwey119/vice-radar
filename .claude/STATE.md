# Estado del proyecto (memoria compacta, ≤40 líneas)
Actualizado: 2026-12-09

## Objetivo
Beneficio neto confirmado por hora (V7): VICE RADAR (noticias gaming verificadas) y AUTO MIND (IA/creator tools) en canal YouTube @viceradarnewsrck y TikTok @viceradar.news. Detalle: AGENTS.md.

## Arquitectura
- Noticias: update_news.py → news.json; editorial_queue.py → editorial_queue.json.
- Web: index.html, build_site.py, wrangler.jsonc (Cloudflare).
- Render V5 (piloto, sin artefacto verificado): scripts/render_original_v5.py, .github/workflows/render-original-v5.yml.
- Voz: .github/workflows/neural-voice.yml. Publicación: scripts/buffer_publish.py, scripts/host_final_video.sh (dry-run en pilotos).
- Equipo Codex: .codex/agents/ (110 perfiles); docs/*.md cargar solo bajo demanda.

## Decisiones
- 2026-12-09: sistema de eficiencia Claude Code (docs/claude-efficiency.md): perfil BALANCED por defecto, ECO/PRO por --settings, subagente scout (Haiku).
- 2026-12-09: importados de ECC (MIT) 3 agentes (python-reviewer, security-reviewer, silent-failure-hunter) y 5 skills (python-testing, seo, short-video-distribution, strategic-compact, context-budget). Excluidos: security-scan (npx de terceros), video-editing (instaladores lua).
- 2026-12-09: ECC completo (solo .md) en .claude/ecc con INDEX.tsv; uso bajo demanda vía rules/efficiency.md. Sincronizar: tools/ecc-sync.sh.

## Hecho
- (añadir aquí funcionalidades verificadas con evidencia)

## Pendiente / bloqueos
- V5: auditoría real de render pendiente (AGENTS.md "Primera misión").

## Siguiente acción
- (definir al empezar la próxima tarea)
