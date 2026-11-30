# VICE RADAR — equipo Codex

## Misión
Objetivo principal: cuatro Shorts diarios AUTO MIND y dos VICE RADAR, y dos vídeos largos originales semanales por marca si capacidad, calidad y permisos permiten; noticias verificadas GTA VI para VICE RADAR e historias originales para AUTO MIND. No rellenar con rumores ni duplicados. El coordinador es el agente principal de Codex; los 110 especialistas están en .codex/agents/.

## Coordinación
Para tareas complejas, delega explícitamente trabajos independientes a los especialistas nombrados en sus TOML. Máximo 6 hilos simultáneos; usa tandas, cierra hilos terminados y no actives los 110 por rutina. Para tareas simples trabaja directamente. Primero investiga en paralelo, después implementa con propietario único por archivo, después revisa de forma independiente. Espera y sintetiza resultados antes de avanzar. Nunca dos escritores en el mismo archivo. No supongas que se ejecutaron agentes si no hay resultados.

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

## Prioridad Growth V6
Para producción, crecimiento, publicidad y monetización de ambas marcas, aplica obligatoriamente [Growth V6](docs/growth-agents-v6.md), que amplía el equipo en 28 perfiles. Esta sección sustituye objetivos de volumen y alcance anteriores cuando sean incompatibles. Conserva cuentas separadas. Empieza por métricas reales y termina por comprobar que el aprendizaje se aplicó al siguiente vídeo. La publicidad de pago queda en modo planificación, presupuesto adicional cero. No ejecutar los 110 perfiles simultáneamente. No mezclar tareas de investigación y publicación; solo coordinador autorizado envía tras QA y permisos.

## Desbloqueo operativo prioritario
Aplica [Equipo de desbloqueo V6](docs/ops-unblock-v6.md) para ejecución real de agentes, trazabilidad aprendizaje-render, AUTO MIND, QA y publicación. Sus 10 perfiles complementan los 100 existentes. No confundir configuración con ejecución ni artefacto REVIEW con final.


## Distribución unificada (prioritaria)
Regla prioritaria de distribución: AUTO MIND y VICE RADAR son series editoriales del mismo canal YouTube @viceradarnewsrck (UC4bTpLm_9olPb3C3B4wqgSQ) y cuenta TikTok @viceradar.news (Metricool 8360408). No exigir cuenta independiente para AUTO MIND. Mantener renderizadores, metadatos y análisis por serie, pero medir elegibilidad y suscriptores a nivel de cuenta. Verificar identidad, permisos, cuotas, QA y deduplicación; no publicar archivos REVIEW. No renombrar ni crear cuentas. Esta regla prevalece sobre instrucciones anteriores de separar destinos.
