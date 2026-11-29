#!/usr/bin/env bash
set -euo pipefail
command -v nvidia-smi >/dev/null || { echo "CUDA GPU required; keep V5 fallback"; exit 1; }
nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | awk '$1>=10000 {ok=1} END{exit !ok}' || { echo "Use a GPU with at least 10 GB VRAM for this pilot"; exit 1; }
root="${WAN_HOME:-$HOME/vice-radar-wan}"
mkdir -p "$root"
[[ -d "$root/Wan2.1/.git" ]] || git clone https://github.com/Wan-Video/Wan2.1.git "$root/Wan2.1"
cd "$root/Wan2.1"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install 'torch>=2.4.0' 'huggingface_hub[cli]'
pip install -r requirements.txt
hf download Wan-AI/Wan2.1-T2V-1.3B --local-dir "$root/weights"
python generate.py --task t2v-1.3B --size '480*832' --ckpt_dir "$root/weights" --offload_model True --t5_cpu --sample_shift 8 --sample_guide_scale 6 --prompt "Original fictional coastal city at dusk, cinematic tracking shot, realistic street lights, no logos, no game footage" --save_file "$root/pilot-REVIEW.mp4"
