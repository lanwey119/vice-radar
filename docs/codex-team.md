# Equipo VICE RADAR para Codex

28 perfiles nativos del proyecto, no 28 procesos permanentes. Abre el repositorio actualizado en Codex local (app, CLI o IDE), confía en el proyecto si corresponde y pide al agente principal que delegue. Los modelos y permisos se heredan de la sesión; máximo seis hilos a la vez. No requiere contratar una API para definir los perfiles, pero la ejecución consume cuota de Codex y las herramientas externas pueden tener costes.

| Perfil | Especialidad |
|---|---|
| director_editorial | Dirección editorial y planificación de tres vídeos diarios |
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
