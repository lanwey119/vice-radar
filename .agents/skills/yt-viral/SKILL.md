---
name: yt-viral
description: >-
  Find what is actually working in the user's niche on YouTube and rank it
  by how far each video beat its own channel, then name the formula. Use for
  "what's working right now", "find viral videos in my niche", "why did this
  blow up", competitor research, or a swipe file.
---

# yt-viral

## Uso en AUTO MIND

Investiga terror narrativo, suspense cotidiano y animación 3D original. Usa páginas públicas y registra URL, canal, fecha publicada, hora observada, formato y vistas. Con `swipe.py` filtra primero a clips de formato y edad comparables. Presenta el resultado como múltiplo de vistas acumuladas, con tamaño de muestra. Calcula vistas/hora solo con dos recuentos fechados del mismo vídeo y cohortes comparables. Extrae estructura, conflicto y cadencia para crear historias propias.

Consulta el [flujo editorial del proyecto](../../../docs/automind-youtube.md).

Raw view counts rank channel size, not ideas. This ranks by **multiple over each channel's own
median**, which is the only version of the question that is about the video.

```bash
python3 swipe.py collected.json --min 2.0
```

## Collecting the input

You need at least **four videos per channel** or a median means nothing, and the tool will skip the
channel and tell you it did. Recoge observaciones de páginas públicas mediante búsquedas o listados autorizados. Conserva fechas y fuentes en el documento de investigación, aparte del JSON de entrada.

```json
[{"channel":"...","title":"...","views":412000,"url":"...","duration":613}]
```

**Read, do not scrape.** Public listings only, never a logged-in session, never the user's own
account credentials.

## Reading the output

The multiple is the signal. The formula line is a judgement about the TITLE, matched against
[the 21 formulas](../yt-script/hooks.json) - it is not a claim about why the video worked, and you
should say so when you present it.

What to hand back: the top five with their multiples, the formula each used, and the ONE structural
thing they share. Then the harder line - which of those the user could actually make this week, in
their voice, with what they have.

## The gate

Entrega resultados y evidencias para revisión. La publicación y las mutaciones de cuenta siguen la autorización y los controles del proyecto.
