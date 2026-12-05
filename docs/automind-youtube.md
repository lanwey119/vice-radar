# AUTO MIND · producción con las skills de YouTube

## Instalación y procedencia

Codex carga las once skills desde `.agents/skills` al abrir este repositorio. La revisión de origen es `6314d3c17dfa1e596096654204e8a09e28cdfd74` de Jake Schincariol. La licencia MIT se conserva junto a las skills. Los seis scripts usan la biblioteca estándar de Python. El perfil en español es de este proyecto. [Origen](https://github.com/Jakeschincariol/chatgpt-youtube-agent-skill/tree/6314d3c17dfa1e596096654204e8a09e28cdfd74) · [Carga de skills en Codex](https://developers.openai.com/codex/skills)

| Skill | Aplicación en AUTO MIND |
| --- | --- |
| `yt-viral` | Recoger señales públicas y comparar vistas acumuladas a edad y formato comparable. Separar tema, estructura y evidencia. |
| `yt-plan` | Elegir un solo episodio original para la fecha local. Reusar el ID en ambos destinos y dejar huecos cuando falte calidad. |
| `yt-script` | Proponer dos ganchos como mínimo y desarrollar un guion original en español con acción por plano. Usar las fórmulas como referencia estructural. |
| `yt-package` | Probar el encuadre inicial y la portada con un título fiel a la resolución. Revisar a escala móvil. |
| `yt-edit` | Contrastar la transcripción del corte con el montaje. Conservar pausas narrativas que tengan una función. |
| `yt-retention` | Leer CSV autorizado del vídeo propio. Indicar `--unit seconds` o `--unit percent` si el eje es ambiguo. Usar `--hook-seconds 2` para Shorts y `--duration` si el eje es porcentual. |
| `yt-seo` | Redactar consultas, descripción, créditos y etiquetas en español. Rotular ficción y asistencia de IA cuando corresponda. |
| `yt-chapters` | Preparar tiempos internos y capítulos en formatos largos que cumplan los mínimos. |
| `yt-shorts` | Evaluar si un fragmento propio tiene apertura, giro y remate autónomos. Un recorte también ocupa la plaza del día. |
| `yt-comment` | Borradores de respuestas basados en comentarios autorizados. Cualquier acción sobre la cuenta necesita autorización. |
| `yt-audit` | Proponer una mejora comprobable a partir del rendimiento propio y del visionado. Mantener el histórico privado. |

## Investigación y selección

- Busca con fuentes públicas en terror no gráfico, suspense cotidiano y animación 3D original. Usa consultas como «cortometraje de terror animado», «suspense cotidiano corto» y «animated 3D horror short». Registra fecha, URL, canal, duración, formato y el valor observado de vistas si está disponible. Con una cifra aproximada, apunta la precisión del indicador.
- Para `swipe.py`, filtra los Shorts por canal, formato y edad de observación antes de entregar el JSON. El múltiplo del script usa la mediana de la muestra que recibe e incluye el vídeo evaluado. Reporta tamaño y límites de muestra. Para estimar una velocidad hacen falta dos recuentos públicos del mismo vídeo, la diferencia en horas y ventanas comparables. Los ingresos y la elegibilidad requieren datos propios. [Definición de vistas de YouTube Shorts](https://support.google.com/youtube/answer/10059070)
- Estudia cómo una apertura presenta una anomalía y cómo el desenlace la resuelve. Desarrolla personajes, planos, voz, texto, objetos, música y efectos originales o con permiso documentado. Trama, recursos y estética ajenos permanecen como referencias de investigación.
- Aplica el [perfil narrativo en español](../.agents/skills/automind-voice-es.md). Contrasta títulos y ganchos en español. Los scores de vocabulario inglés de los scripts son diagnósticos auxiliares. Antes de producir registra el diseño de retención. Después consulta la retención real y otros datos propios a 24 h, 48 h, 72 h y siete días cuando existan datos compatibles.

## De guion a revisión

1. Prepara un JSON con `brand`, `format`, `locale`, `genre`, `episode_id`, `duration_seconds`, `title` y `thumbnail`. Declara `hooks` con `id`, `visual` y `starts_at` y elige `selected_hook`. Anota `beats` en orden `hook`, `escalation`, `reveal` y `resolution`, cada uno con `start`, `visual` y `spoken`. El campo de voz admite una cadena vacía para un plano sin narrador.
2. Incluye `research` con `pattern`, `limits` y `sources` fechadas. Anota `assets` y permisos previstos. Un revisor distinto del autor documenta `checks` de `hook`, `script`, `title`, `retention_design` y `originality_and_rights`. Cada control tiene `passed` y `evidence`. El resultado autoriza solo un render para revisión. La aprobación de un MP4, la escucha y el historial de publicación requieren comprobaciones por separado.
3. Ejecuta la validación del borrador y, cuando se vaya a producir, reserva el día local antes de sintetizar o renderizar. Todas las ejecuciones de AUTO MIND usan el mismo SQLite privado y revisan la cola existente del día. Si el historial del día no está accesible, conserva el guion en revisión hasta comprobarlo. Para un nuevo equipo, conserva el registro o restablece el historial desde el coordinador. La reserva permite reanudar el mismo episodio y los mismos bytes lógicos del guion. En Windows, Python necesita una fuente de datos IANA para `Europe/Madrid`.

```text
python scripts/automind_v8/editorial_gate.py ruta/al/brief.json
python scripts/automind_v8/editorial_gate.py ruta/al/brief.json --reserve ruta/privada/auto-mind-ediciones.sqlite3
```

4. Comprueba Blender y FFmpeg con la prueba de movimiento. Para el episodio usa escenas originales de Blender o clips de movimiento con procedencia autorizada. El [piloto 3D del cerrojo](../scripts/automind_v8/realismo-3d/README.md) documenta el flujo reutilizable de geometría, luz, animación y montaje. Con una voz instalada, usa Kokoro local y verifica pronunciación, duración y mezcla exacta. Cuando una historia funciona con actuación y diseño sonoro, prueba el montaje sin narrador. Si la escena o el motor elegido no están disponibles, el estado queda pendiente de render.

```text
python scripts/automind_v8/preflight_blender.py --out ruta/local/prueba-nueva
python scripts/quality_pilot/video_gate.py ruta/al/corte-REVIEW.mp4 --mode review --series horror --min-seconds 25 --max-seconds 45
```

5. Revisa el archivo entero en vertical, comprueba los derechos, la mezcla y los subtítulos y asocia los resultados al SHA-256. Mantén `REVIEW` si hay defectos o falta aprobación del usuario para el corte exacto. En distribución comprueba la cuenta, la cuota y la ausencia de duplicados. Conserva el ID confirmado por cada plataforma autorizada.

## Pruebas locales

```text
python -m unittest discover -s tests -v
python -m unittest discover -s scripts/automind_v8 -v
python -m unittest discover -s scripts/quality_pilot -v
```

Las entradas sintéticas de las pruebas sirven para verificar los scripts y la reserva concurrente. La naturalidad se decide en escucha y el éxito editorial se mide tras publicar material autorizado.
