# Piloto de calidad audiovisual V8 (no publica)
 
## Punto de partida
La comprobación de códecs no es revisión creativa. El render V5 crea un fotograma
por escena y aplica zoom; la voz se sintetiza escena a escena. No etiquetar
ese movimiento como animación. Este piloto vive aparte del flujo V5/V7 y no
cambia la cola, horarios, cuentas ni la estrategia aprobada de monetización.

## Dos tratamientos originales
- AUTO MIND, terror experimental: premisa visible sin audio en el primer segundo,
  un único entorno consistente, acciones que muevan objetos o personajes,
  revelación tardía y final concreto. Piloto corto: indicador 7, puertas que se
  abren, silueta tardía, cierre. Sin reutilizar terceros ni vender zoom como 3D.
- VICE RADAR: dato confirmado, prueba fechada, distinción frente al rumor o
  confusión y consecuencia para el espectador. Usa gráficos propios con fuente
  legible o gameplay con permiso. Prioriza novedades y guías que aporten algo;
  no uses tráileres de relleno.

## Locución y validación
Para el piloto, Piper DaveFX es español de España, modelo rdh CC0, con Piper
1.5 o superior. Genera un párrafo seguido; no reinicies la entonación al
cambiar de plano. Conserva pausa intencionada y sincroniza los subtítulos con
la voz. Separa voz y efectos; normaliza la mezcla una sola vez. No declares una
voz «natural» por un pico o una medida de volumen. Prueba otra voz diferenciada
para noticias antes de cambiar producción. Revisa modelos y recursos por
separado antes de publicar.

- `python3 scripts/quality_pilot/video_gate.py corte.mp4 --mode review --series horror`
  comprueba un piloto. Para revisión final, consulta README e incluye la
  atestación del archivo exacto. No hay publicación automática en este piloto.
- La revisión visual debe verificar con el vídeo abierto el gancho, movimiento
  del sujeto, legibilidad en móvil y continuidad. La revisión de audio debe oír
  toda la mezcla. Verifica hechos y derechos por separado.

## Aprender sin adivinar
Mide cada formato y plataforma a la misma edad (24 h y 72 h). En YouTube,
compara el porcentaje que siguió viendo, las vistas con interacción y la
retención media si están disponibles; en TikTok, la finalización, el tiempo
medio y compartidos. Cambia una variable por lote comparable, no vuelvas a
subir el mismo vídeo para simular una prueba. Anota minutos de trabajo, coste e
ingresos confirmados aparte de vistas. Una viralidad ajena no prueba ingresos.

Referencias: https://support.google.com/youtube/answer/1311392 ;
https://support.tiktok.com/es/business-and-creator/creator-rewards-program/how-is-the-creator-rewards-program-different-from-the-tiktok-creator-fund ;
https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD

## Brief VICE RADAR: Players' Voice no es el GOTY
No publicar un artefacto con la ronda o el plazo sin revalidar el marcador oficial.
Estructura original sugerida: 0–2 s, «GTA VI pasa de ronda. Pero esto no es el
GOTY»; 2–9 s, gráfico original de la llave con fecha y fuente; 9–18 s,
diferencia entre voto de fans y premio principal; cierre, dónde y hasta cuándo
votar tras verificar la hora local. Si se cierra la votación, cambiar el enfoque
a resultado o usar una guía práctica en lugar de lanzar una noticia caducada.
Fuentes: https://thegameawards.com/brackets/players-voice-2 y
https://thegameawards.com/faq.
