"""Technical QA for V6 review artifacts; never authorizes publication."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=180)

def inspect(path):
    report={"file":path.name,"status":"BLOCK","checks":{},"publication_authorized":False}
    checks=report["checks"]
    try:
        manifest=json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        decision=manifest.get("growth_decision") or {}
        checks["decision_trace"]=bool(decision.get("decision_id") and decision.get("variant") and decision.get("experiment"))
        checks["review_status"]=manifest.get("status")=="review"
        checks["source_present"]=bool(manifest.get("source"))
        checks["scene_metadata"]=bool(manifest.get("scenes")) and all(s.get("spoken") and s.get("prompt") and s.get("duration",0)>0 for s in manifest["scenes"])
        probe=json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)).stdout)
        v=next(s for s in probe["streams"] if s["codec_type"]=="video")
        a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
        duration=float(probe["format"]["duration"])
        checks["video_format"]=(v["width"],v["height"],v["codec_name"],v["pix_fmt"])==(1080,1920,"h264","yuv420p")
        checks["audio_format"]=a["codec_name"]=="aac" and int(a["sample_rate"])==48000
        checks["short_duration"]=25<=duration<=45
        report["duration_seconds"]=duration
        run("ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-")
        checks["full_decode"]=True
        output=run("ffmpeg","-hide_banner","-nostats","-i",str(path),"-vn","-af","loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json","-f","null","-").stderr
        blocks=re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}",output,re.S)
        if not blocks:
            raise ValueError("Missing loudness measurement")
        loud=json.loads(blocks[-1])
        i,tp=float(loud["input_i"]),float(loud["input_tp"])
        checks["loudness"]=-17<=i<=-11
        checks["true_peak"]=tp<=-1
        report["audio_lufs"]=i if checks["loudness"] else str(i)
        report["true_peak_dbtp"]=tp if tp>-100 else str(tp)
        with path.open("rb") as f:
            report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
        report["status"]="TECHNICAL_PASS_REVIEW_REQUIRED" if all(checks.values()) else "BLOCK"
    except (OSError,ValueError,KeyError,StopIteration,TypeError,subprocess.SubprocessError) as e:
        report["error_type"]=type(e).__name__
    report["still_required"]=["source and commercial rights verification","independent perceptual review of voice, visual relevance and captions","authorized destination and publishing approval"]
    return report

def main():
    directory=Path(sys.argv[1])
    paths=sorted(directory.glob("*.mp4"))
    reports=[inspect(p) for p in paths]
    output={"reports":reports,"publication_authorized":False}
    Path(sys.argv[2]).write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print("Technical QA reports:",len(reports))
    return 0 if reports and all(r["status"]=="TECHNICAL_PASS_REVIEW_REQUIRED" for r in reports) else 1

if __name__=="__main__":
    sys.exit(main())
