#!/usr/bin/env bash
# Run from the directory containing ascensor.ass. Args: silent MP4, 10s WAV, output MP4.
set -euo pipefail
ffmpeg -v error -y -i "$1" -i "$2" -vf "scale=720:1280:flags=lanczos,setsar=1,ass=ascensor.ass" -map 0:v:0 -map 1:a:0 -t 10 -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$3"
