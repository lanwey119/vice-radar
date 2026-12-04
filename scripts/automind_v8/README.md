# AUTO MIND V8 · flujo sin cámara
Desde el 4 de diciembre de 2026 no se producen nuevos vídeos de GTA. Los nombres de las cuentas compartidas y las publicaciones existentes no cambian. Las pruebas no salen automáticamente.

1. Mira qué recurso está destacando entre vídeos recientes (gancho, montaje, comparación, remate), anota fecha y fuente y deja claro si la cifra es una estimación. No copies el guion ni los clips ni uses las vistas de terceros como dato de ingresos.
2. Elige una idea que puedas demostrar con material propio. Para curiosidades, verifica el hecho en la fuente original y prepara entre 3 y 7 escenas cortas. El JSON de ejemplo reproduce el corto sobre Marte. `voice` puede indicar pronunciación; `caption` conserva la escritura correcta. Las tarjetas admiten porcentaje o una ilustración terrestre/marciana. Usa zona horaria en las fechas y un identificador nuevo para cada revisión.
3. En una instalación con Python 3.11+, FFmpeg/ffprobe en PATH y [Piper DaveFX español](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD), descarga tanto .onnx como .onnx.json en la misma carpeta. El modelo y las fuentes tipográficas no se incluyen en el repositorio. Usa DejaVu Sans o una fuente de tu sistema con `--font`. Instalación probada en Linux, no en Windows.
   - `python -m pip install piper-tts==1.8.0 Pillow`
   - `python -m unittest -v`
   - `python news_to_video.py example-mars.json --check-only`
   - `python news_to_video.py example-mars.json --model es_ES-davefx-medium.onnx --out salidas`
4. El programa genera voz, subtítulos temporizados por escena y gráficos animados, comprueba el 9:16 y decodifica el archivo. Escribe video.mp4, revision.json y descripcion.txt. Bloquea guiones caducados y no sobreescribe una salida anterior. El ejemplo está fechado: cuando caduque, verifica de nuevo las fuentes o usa otro tema. Valida formato y fechas, **no** el contenido de los enlaces. Las fechas son de la revisión editorial, no de la publicación de la fuente.
5. Escucha toda la mezcla y comprueba los primeros fotogramas, subtítulos, hechos, derechos, destino y aprobaciones. El código no publica ni instala un servicio. Las microhistorias 3D usan un montaje y una escena personalizados, no esta plantilla de tarjetas. No fuerces el mismo formato en todos los vídeos.

Primera prueba: Curiosidades «Atardecer azul en Marte», 20,21 s, 720×1280, archivo decodificado y 6 pruebas de validación. La única evidencia de ingresos sería el resultado real de una cuenta apta, nunca las vistas de un TikTok ajeno.
