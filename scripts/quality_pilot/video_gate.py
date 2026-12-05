#!/usr/bin/env python3
"""Offline short-video gate. Requires Python 3, ffprobe and ffmpeg on PATH.

python3 video_gate.py cut.mp4 --mode review --series horror
python3 video_gate.py cut.mp4 --mode final --series horror --attestation review.json

Exit 0 = technical review only (REVIEW_ONLY), or final criteria met (FINAL_QA_PASS).
Exit 1 = BLOCK. Never uploads, schedules or grants publication approval. JSON output.
Final is 25–45s by default; review is 8–15s. Override limits for a different brief.
Editorial attestation format is in README.md; it must name the exact file SHA-256.
"""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import date
from fractions import Fraction
from pathlib import Path

CHECKS = (
    "hook_visible_first_second",
    "subtitles_visual_and_synced",
    "rights_and_music_verified",
    "whole_voice_mix_listened",
)
HUMAN_CHECK = "independent_subject_motion_not_zoom"


def run(*args):
    cp = subprocess.run(args, capture_output=True, text=True, timeout=180, check=True)
    return cp.stdout, cp.stderr


def read_probe(video):
    out, _ = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video))
    return json.loads(out)


def decode_metrics(video, duration, video_stream, audio_stream):
    _, stderr = run("ffmpeg", "-nostdin", "-v", "info", "-xerror", "-i", str(video),
                    "-map", f"0:{video_stream}", "-map", f"0:{audio_stream}", "-vf",
                    "blackdetect=d=0.15:pix_th=0.10:pic_th=0.98", "-af", "volumedetect", "-f", "null", "-")
    seconds = sum(float(x) for x in re.findall(r"black_duration:([0-9.]+)", stderr))
    peak = re.search(r"max_volume:\s*(-?[0-9.]+) dB", stderr)
    if peak is None:
        raise ValueError("audio peak measurement missing")
    return min(1.0, seconds / duration), float(peak.group(1))


def sha256_file(video):
    with video.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_attestation(doc, digest, series):
    if not isinstance(doc, dict):
        return ["attestation must be a JSON object"]
    errors = []
    if doc.get("video_sha256") != digest:
        errors.append("attestation does not match the video SHA-256")
    reviewer = doc.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        errors.append("attestation must identify the reviewer")
    names = CHECKS + ((HUMAN_CHECK,) if series == "horror" else ())
    for name in names:
        check = doc.get(name)
        if not isinstance(check, dict) or check.get("passed") is not True:
            errors.append(f"{name}: explicitly passing editorial check required")
            continue
        evidence = check.get("evidence")
        if not isinstance(evidence, str) or not evidence.strip():
            errors.append(f"{name}: evidence required")
    return errors


def evaluate(video, mode, series, min_s, max_s, max_black, attestation=None):
    errors, facts = [], {}
    result = {"status": "BLOCK", "mode": mode, "series": series, "technical": facts, "errors": errors}
    if mode == "final" and "review" in video.stem.casefold():
        errors.append("a REVIEW file cannot qualify as a final cut")
    try:
        p = read_probe(video)
        streams = p["streams"]
        v = next((s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), None)
        a = next((s for s in streams if s.get("codec_type") == "audio"), None)
        d = float(p["format"]["duration"])
        facts["duration_seconds"] = d
        if not min_s <= d <= max_s:
            errors.append(f"duration outside {min_s:g}–{max_s:g}s")
        if not v:
            errors.append("video stream missing")
        else:
            width, height = v["width"], v["height"]
            raw_sar = v.get("sample_aspect_ratio")
            sar = Fraction(1) if raw_sar in (None, "N/A") else Fraction(raw_sar.replace(":", "/"))
            facts.update(width=width, height=height, sample_aspect_ratio=str(sar))
            rotations = [int(x.get("rotation", 0)) for x in v.get("side_data_list", [])]
            rotations.append(int(v.get("tags", {}).get("rotate", 0)))
            if Fraction(width, height) != Fraction(9, 16) or sar != 1 or any(r % 360 for r in rotations):
                errors.append("expected unrotated square-pixel 9:16 video")
        facts["audio_stream"] = bool(a)
        if not a:
            errors.append("audio stream missing")
        if not errors:
            ratio, peak = decode_metrics(video, d, v["index"], a["index"])
            facts["detected_black_ratio"] = round(ratio, 4)
            facts["audio_peak_dbfs_approx"] = peak
            if peak < -45:
                errors.append("audio effectively silent (peak below -45 dBFS)")
            if ratio > max_black:
                errors.append(f"near-black detected over {max_black:.0%} of the timeline")
        digest = sha256_file(video)
        facts["sha256"] = digest
    except (OSError, KeyError, ValueError, ZeroDivisionError, subprocess.SubprocessError) as e:
        errors.append(f"technical inspection failed: {e}")
        return result

    if mode == "final":
        revision = video.with_name("revision.json")
        if revision.is_file():
            try:
                saved = json.loads(revision.read_text(encoding="utf-8"))
                if isinstance(saved, dict) and saved.get("sha256") == digest and saved.get("status") in (
                    "REVIEW", "REVIEW_ONLY",
                ):
                    errors.append("revision.json marks this exact cut as REVIEW")
            except (OSError, ValueError) as e:
                errors.append(f"cannot read revision metadata: {e}")
        if not attestation:
            errors.append("final mode requires a dated editorial attestation for this cut")
        else:
            try:
                doc = json.loads(attestation.read_text(encoding="utf-8"))
                errors.extend(verify_attestation(doc, digest, series))
                if not isinstance(doc, dict) or not isinstance(doc.get("reviewed_on"), str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", doc["reviewed_on"]):
                    errors.append("attestation requires reviewed_on as YYYY-MM-DD")
                else:
                    date.fromisoformat(doc["reviewed_on"])
            except (OSError, ValueError) as e:
                errors.append(f"cannot read attestation: {e}")
    if not errors:
        result["status"] = "FINAL_QA_PASS" if mode == "final" else "REVIEW_ONLY"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", type=Path)
    parser.add_argument("--mode", choices=("review", "final"), required=True)
    parser.add_argument("--series", choices=("horror", "news", "demo"), required=True)
    parser.add_argument("--attestation", type=Path)
    parser.add_argument("--min-seconds", type=float)
    parser.add_argument("--max-seconds", type=float)
    parser.add_argument("--max-black-ratio", type=float, default=0.35,
                        help="Default 0.35; calibrated heuristic only. Dark stylistic exceptions require review.")
    args = parser.parse_args()
    default_bounds = (8, 15) if args.mode == "review" else (25, 45)
    lo = default_bounds[0] if args.min_seconds is None else args.min_seconds
    hi = default_bounds[1] if args.max_seconds is None else args.max_seconds
    if not (0 < lo <= hi and 0 <= args.max_black_ratio < 1):
        parser.error("invalid limits")
    result = evaluate(args.video, args.mode, args.series, lo, hi, args.max_black_ratio, args.attestation)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
