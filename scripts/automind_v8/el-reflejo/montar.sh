#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python sonido.py
ffmpeg -v error -y -i espejo-v20001-0288.mp4 -i espejo-fx.wav \
 -vf "eq=contrast=1.14:brightness=-0.035:saturation=1.05,vignette=PI/6,drawbox=x=0:y=0:w=iw:h=ih:c=black:t=fill:enable='between(t,8.96,9.12)',ass=espejo.ass,setsar=1" \
 -af 'highpass=f=49,loudnorm=I=-18:LRA=10:TP=-2' \
 -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -t 12 -movflags +faststart \
 AUTO-MIND-El-reflejo-3D-sin-narrador.mp4
ffmpeg -v error -xerror -i AUTO-MIND-El-reflejo-3D-sin-narrador.mp4 -f null -
