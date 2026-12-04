#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -v error -y -i marte-3d-dora-base.mp4 -i ../automind_voice_v9/ef_dora-098.wav \
 -f lavfi -i 'anoisesrc=color=brown:amplitude=0.024:duration=12:seed=672' \
 -filter_complex '[1:a]adelay=280,highpass=f=65,apad=whole_dur=12[v];[2:a]highpass=f=50,lowpass=f=430,afade=t=in:d=0.37,afade=t=out:st=10.4:d=1.6[a];[v][a]amix=inputs=2:normalize=0,loudnorm=I=-16:LRA=8:TP=-2[aout]' \
 -map 0:v -map '[aout]' -c:v copy -c:a aac -b:a 160k -ar 48000 -t 12 -movflags +faststart AUTO-MIND-Atardecer-en-Marte-3D.mp4
ffmpeg -v error -xerror -i AUTO-MIND-Atardecer-en-Marte-3D.mp4 -f null -
