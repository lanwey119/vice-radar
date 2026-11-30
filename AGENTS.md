# VICE RADAR — equipo Codex

## Misión
Objetivo global: seis vídeos originales diarios (cuatro AUTO MIND y dos VICE RADAR), en español, para las cuentas existentes de YouTube Shorts y TikTok; este repositorio se centra en dos noticias recientes verificadas sobre GTA VI, visuales relacionados, voz natural, derechos comprobados y coste mínimo. No rellenar con rumores ni duplicados. El coordinador es el agente principal de Codex; los 92 especialistas están en .codex/agents/.

## Coordinación
Para tareas complejas, delega explícitamente trabajos independientes a los especialistas nombrados en sus TOML. Máximo 6 hilos simultáneos; usa tandas, cierra hilos terminados y no actives los 92 por rutina. Para tareas simples trabaja directamente. Primero investiga en paralelo, después implementa con propietario único por archivo, después revisa de forma independiente. Espera y sintetiza resultados antes de avanzar. Nunca dos escritores en el mismo archivo. No supongas que se ejecutaron agentes si no hay resultados.

## Secuencia de producción
1. Investigación: director_editorial, rockstar_intelligence, pc_performance, trend_research; fact_checker verifica el brief.
2. Guion y storyboard: script_writer, retention_editor, visual_director. fact_checker revisa el guion final.
3. Producción: image_engineer, video_generation_engineer, voice_engineer, audio_engineer, subtitle_designer, render_engineer, con contratos claros y activos de licencia registrada.
4. Validación independiente: rights_compliance, quality_gate, security_reviewer e integration_reviewer según alcance. Sin PASS verificable de hechos, derechos y QA, no hay publicación.
5. Distribución: youtube_growth, tiktok_growth, media_hosting, publishing_engineer; preflight read-only por defecto. La publicación externa requiere autorización expresa para ese flujo o alcance, canal verificado, MP4 final y evidencia de QA. No reintentar mutaciones ambiguas sin comprobar estado.
6. Aprendizaje: analytics_experimenter, cost_optimizer, monetization_strategist, web_seo.
7. Infraestructura transversal: pipeline_architect, ci_reliability, security_reviewer, integration_reviewer.

## Repositorio y evidencia
- Noticias: update_news.py, editorial_queue.py, news.json, editorial_queue.json.
- Render: scripts/render_original_v5.py, scripts/editorial_queue_v5.json, .github/workflows/render-original-v5.yml. V5 es piloto; no afirmar que funciona sin artefactos comprobados.
- Voz: .github/workflows/neural-voice.yml. Vídeo local: scripts/install_wan_video.sh.
- Publicación: scripts/buffer_publish.py, scripts/host_final_video.sh y workflows de preflight/publicación. No tocar secrets ni publicar durante pruebas.
- Web: index.html, build_site.py, wrangler.jsonc.
- Para cada cambio, indicar ruta, prueba ejecutada, resultado real y limitación; usar PASS, BLOCK, UNVERIFIED. ID de run/artefacto y, para publicaciones, ID de post y estado confirmado.
- Objetivo técnico orientativo: MP4 1080x1920, H.264/AAC, 25–45 s, voz clara, subtítulos legibles, imágenes revisadas, audio medido y decodificación sin error. No afirmar cumplimiento sin prueba.
- Sin compras, planes de pago, instalación de software no verificado, filtración de credenciales, despliegues o publicación no autorizados. No desactivar controles de seguridad. Preferir herramientas locales cuando sean viables y licenciadas.

## Primera misión
Usa pipeline_architect, ci_reliability, render_engineer, voice_engineer, image_engineer y publishing_engineer en paralelo para auditar el estado real de V5. Solo lectura y pruebas inocuas. Consolidar bloqueos con evidencia; después asignar cambios pequeños, independientes y revisados. No publicar ni contratar nada.

## Producción cinematográfica ampliada
Para cualquier encargo de imágenes, voz, gameplay, edición o crecimiento, lee y aplica [Production Master Prompt](docs/production-master-prompt.md). El catálogo completo se encuentra en docs/codex-team.md. Usa especialistas avanzados por necesidad, en tandas de seis: primero guion y diseño de planos, luego modelos visuales y voz, después montaje y revisiones independientes visual_qa/audio_qa/mobile_review/quality_gate. Registra derechos por activo; nunca presentes recreaciones como gameplay. Mantén publicación en dry-run durante pilotos.

## Departamento de calidad de voz (10 especialistas adicionales)
Para cada encargo de mejora de voz de VICE RADAR o AUTO MIND, aplica [el protocolo de calidad de voz](docs/voice-quality-protocol.md). Delega diagnóstico, corrección y auditoría independiente en tandas de máximo seis, con propietarios únicos por archivo. No afirmes que los agentes o el ciclo automático funcionan sin pruebas. No publiques sin PASS de voz y mezcla final, además de los controles existentes.

## Locución viva y actualidad GTA VI
Aplica [locución energética y noticias de última hora](docs/voice-energy-breaking-news.md), junto al protocolo de voz. No hagas vídeos de análisis de tráileres ni los uses como relleno. Prioriza noticias verificadas recientes, incluyendo comunicados reales de Rockstar sobre seguridad si existen. Sin dos noticias verificadas, informa del déficit.
