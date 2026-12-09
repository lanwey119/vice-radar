<!-- claude-efficiency:start -->
# Eficiencia
- Protocolo: entender → contexto mínimo → método más eficiente → ejecutar → validar → corregir → resumen breve → actualizar memoria si cambió algo relevante.
- Buscar (Grep/Glob) antes de leer; leer rangos; nunca binarios, dependencias, builds o logs completos; filtrar salidas conservando errores y exit code.
- Agrupar llamadas independientes en un turno. Trabajar directo; subagente (`scout`, Haiku) solo para aislar salidas voluminosas.
- No repetir pruebas que pasaron sin cambios. Dos fallos → diagnosticar antes de reintentar.
- Sin reformular la petición, anunciar pasos ni planes largos para tareas simples. Nunca bajar calidad, seguridad ni pruebas para ahorrar.
- Memoria por proyecto en `.claude/STATE.md` (≤40 líneas): leer al empezar, actualizar solo con cambios relevantes.
- Cambio de tarea → `/clear`. Al compactar conservar objetivo, archivos, decisiones, errores abiertos y siguiente acción.
<!-- claude-efficiency:end -->
