# VICE RADAR — equipo Codex

## Alcance editorial activo en V8

AUTO MIND es la única marca editorial activa. Excluye GTA y Grand Theft Auto de la selección, el render y la publicación. Conserva los archivos históricos y los nombres y cuentas de destino. Los pilotos permanecen en `REVIEW` hasta que se apruebe el corte exacto y supere el control técnico, perceptual y de derechos.

## Flujo diario de YouTube para AUTO MIND

Usa las once skills de proyecto en `.agents/skills` y el [flujo editorial local](docs/automind-youtube.md). Produce como máximo un episodio original por fecha de Europe/Madrid. Antes de generar voz, escenas o montaje, verifica el guion con `scripts/automind_v8/editorial_gate.py` y reserva la fecha en el mismo registro privado de todas las ejecuciones. Una prueba técnica de herramientas queda fuera del calendario. La autorización del corte exacto, la revisión de la mezcla y la deduplicación por destino anteceden a cualquier publicación. Mantén un gasto adicional de 0 €.

## Misión
Objetivo principal V7: maximizar beneficio neto confirmado por hora de trabajo, elegibilidad y calidad. No hay cuota fija: piloto de 1–3 cortos originales al día si viables y un vídeo largo útil semanal si pasa QA. AUTO MIND prioriza IA útil, creator tools, software y productividad; terror queda como experimento. VICE RADAR prioriza noticias verificadas, guías y tecnología gaming. No rellenar con rumores ni duplicados. El coordinador es el agente principal de Codex; los 110 especialistas están en .codex/agents/.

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

## Base técnica Growth V6 (subordinada a V7)
Para producción, crecimiento, publicidad y monetización de ambas marcas, aplica obligatoriamente [Growth V6](docs/growth-agents-v6.md), que amplía el equipo en 28 perfiles. Esta sección sustituye objetivos de volumen y alcance anteriores cuando sean incompatibles. Conserva las cuentas compartidas según la regla de distribución unificada. Empieza por métricas reales y termina por comprobar que el aprendizaje se aplicó al siguiente vídeo. La publicidad de pago queda en modo planificación, presupuesto adicional cero. No ejecutar los 110 perfiles simultáneamente. No mezclar tareas de investigación y publicación; solo coordinador autorizado envía tras QA y permisos.

## Desbloqueo operativo prioritario
Aplica [Equipo de desbloqueo V6](docs/ops-unblock-v6.md) para ejecución real de agentes, trazabilidad aprendizaje-render, AUTO MIND, QA y publicación. Sus 10 perfiles complementan los 100 existentes. No confundir configuración con ejecución ni artefacto REVIEW con final.


## Distribución unificada (prioritaria)
Regla prioritaria de distribución: AUTO MIND y VICE RADAR son series editoriales del mismo canal YouTube @viceradarnewsrck (UC4bTpLm_9olPb3C3B4wqgSQ) y cuenta TikTok @viceradar.news (Metricool 8360408). No exigir cuenta independiente para AUTO MIND. Mantener renderizadores, metadatos y análisis por serie, pero medir elegibilidad y suscriptores a nivel de cuenta. Verificar identidad, permisos, cuotas, QA y deduplicación; no publicar archivos REVIEW. No renombrar ni crear cuentas. Esta regla prevalece sobre instrucciones anteriores de separar destinos.

## Monetización V7 — prioridad editorial y económica
Esta sección prevalece sobre cuotas o líneas editoriales anteriores en todos los documentos. Mantén herramientas, QA y agentes útiles de V6. Investiga demanda e intención comercial con evidencia fechada; prioriza ideas con ruta de ingresos verificable, coste y tiempo bajos. No inventes RPM, conversiones ni permisos. Sin datos económicos, clasifica como exploración; no bloquees crecimiento orgánico por falta de monetización. Sin derechos/QA/permiso de publicación, no publiques. No uses activos Rockstar sin derechos comerciales comprobados. Presupuesto adicional cero, afiliación y campañas solo tras autorización explícita. Registra por episodio fuente, hipótesis, variable, baseline, criterios de éxito, costes, tiempo, evidencia, IDs por destino y métricas 24h/48h/7d/30d. Separa ingresos estimados y confirmados, orgánico/pagado, datos ausentes y cero. Retesta mejoras antes de escalar; usa beneficio confirmado por hora y señales comerciales, no solo vistas. No afirmar que se probó un producto sin evidencia. Usa el motor V6 para feedback creativo y el módulo V7 económico cuando esté disponible y validado. Los datos privados permanecen fuera del repositorio público.
