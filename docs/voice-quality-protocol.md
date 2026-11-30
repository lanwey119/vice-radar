# Protocolo de calidad de voz — VICE RADAR / AUTO MIND

## Objetivo y límites
Voz neuronal natural, nítida, fluida y expresiva. No se promete indistinguibilidad humana. Estos perfiles son agentes de desarrollo de Codex, no procesos permanentes ni un motor TTS nuevo. El pipeline debe implementar y probar el ciclo antes de declararlo operativo. Sin gastos nuevos, sin clonación no consentida, sin publicaciones ni despliegues durante ensayos. Verificar licencia de modelo, voz y referencias para uso comercial. No exponer secretos.

## Flujo delegado (máximo seis hilos simultáneos)
1. Baseline: voice_engineer y tts_optimization identifican motor real, configuración y recursos; generar WAV del mismo guion representativo de cada canal. Guardar originales, versión y hash.
2. Diagnóstico paralelo de solo lectura (primera tanda): voice_humanizer, speech_fluency, phonetic_precision, emotional_dynamics, breathing_pauses, voice_intelligibility. Cada uno aporta defectos con timestamps y prioridad; el coordinador consolida.
3. Segunda tanda: voice_clarity y tts_optimization ensayan cambios acotados, con propietario único por archivo; voice_auto_repair implementa el ciclo en archivos asignados y conserva versiones. Integrar con voice_engineer, prosody_director y audio_sync existentes. No modificar producción durante la auditoría inicial.
4. Regenerar únicamente frases defectuosas cuando sea viable, reensamblar, ajustar subtítulos y comparar con baseline. Máximo tres rondas por segmento, detener si no mejora o regresión; conservar mejor candidato. Si el motor no soporta controles, adaptar texto de síntesis o evaluar alternativa compatible, sin alterar hechos ni texto editorial.
5. Validación independiente: human_voice_auditor, audio_qa y quality_gate; revisar voz sola y mezcla final en móvil, con música/efectos sin enmascarar voz. Si no hay escucha humana real documentada, naturalidad queda UNVERIFIED y no se autoriza publicación automática por este protocolo.

## Criterios iniciales propuestos (calibrar con muestras)
- No palabras omitidas, añadidas o mal pronunciadas que cambien sentido; cero cortes de fonemas y cero clipping digital. WER orientativo <= 5% sobre texto normalizado, revisando nombres propios y números por escucha; ASR no es árbitro único.
- Exportar WAV PCM de trabajo, conservar frecuencia nativa de síntesis y remuestrear una sola vez cuando sea necesario. Objetivo de mezcla final: -16 a -14 LUFS integrados y true peak <= -1 dBTP medido tras codificar. Ajustar si el contenido requiere otro objetivo justificado. No aplicar compresión agresiva ni normalización como sustituto de buena síntesis.
- Escucha A/B con volumen igualado: puntuación de 1–5 en naturalidad, fluidez, claridad, pronunciación y expresión, objetivo inicial >= 4/5 en cada criterio, sin retroceso frente al baseline; registrar evaluador, muestras, motivos y timestamps. No inventar puntuaciones ni equiparar valoración subjetiva con prueba de voz humana.
- Comprobar duración, alineación y comprensión de la voz en el MP4 final; no aprobar basándose solo en WAV.
- PASS solo con evidencia de controles aplicables; BLOCK ante defectos críticos; UNVERIFIED si faltan herramientas, muestras o revisión perceptiva. No publicar si falta PASS.

## Entregables por prueba
ID de vídeo y canal, guion y texto de síntesis, motor/versión/voz/config, licencia, WAV baseline y candidatos, informe de defectos por frase con timestamps, métricas ASR y acústicas, comparación perceptiva documentada, duración/latencia/recursos, cambios y rollback, estado final y limitaciones. Usa fixtures de ambos canales sin publicar; evita incluir archivos de audio grandes en Git. No afirmar que los agentes se ejecutaron sin resultados reales.

## Extensión de energía e interpretación
Aplicar docs/voice-energy-breaking-news.md para adaptar guion a habla natural, comparar tomas expresivas, controlar ritmo variable, contexto entre escenas y energía sin gritos. Los criterios de escucha independiente y límites de reparación se mantienen.
