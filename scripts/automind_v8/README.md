# AUTO MIND V8 · flujo sin cámara
Desde el 4 de diciembre de 2026 no se producen nuevos vídeos de GTA. Los nombres de las cuentas compartidas y las publicaciones existentes no cambian. Las pruebas no salen automáticamente.

1. Mira qué recurso está destacando entre vídeos recientes (gancho, montaje, comparación, remate), anota fecha y fuente y deja claro si la cifra es una estimación. No copies el guion ni los clips ni uses las vistas de terceros como dato de ingresos.
2. Elige una idea que puedas demostrar con material propio. Para curiosidades, verifica el hecho en la fuente original y prepara entre 3 y 7 escenas cortas. El JSON de ejemplo reproduce el corto sobre Marte. `voice` puede indicar pronunciación; `caption` conserva la escritura correcta. Las tarjetas admiten porcentaje o una ilustración terrestre/marciana. Usa zona horaria en las fechas y un identificador nuevo para cada revisión.
3. Para inspeccionar el prototipo utiliza Python 3.11+ y FFmpeg/ffprobe en PATH. DaveFX está retirado. Si pruebas una voz Piper autorizada para uso de revisión, coloca ambos archivos `.onnx` y `.onnx.json` en la misma carpeta y usa DejaVu Sans o una fuente del sistema con `--font`.
   - `python -m pip install piper-tts==1.8.0 Pillow`
   - `python -m unittest -v`
   - `python news_to_video.py example-mars.json --check-only`
   - `python news_to_video.py brief-autorizado.json --model ruta/voz-autorizada.onnx --out salidas`
4. El prototipo de tarjetas escribe `video-REVIEW.mp4`, `revision.json` y `descripcion.txt`. Bloquea GTA, otros sellos editoriales y guiones caducados. Conserva las salidas anteriores. Las fechas corresponden a la revisión editorial y el contenido de las fuentes se verifica por separado.
5. Escucha toda la mezcla y comprueba los primeros fotogramas, subtítulos, hechos, derechos, destino y aprobaciones. El código no publica ni instala un servicio. Las microhistorias 3D usan un montaje y una escena personalizados, no esta plantilla de tarjetas. No fuerces el mismo formato en todos los vídeos.

La primera prueba, «Atardecer azul en Marte», queda como referencia interna del prototipo de tarjetas. Usa una composición original con movimiento para producción. Evalúa ingresos exclusivamente con datos de una cuenta apta.
