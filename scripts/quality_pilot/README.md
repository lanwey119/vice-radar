# Gate de clips verticales, sin publicación

Ejecuta `python3 video_gate.py CLIP.mp4 --mode review --series horror` para un piloto de 8–15 s o `--mode final --attestation revision.json` para un corte de 25–45 s. Series: `horror`, `news`, `demo`. Requiere Python 3.11+ y FFmpeg/ffprobe. Devuelve JSON y falla con código 1. No publica. La decodificación con FFmpeg no evalúa calidad creativa: negros son un filtro orientativo, y medir el pico (se bloquea por debajo de −45 dBFS) no prueba voz inteligible. La atestación no autentica al revisor; es una puerta editorial dependiente de revisión humana. Una nueva exportación invalida el hash.

Para preparar `revision.json`, toma el SHA-256 en el resultado técnico de la herramienta e incluye el nombre del revisor y la fecha. Usa las siguientes claves, todas obligatorias salvo que se indique, con un objeto `{"passed": true, "evidence": "evidencia concreta"}` para cada comprobación. No rellenes evidencia que no hayas comprobado.

| Clave | Qué registrar para el corte exacto |
| --- | --- |
| `video_sha256` | El hash SHA-256 del archivo, como texto |
| `reviewer` | Identidad del revisor, como texto |
| `reviewed_on` | Fecha `YYYY-MM-DD`, como texto |
| `hook_visible_first_second` | Tiempo 0–1 s y qué ve el espectador sin audio |
| `subtitles_visual_and_synced` | Prueba del vídeo final en vertical, legibilidad/zona segura y sincronía con voz |
| `rights_and_music_verified` | Origen y permisos de todos los activos, generación o captura original, incluido el sonido |
| `whole_voice_mix_listened` | Escucha completa; articulación, pausas, énfasis y que el fondo no tape la voz |
| `independent_subject_motion_not_zoom` | Solo terror: intervalo y acción visible de un objeto, separada del zoom o paneo global |

`REVIEW_ONLY` nunca equivale a aprobación editorial. `FINAL_QA_PASS` no concede autorización de publicación.

Pruebas: `python3 -m unittest -v`.
