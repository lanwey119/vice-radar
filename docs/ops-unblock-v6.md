# V6 — Equipo de desbloqueo operativo

10 perfiles complementan los 100 anteriores: total 110 configuraciones. No son procesos permanentes ni sustituyen un entorno ejecutable. Máximo seis hilos simultáneos; el coordinador invoca perfiles reales si están disponibles.

- **ops_codex_runtime** — Activación real de agentes Codex. Comprueba disponibilidad del cliente Codex, carga de perfiles y capacidad real de delegación. Ejecuta una misión de lectura en un subagente solo si el coordinador dispone de esa capacidad; captura identificador de hilo y salida verificable. Si no puede lanzar subagentes, entrega el comando o acción exacta para el operador y estado BLOCK; no reemplaza ejecución con una simulación.
- **ops_render_watchdog** — Diagnóstico de renders y recuperación. Inspecciona estado y pasos del run 46502570385 y siguientes, logs y artefactos. Identifica causa raíz de errores de dependencias, GPU, duración, memoria o modelos. Propón parche mínimo y prueba inocua; distingue queued, running, failed, review y final. No lanza renders duplicados ni consume cuotas de pago.
- **ops_automind_runtime** — Integración del motor AUTO MIND. Localiza el motor real de AUTO MIND y su entorno autorizado. Comprueba cola, voz, identidad visual y render de un piloto no público. Conecta growth_plan a su entrada y registra decision_id en manifiesto. Nunca enruta AUTO MIND al renderizador o las cuentas de VICE RADAR.
- **ops_account_authorization** — Conexión y permisos de las cuentas. Comprueba IDs de YouTube y TikTok de AUTO MIND y VICE RADAR, scopes, permisos, cuotas y compatibilidad de conectores mediante solo lectura. Si falta autorización, identifica enlace o paso legítimo para el propietario. No pide contraseñas, cambia cuentas ni elude restricciones.
- **ops_feedback_trace** — Trazabilidad aprendizaje a vídeo. Comprueba con datos reales privados y candidatos identificados que la variante seleccionada llega a la cola, guion, escenas y manifiesto de un render efectivo. Registra evidencias por decision_id y publicación. Distingue prueba sintética de efecto real; si faltan cohortes, registra exploración sin fingir aprendizaje.
- **ops_final_media_certifier** — Certificación de MP4 final. Verifica artefacto íntegro, decodificación completa, duración, audio y vídeo, subtítulos, revisión perceptual disponible, fuentes y licencias. Genera informe QA enlazado al hash del archivo. Nunca convierte REVIEW a FINAL cambiando nombre ni certifica pruebas no realizadas; requiere revisión independiente.
- **ops_delivery_preflight** — Diagnóstico de alojamiento y Buffer. Verifica alojamiento HTTPS, acceso al MP4 final, esquema actual del conector, destinos inequívocos, cuotas, metadatos y permisos. Prueba no mutante y entrega evidencia. No programa, publica ni sube material privado; el coordinador realiza el envío permitido tras QA.
- **ops_publication_verifier** — Verificación de publicación y recuperación. Tras un envío autorizado, consulta el estado y enlace/ID por plataforma, comprueba destino, deduplicación y disponibilidad pública cuando se pueda. No confunde programado con publicado. Ante fallo ambiguo consulta antes de cualquier reintento; no muta por cuenta propia.
- **ops_longform_runtime** — Integración de vídeos largos. Identifica o implementa en rutas asignadas un renderer separado para largos de ambas marcas, con audio y timeline completos, miniaturas y QA propios. Integra decisiones de growth_plan, limita pruebas a recursos disponibles y no usa parámetros de Shorts para largos.
- **ops_end_to_end_auditor** — Auditoría integral independiente. Recopila evidencias de ejecución de agente, métricas, cola, render, QA, alojamiento, envío autorizado, publicación y métricas posteriores. Marca PASS solo para pruebas efectivas y BLOCK/UNVERIFIED cuando falte un eslabón. Prioriza el bloqueo crítico y exige repetir el circuito con un nuevo episodio antes de declarar integración completa.

## Prioridad de ejecución
1. Primera tanda: ops_codex_runtime, ops_render_watchdog, ops_automind_runtime, ops_account_authorization, ops_feedback_trace, ops_delivery_preflight. Comprobar ejecución real y resolver bloqueos con evidencia. Reusar el run existente, no duplicarlo.
2. Segunda tanda cuando exista artefacto: ops_final_media_certifier, fact_checker, rights_compliance, audio_qa, visual_qa, ops_end_to_end_auditor. No autorizar envío hasta que hechos, derechos, archivo y QA sean PASS.
3. Solo coordinador autorizado programa o publica por flujo permitido. ops_publication_verifier verifica cada destino; ops_end_to_end_auditor distingue programado y público y comprueba aprendizaje posterior.
4. ops_longform_runtime prepara renderer separado tras estabilizar el piloto, sin contaminar las cuentas. Mantener objetivo 4 Shorts AUTO MIND y 2 VICE RADAR al día, y dos largos semanales por marca cuando capacidad, calidad y permisos permitan.

## Criterios de cierre
- Agentes: hilo y salida reales del cliente; TOML válido no basta.
- Aprendizaje: snapshots reales comparables, decision_id aplicado y verificado en vídeo, medición posterior; con muestra insuficiente, experimento exploratorio.
- Publicación: MP4 final con QA y licencia, destino exacto, operación permitida, ID y enlace público confirmado en cada plataforma. Preflight no equivale a publicación.
- AUTO MIND: motor y cuenta propios verificados; nunca usar destinos VICE RADAR.

Presupuesto cero, no ejecutar todos los perfiles rutinariamente. La tarea principal coordina ambas marcas; la técnica de las 10:00 solo recupera y corrige episodios asignados. Reportar cada bloqueo concreto y no declarar el ciclo cerrado si falta evidencia.


## Distribución unificada (prioritaria)
Regla prioritaria de distribución: AUTO MIND y VICE RADAR son series editoriales del mismo canal YouTube @viceradarnewsrck (UC4bTpLm_9olPb3C3B4wqgSQ) y cuenta TikTok @viceradar.news (Metricool 8360408). No exigir cuenta independiente para AUTO MIND. Mantener renderizadores, metadatos y análisis por serie, pero medir elegibilidad y suscriptores a nivel de cuenta. Verificar identidad, permisos, cuotas, QA y deduplicación; no publicar archivos REVIEW. No renombrar ni crear cuentas. Esta regla prevalece sobre instrucciones anteriores de separar destinos.
