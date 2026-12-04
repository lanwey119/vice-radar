#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python foley.py
ffmpeg -v error -y -framerate 16 -start_number 1 -i clean/cerrojo-%04d.png -i cerrojo-foley.wav \
 -vf "format=yuv420p,scale=540:960:flags=lanczos,setsar=1" \
 -af 'highpass=f=45,loudnorm=I=-18:LRA=8:TP=-2' \
 -c:v libx264 -preset fast -crf 18 -c:a aac -b:a 192k -ar 48000 -t 6 -movflags +faststart \
 AUTO-MIND-El-cerrojo-prueba-realismo-3D.mp4
ffmpeg -v error -xerror -i AUTO-MIND-El-cerrojo-prueba-realismo-3D.mp4 -f null -
