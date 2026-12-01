# AUTO MIND — piloto 3D original (01/12/2026)

Nueva serie experimental aprobada. VICE RADAR conserva GTA VI. Mantener destinos existentes, V7, derechos y presupuesto adicional cero. No sustituir tutoriales útiles ni escalar antes de validar el piloto.

## Personajes
Miko: panda rojo color canela, cejas crema, jersey verde y gafas redondas.
Tula: coneja azul grisácea, oreja doblada, cárdigan amarillo y ojos ámbar.
Primer episodio: La torre de tortitas. Humor visual sin diálogo, efectos sonoros originales. Diseño de personajes original, no copiar personajes de la referencia. Para siguientes episodios crear referencias aprobadas de ambos personajes, mantener paleta, vestuario y proporciones y validar backend image-to-video antes de adoptar.

## Ejecutar
- `python scripts/automind_3d_pilot.py --self-test`: contrato básico sin API.
- `python scripts/automind_3d_pilot.py`: dry-run sin gasto ni publicación.
- Backend documentado: https://fal.ai/models/fal-ai/kling-video/v3/pro/text-to-video/api
- Instalar fal-client y disponer de ffmpeg/ffprobe solo en entorno autorizado. Configurar FAL_KEY como secreto privado; nunca en código/chat.
- Tarifa orientativa consultada: 0.168 USD/s con audio; 1.68 USD por diez segundos. Confirmar precio, saldo, derechos y autorización expresa antes de ejecutar. Solo después: `python scripts/automind_3d_pilot.py --execute --approved-usd 2`. El argumento comprueba el importe declarado, no limita la factura del proveedor.
- Sin reintento automático; conservar request.json y revisar estado del proveedor ante fallo. Sin archivo final ni aprobación no hay publicación.
- No conectar este piloto a ningún publicador automáticamente.

## Validación
Duración 9.5–10.5s, vertical 9:16, resolución mínima 720x1280 para revisión, objetivo 1080x1920 nativo, decodificación completa, pista sonora, detección de congelación. PASS técnico no significa PASS creativo. Revisar a velocidad normal y fotograma a fotograma: identidad de personajes, actuación, anatomía, física, luz, movimiento real, coherencia, final, audio, derechos, originalidad, divulgación IA. Puntuar 0–10 por apartado, exigir 8/10 en todos antes de publicar y resolución objetivo; no engañar con reescalado. Registrar coste real, tiempo, proveedor, ID, decisión y métricas 24h/48h/7d si se autoriza publicación. Un clip de 10s es prueba creativa, no garantía de elegibilidad de monetización. Para TikTok Creator Rewards verificar requisitos actuales de duración y cuenta antes de diseñar formatos largos.
