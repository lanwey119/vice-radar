#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -v error -y -i telefonillo-base0001-0480.mp4 -i mezcla-santa.wav \
 -vf "eq=contrast=1.13:brightness=-0.018:saturation=0.93,vignette=PI/7,ass=texto-santa.ass,setsar=1" \
 -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k \
 -af "highpass=f=58,loudnorm=I=-16:LRA=8:TP=-2" -ar 48000 -movflags +faststart -t 20 \
 AUTO-MIND-El-telefonillo-3D-Santa.mp4
ffmpeg -v error -xerror -i AUTO-MIND-El-telefonillo-3D-Santa.mp4 -f null -
