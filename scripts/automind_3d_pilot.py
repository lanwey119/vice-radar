"""AUTO MIND cinematic 3D pilot. Dry run by default; never publishes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.request

MODEL = "fal-ai/kling-video/v3/pro/text-to-video"
ESTIMATE_USD = 1.68
PROMPT = """Vertical 9:16, ten-second continuous original theatrical-quality stylized 3D animated comedy. Two original anthropomorphic animals: Miko, a round cinnamon-red panda with cream eyebrows, green knitted sweater and tiny circular glasses; Tula, a tall blue-gray rabbit with one bent ear, yellow cardigan and amber eyes. Cozy kitchen at dawn, warm practical lights and cool window light, detailed fur, cloth and physically plausible shadows. 0–2s: Miko proudly places an absurdly tall stack of pancakes on a plate; Tula stares. 2–6s: the stack slowly tilts, both react with expressive eyes and brows, Miko catches it with both paws. 6–10s: a single pancake lands perfectly on Tula's head, brief deadpan eye contact, then both laugh silently. Natural weight, believable physics, subtle breathing, coordinated gaze, smooth restrained camera push, stable anatomy and character colors throughout. No cuts, no captions, no speech, no logos, original sound effects only: plate clink, soft pancake plop, room tone. End on readable expression."""
PAYLOAD = {"prompt": PROMPT, "duration": "10", "aspect_ratio": "9:16",
           "generate_audio": True, "enable_safety_checker": True,
           "negative_prompt": "frozen poses, slideshow, morphing faces, extra limbs, flicker, distorted anatomy, text, watermarks, copyrighted characters, dialogue"}

def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=180)

def qa(path):
    info = json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    w,h = v["width"],v["height"]
    duration = float(info["format"]["duration"])
    if not (9.5 <= duration <= 10.5 and w >= 720 and h >= 1280 and abs(w/h-9/16)<0.02):
        raise ValueError("Duration or resolution/aspect ratio outside pilot limits")
    if not any(s["codec_type"]=="audio" for s in info["streams"]):
        raise ValueError("Expected audio stream")
    run("ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-")
    f = run("ffmpeg","-hide_banner","-nostats","-i",str(path),"-an","-vf","freezedetect=n=-50dB:d=1.5","-f","null","-")
    if "freeze_start" in f.stderr:
        raise ValueError("Frozen frames detected")
    return {"width":w,"height":h,"duration":duration,"technical_checks":"PASS",
            "visual_audio_review":"PENDING","native_1080p":w>=1080 and h>=1920}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute", action="store_true", help="One billable request; explicit approval required")
    p.add_argument("--approved-usd", type=float, default=0)
    p.add_argument("--output", type=Path, default=Path("output-automind-3d"))
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        assert PAYLOAD["duration"]=="10" and PAYLOAD["aspect_ratio"]=="9:16"
        assert ESTIMATE_USD>0 and PAYLOAD["enable_safety_checker"]
        print("PASS: payload contract only; no API called")
        return
    if not a.execute:
        print(json.dumps({"status":"DRY_RUN","model":MODEL,"estimated_usd":ESTIMATE_USD,
                          "publication_authorized":False,"payload":PAYLOAD},indent=2))
        return
    if not (ESTIMATE_USD <= a.approved_usd <= 2.0):
        p.error("Explicit authorization of estimated charge required (1.68–2.00 USD); verify actual provider pricing first")
    if not os.environ.get("FAL_KEY"):
        p.error("FAL_KEY must be configured privately")
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
        p.error("ffmpeg and ffprobe required")
    import fal_client
    a.output.mkdir(parents=True,exist_ok=True)
    state = a.output/"request.json"
    dest = a.output/"pilot-REVIEW.mp4"
    if dest.exists():
        p.error("Pilot already exists; review instead of generating again")
    # Exclusive reservation prevents accidental duplicate charges on reruns.
    with state.open("x",encoding="utf-8") as f:
        json.dump({"status":"SUBMISSION_PENDING","model":MODEL,"estimated_usd":ESTIMATE_USD},f)
    handler = fal_client.submit(MODEL,arguments=PAYLOAD)
    state.write_text(json.dumps({"status":"SUBMITTED","model":MODEL,"request_id":handler.request_id,
                                "estimated_usd":ESTIMATE_USD}),encoding="utf-8")
    result = handler.get()
    url = result["video"]["url"]
    if not url.startswith("https://"):
        raise ValueError("Expected HTTPS result")
    with urllib.request.urlopen(url,timeout=120) as src, dest.open("xb") as out:
        shutil.copyfileobj(src,out)
    checks=qa(dest)
    with dest.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    (a.output/"pilot-REVIEW.json").write_text(json.dumps({"status":"REVIEW","brand":"AUTO MIND",
        "model":MODEL,"request_id":handler.request_id,"payload":PAYLOAD,"sha256":digest,
        "estimated_usd":ESTIMATE_USD,"actual_cost_usd":None,"publication_authorized":False,
        "qa":checks},indent=2),encoding="utf-8")
    print("REVIEW only; independent visual, audio, rights and editorial checks required")

if __name__=="__main__":
    main()
