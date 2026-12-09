# Eficiencia (Claude Code)
Calidad, seguridad y pruebas no se recortan; se recorta el gasto inútil.
- Modelo: Haiku/ECO búsquedas y tareas mecánicas; Sonnet/BALANCED trabajo normal; Opus/PRO solo arquitectura, bugs difíciles o seguridad. No cambiar de modelo a mitad de tarea (invalida caché).
- Contexto: buscar (Grep/Glob) antes de leer; leer rangos; no leer binarios, `assets/`, dependencias, builds ni logs enteros; filtrar salidas (`| tail`, `grep`, `-q`) conservando errores y exit code; datos masivos → script local que devuelva solo lo relevante.
- Agentes: trabajar directo por defecto. Subagente solo si aísla salida voluminosa (usar `scout`, Haiku) o hay trabajo paralelo independiente con ventaja clara. Las tandas de especialistas de AGENTS.md son para Codex; aquí, como máximo 1–2 subagentes y solo si ahorran.
- Agrupar llamadas independientes en un mismo turno: cada ronda reenvía todo el contexto.
- No repetir pruebas que pasaron sin cambios en el código afectado. Si algo falla dos veces, diagnosticar antes de reintentar. Sin bucles ni sondeos innecesarios.
- Respuestas: directas, sin reformular la petición ni anunciar cada paso; resumen final breve con PASS/BLOCK/UNVERIFIED.
- Memoria: al iniciar una tarea de código lee `.claude/STATE.md` (no el historial). Actualízalo solo si cambian decisiones, estado, bloqueos o siguiente acción; ≤40 líneas.
- Cambio de tarea → sesión nueva (`/clear`). Conversación larga → `/compact` conservando: objetivo, archivos tocados, decisiones, errores abiertos, siguiente acción.
