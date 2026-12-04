# AUTO MIND: prueba de realismo 3D «El cerrojo»
Toma experimental, no episodio aprobado. No hay publicación, narrador, recursos de terceros ni generador de vídeo comercial. El objeto es una pieza ficticia de decoración.

## Especialidades que se usaron en esta toma
- **Modelado físico:** responsable de geometría, escala, separaciones, bevels y fijaciones; animación independiente de pasador y elementos fijos. Entrega `geometry.py`.
- **Materiales e iluminación:** responsable de texturas procedurales, rugosidad, latón desgastado, madera, color de rebotes y luces físicamente ubicadas. Entrega `look.py`.
- **Movimiento y cámara:** responsable de recorrido real de cámara, foco, pausas, curva de inercia y sincronización de la apertura. Entrega `motion.py` y CUES.
- **Revisión 3D independiente:** verifica fotogramas de inicio, desbloqueo y final; señala bordes cortados, intersecciones, materiales poco variados y ruido. No modifica escena, no publica. Las cuatro son funciones activadas para la tarea, no procesos nuevos que se queden corriendo.

## Repetir
Con Blender 4.3, Python con numpy/Pillow, FFmpeg y [Open Image Denoise 2.4.1](https://github.com/OpenImageDenoise/oidn/releases/tag/v2.4.1), en Linux: `mkdir -p frames`, `blender -b -t 8 -P cerrojo.py`, `OIDN_LIB_DIR=/ruta/a/oidn/lib python denoise_fast.py`, `bash montar.sh`. El modelo de escena se genera a partir del código (puede guardarse con `-- --save`). Se trazan rayos con Cycles y se aplica reducción de ruido fuera de Blender, porque el binario de esta prueba no trae OIDN integrado. El render nativo del vídeo es 432 × 768, exportado a 540 × 960; 16 fotogramas por segundo, 6 s. Los golpes, roce y chirrido son generados y sincronizados localmente. No incluye binarios, archivos de los modelos ni datos privados.

## Criterio de entrega
Revisar el encuadre, antigüedad y desgaste creíbles, luz en el hueco, plausibilidad del movimiento y coherencia de Foley. Este prototipo mejora materiales y detalle, pero no simula aún la cavidad real del cerradero; hay que perfeccionar el pequeño cruce del tirador con la guía y abrir el encuadre en una siguiente iteración. No afirmar que parece grabado en cámara ni escalar a un personaje realista solo con esta validación.
