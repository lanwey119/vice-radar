"""AUTO MIND: assemble actual motion clips, never substitute still-image zoom.

Use existing local video engine outputs, or an already-installed Wan2.1 CUDA runtime.
No installation, paid generation, upload, or publication is performed here.
Outputs are REVIEW until independent editorial and technical QA pass.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess as sp
import sys
import textwrap
from pathlib import Path

def safe_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Invalid episode ID")
    return value

def select(queue, eid):
    rows = [r for r in queue if r.get("id") == eid and r.get("brand") == "AUTO MIND" and r.get("format") == "short"]
    if len(rows) != 1:
        raise ValueError("Expected one AUTO MIND short")
    row = rows[0]
    if not (row.get("growth_decision") or {}).get("decision_id"):
        raise ValueError("Missing growth decision")
    if len(row.get("scenes", [])) < 3 or not all(s.get("spoken") and s.get("visual") for s in row["scenes"]):
        raise ValueError("Missing scenes")
    return row

def run(*args, cwd=None, capture=False, timeout=3600):
    return sp.run([str(x) for x in args], cwd=cwd, check=True, capture_output=capture, text=True, timeout=timeout)

def probe(path):
    d = json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",path,capture=True,timeout=60).stdout)
    stream = next(s for s in d["streams"] if s["codec_type"] == "video")
    duration = float(d["format"]["duration"])
    if duration < 2 or stream.get("width",0) < 256 or stream.get("height",0) < 256:
        raise ValueError("Invalid motion clip: " + str(path))
    return duration

def motion_check(path):
    # This rejects frozen sequences, not sophisticated image animation;
    # independent visual review remains mandatory.
    result = run("ffmpeg","-hide_banner","-nostats","-i",path,"-an","-vf","freezedetect=n=-50dB:d=1.5","-f","null","-",capture=True,timeout=180)
    if "freeze_start" in result.stderr:
        raise ValueError("Frozen frames require replacement: " + str(path))

def wan_preflight(home):
    engine = home / "Wan2.1"
    python = engine / ".venv/bin/python"
    weights = home / "weights"
    if not (engine / "generate.py").is_file() or not python.is_file() or not weights.is_dir():
        raise RuntimeError("Existing Wan runtime/weights not found; no installation attempted")
    if not shutil.which("nvidia-smi"):
        raise RuntimeError("CUDA runtime unavailable; use existing local motion engine clips instead")
    memory = run("nvidia-smi","--query-gpu=memory.total","--format=csv,noheader,nounits",capture=True,timeout=20).stdout
    if not any(int(line.strip()) >= 10000 for line in memory.splitlines() if line.strip()):
        raise RuntimeError("Wan preflight needs at least 10 GB VRAM; not a guarantee of render capacity")
    return engine, python, weights

def generate_wan(home, prompt, dest, seed):
    engine, python, weights = wan_preflight(home)
    run(python, "generate.py", "--task", "t2v-1.3B", "--size", "480*832",
        "--ckpt_dir", weights, "--offload_model", "True", "--t5_cpu",
        "--sample_shift", "8", "--sample_guide_scale", "6",
        "--base_seed", seed, "--prompt", prompt, "--save_file", dest, cwd=engine)
    return {"model":"Wan2.1-T2V-1.3B","seed":seed,"generated_video":True}

def external_provenance(root, eid, index):
    folder = root / eid
    clip = folder / ("scene-%02d.mp4" % index)
    meta = json.loads((folder / ("scene-%02d.json" % index)).read_text(encoding="utf-8"))
    if meta.get("generated_video") is not True or not meta.get("model") or not meta.get("prompt"):
        raise ValueError("Motion provenance missing for " + str(clip))
    if not clip.is_file():
        raise FileNotFoundError(clip)
    return clip, meta

def render(args):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    eid = safe_id(args.episode)
    ep = select(json.loads(args.queue.read_text(encoding="utf-8")), eid)
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folder = root / eid
    folder.mkdir(exist_ok=True)
    final = root / (eid + ".mp4")
    if final.exists():
        raise RuntimeError("Existing output; verify before retrying instead of overwriting")
    for command in ("ffmpeg","ffprobe"):
        if not shutil.which(command):
            raise RuntimeError(command + " not installed")
    if args.wan_home:
        wan_preflight(args.wan_home.resolve())
    voice = KPipeline(lang_code="e",repo_id="hexgrad/Kokoro-82M")
    # Use distinct Spanish voice identity; quality needs a real listening test.
    voice_id = args.voice
    shots, manifest, audio_tracks = [], [], []
    for i, scene in enumerate(ep["scenes"]):
        audio = [np.asarray(a,dtype=np.float32) for _,_,a in voice(scene["spoken"],voice=voice_id,speed=args.speed) if a is not None]
        if not audio:
            raise RuntimeError("Empty narration")
        a = np.concatenate(audio)
        if not np.isfinite(a).all() or np.max(np.abs(a)) < .001:
            raise RuntimeError("Invalid narration")
        a = np.pad(a,(1200,3600))
        audio_tracks.append(a)
    total = sum(len(a)/24000 for a in audio_tracks)
    if not 25 <= total <= 45:
        raise ValueError("Narration duration outside 25–45s; edit script before spending render time: %.2fs" % total)
    for i, (scene, audio) in enumerate(zip(ep["scenes"], audio_tracks)):
        duration = len(audio)/24000
        prompt = scene["visual"] + ", original fictional live-action style, continuous physical movement, coherent cinematic lighting, no logos, non-graphic horror"
        if args.wan_home:
            clip = folder / ("motion-%02d.mp4" % i)
            seed = (int(hashlib.sha256(eid.encode()).hexdigest()[:8],16)+i) % (2**31-1)
            if clip.exists():
                raise RuntimeError("Existing clip; review and import with provenance rather than duplicate render")
            meta = generate_wan(args.wan_home.resolve(),prompt,clip,seed)
        else:
            clip, meta = external_provenance(args.clips.resolve(),eid,i)
        source_duration = probe(clip)
        motion_check(clip)
        # Match scene length through bounded time scaling; no still-image fallback.
        factor = duration/source_duration
        if not .5 <= factor <= 2:
            raise ValueError("Clip and narration timing mismatch; regenerate scene")
        wav = folder / ("%02d.wav" % i)
        sf.write(wav,audio,24000)
        caption = folder / ("caption-%02d.txt" % i)
        caption.write_text("\n".join(textwrap.wrap(scene["spoken"],width=34)),encoding="utf-8")
        shot = folder / ("shot-%02d.mp4" % i)
        vf = ("setpts=%.8f*PTS,fps=30,scale=1080:1920:force_original_aspect_ratio=increase,"
              "crop=1080:1920,setsar=1,drawtext=textfile=%s:expansion=none:fontsize=49:"
              "fontcolor=white:borderw=3:bordercolor=black:box=1:boxcolor=black@0.45:"
              "boxborderw=18:x=(w-tw)/2:y=h*0.68") % (factor,caption.name)
        run("ffmpeg","-y","-v","error","-i",clip,"-i",wav,"-vf",vf,
            "-t","%.6f"%duration,"-map","0:v:0","-map","1:a:0","-c:v","libx264",
            "-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000",
            "-ac","2","-b:a","256k",shot,cwd=folder)
        shots.append(shot.name)
        manifest.append({"spoken":scene["spoken"],"prompt":prompt,"duration":duration,"clip":clip.name,
                         "clip_sha256":hashlib.file_digest(clip.open("rb"),"sha256").hexdigest(),
                         "provenance":meta})
    listing = folder / "concat.txt"
    listing.write_text("".join("file '"+name+"'\n" for name in shots),encoding="utf-8")
    joined = folder / "joined.mp4"
    run("ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",listing,"-c","copy",joined)
    run("ffmpeg","-y","-v","error","-i",joined,"-map","0:v","-map","0:a",
        "-c:v","copy","-af","loudnorm=I=-14:TP=-1.8:LRA=7","-c:a","aac","-ar","48000",
        "-ac","2","-b:a","256k","-movflags","+faststart",final)
    run("ffmpeg","-v","error","-xerror","-i",final,"-f","null","-",timeout=180)
    final.with_suffix(".json").write_text(json.dumps({"status":"review","brand":"AUTO MIND","format":"short",
      "source":ep["source"],"model":"local motion clips","voice_id":voice_id,"voice_speed":args.speed,
      "growth_decision":ep["growth_decision"],"scenes":manifest,"publication_authorized":False},
      ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("REVIEW generated; run technical QA and independent listening/visual review:", final)

def self_test():
    sample = {"id":"am-test","brand":"AUTO MIND","format":"short","growth_decision":{"decision_id":"test"},
              "scenes":[{"spoken":"test","visual":"test"}]*3}
    assert select([sample],"am-test") == sample
    try:
        safe_id("../bad")
    except ValueError:
        pass
    else:
        raise AssertionError("Unsafe ID accepted")
    try:
        select([dict(sample,growth_decision={})],"am-test")
    except ValueError:
        pass
    else:
        raise AssertionError("Missing feedback trace accepted")
    print("AUTO MIND input validation self-test passed; no model or render was tested.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--queue",type=Path)
    p.add_argument("--episode")
    p.add_argument("--output",type=Path,default=Path("output-automind-motion"))
    g = p.add_mutually_exclusive_group()
    g.add_argument("--clips",type=Path,help="Local motion clips and provenance by episode")
    g.add_argument("--wan-home",type=Path,help="Existing local Wan installation, no download")
    p.add_argument("--voice",choices=["em_santa","ef_dora"],default="em_santa")
    p.add_argument("--speed",type=float,default=.96)
    a=p.parse_args()
    if a.self_test:
        self_test()
    elif a.queue and a.episode and (a.clips or a.wan_home) and .85<=a.speed<=1.1:
        render(a)
    else:
        p.error("Provide queue, episode and one local motion backend; no still-image fallback.")
