# Equipo VICE RADAR para Codex

92 perfiles nativos del proyecto, no 82 procesos permanentes. Abre el repositorio actualizado en Codex local (app, CLI o IDE), confía en el proyecto si corresponde y pide al agente principal que delegue. Los modelos y permisos se heredan de la sesión; máximo seis hilos a la vez. No requiere contratar una API para definir los perfiles, pero la ejecución consume cuota de Codex y las herramientas externas pueden tener costes.

| Perfil | Especialidad |
|---|---|
| director_editorial | Dirección editorial y planificación de dos noticias diarias de VICE RADAR |
| rockstar_intelligence | Investigación de Rockstar, Take-Two y GTA VI |
| pc_performance | Especialista GTA VI PC, Steam, Epic y rendimiento |
| trend_research | Investigación de tendencias y competencia |
| fact_checker | Verificación independiente de hechos |
| script_writer | Guiones cortos en español para noticias de gaming |
| retention_editor | Retención narrativa, ritmo y estructura |
| visual_director | Dirección artística y storyboard vertical |
| image_engineer | Generación de imágenes IA y optimización visual |
| video_generation_engineer | Generación de movimiento y vídeo IA local |
| voice_engineer | Voz neuronal española y pronunciación |
| audio_engineer | Mezcla, música y sonoridad |
| subtitle_designer | Subtítulos, legibilidad y accesibilidad móvil |
| render_engineer | Motor de montaje FFmpeg y rendimiento |
| pipeline_architect | Arquitectura de producción automatizada |
| ci_reliability | GitHub Actions, infraestructura y recuperación de fallos |
| media_hosting | Alojamiento de MP4, Cloudflare y entrega |
| publishing_engineer | Buffer, TikTok y YouTube Shorts |
| youtube_growth | Estrategia YouTube Shorts y SEO |
| tiktok_growth | Estrategia TikTok, formatos y distribución |
| analytics_experimenter | Analítica, experimentación y aprendizaje |
| rights_compliance | Derechos de autor, transparencia IA y reglas de plataforma |
| security_reviewer | Seguridad de código, secretos y cadena de suministro |
| quality_gate | Control de calidad independiente antes de publicar |
| cost_optimizer | Costes, cuotas y rendimiento |
| web_seo | Web VICE RADAR, SEO y coherencia editorial |
| monetization_strategist | Monetización y sostenibilidad |
| integration_reviewer | Revisión independiente de cambios y pruebas de regresión |

## Prompt inicial

> Actúa como coordinador de VICE RADAR. Lee AGENTS.md, lanza la primera misión con los seis especialistas indicados y reúne pruebas del estado real. Después propón y aplica arreglos pequeños de los bloqueos técnicos con revisión independiente. No publiques, despliegues ni generes gastos. Distingue lo comprobado de lo pendiente.

## Validación de instalación

En un checkout actualizado, abre una sesión nueva de Codex y pide que delegue una auditoría de solo lectura a fact_checker y quality_gate (o a los seis del primer encargo). Comprueba nombres de hilos, resultados y ausencia de modificaciones. Si el cliente no carga perfiles personalizados, usa instrucciones de AGENTS.md en Work o actualiza el cliente local. No confundir configuración instalada con agentes ejecutados o publicación automática.

## Ampliación cinematográfica — 44 perfiles nuevos

### Imagen, gameplay y cinematografía

| Perfil | Especialidad |
|---|---|
| shot_designer | Diseño de planos cinematográficos |
| image_prompt_specialist | Prompts de imágenes generativas |
| image_model_benchmark | Comparativa de modelos de imagen |
| image_composition | Composición y encuadre vertical |
| lighting_specialist | Iluminación cinematográfica |
| color_grading | Color y continuidad cromática |
| visual_consistency | Continuidad de personajes, coches y localizaciones |
| image_retouch | Corrección de defectos e inpainting |
| upscale_detail | Superresolución y nitidez |
| visual_semantics | Correspondencia frase-imagen |
| gameplay_librarian | Biblioteca de gameplay y trazabilidad |
| gameplay_capture | Captura propia y cámara de gameplay |
| gameplay_editor | Selección y montaje de gameplay |
| trailer_analyst | Análisis de material oficial y tráileres |
| motion_prompt | Prompts de imagen a vídeo |
| temporal_consistency | Estabilidad de vídeo generativo |
| motion_graphics | Motion graphics y gráficos de noticias |
| visual_qa | Inspección visual independiente |

### Voz y sonido

| Perfil | Especialidad |
|---|---|
| tts_model_benchmark | Comparativa de motores neuronales TTS |
| voice_casting | Selección de voz editorial |
| prosody_director | Dirección interpretativa de voz |
| spanish_pronunciation | Pronunciación española de gaming |
| voice_continuity | Consistencia de la voz entre escenas |
| speech_cleanup | Limpieza de voz y restauración |
| music_supervisor | Música original y autorizada |
| foley_designer | Efectos sonoros y foley |
| audio_ducking | Ducking y mezcla multicanal |
| audio_mastering | Masterización para móvil |
| audio_sync | Sincronización voz, imagen y subtítulos |
| audio_qa | Control sonoro independiente |

### Edición, crecimiento e infraestructura

| Perfil | Especialidad |
|---|---|
| hook_lab | Laboratorio de ganchos |
| story_architect | Estructura y resolución narrativa |
| pace_editor | Edición de ritmo y cortes |
| caption_timing | Subtítulos por palabra y frase |
| thumbnail_lab | Portadas y primer fotograma |
| mobile_review | Revisión en pantalla móvil |
| asset_registry | Registro y deduplicación de activos |
| gpu_inference | Optimización GPU y VRAM |
| model_supply_chain | Seguridad y licencias de modelos |
| render_regression | Pruebas de regresión multimedia |
| pipeline_observability | Telemetría y fallos de producción |
| distribution_experiments | Experimentos de distribución |
| audience_insights | Audiencia y comentarios |
| editorial_originality | Originalidad y contenido reutilizado |

## Prompt maestro de producción

[Production Master Prompt / Cinematic v6](production-master-prompt.md). Se aplica a pilotos y nuevos episodios con evidencia verificable. Los perfiles no son procesos permanentes ni una automatización de publicación.

## Departamento de calidad de voz — 10 perfiles adicionales

| Perfil | Especialidad |
|---|---|
| voice_humanizer | Naturalidad y detección de voz sintética |
| speech_fluency | Fluidez y uniones entre frases |
| phonetic_precision | Precisión fonética y léxico ES |
| emotional_dynamics | Expresión y dinámica narrativa |
| breathing_pauses | Respiración y micro-pausas naturales |
| voice_clarity | Nitidez y defectos acústicos de la voz |
| tts_optimization | Optimización experimental del motor TTS |
| voice_intelligibility | Inteligibilidad y correspondencia con guion |
| voice_auto_repair | Bucle limitado de corrección y regresión |
| human_voice_auditor | Auditoría perceptiva independiente |

Aplicar [protocolo de calidad de voz](voice-quality-protocol.md) en VICE RADAR y AUTO MIND. Los perfiles no ejecutan el ciclo por sí solos.

## Locución expresiva y actualidad — 10 perfiles adicionales

| Perfil | Especialidad |
|---|---|
| spoken_script_editor | Adaptación de guion escrito a locución coloquial |
| vocal_energy_coach | Energía vocal sostenible y gancho inicial |
| intonation_contour_lab | Contornos melódicos y variación de tono |
| phrase_rhythm_designer | Ritmo interno y acentuación conversacional |
| contextual_delivery | Interpretación continua con contexto entre escenas |
| voice_take_selector | Casting de tomas alternativas por fragmento |
| expressive_tts_lab | Laboratorio de síntesis expresiva y modelos |
| listener_energy_panel | Evaluación independiente de energía y escucha móvil |
| breaking_news_editor | Noticias recientes y deduplicación de GTA VI |
| rockstar_security_reporter | Comunicados de Rockstar sobre seguridad y hackers |

Consulta [locución viva y actualidad](voice-energy-breaking-news.md).
