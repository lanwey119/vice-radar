"""V6 feedback engine. Offline, standard library only. Never upload private input/output.
Input: JSON array of snapshots; one per video/platform/age (24, 48, 168 hours).
Required: brand, platform, format, video_id, age_hours, experiment, variant.
Optional: engaged_views, views, average_view_percentage, stayed_to_watch_pct,
subscribers_gained, shares, watch_minutes, ctr_pct. Missing metrics remain missing.
Use a single changed variable per experiment and a baseline variant named control.
"""
import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

AGES = {24, 48, 168}
BRANDS = {"AUTO MIND", "VICE RADAR"}
PLATFORMS = {"youtube", "tiktok"}
FORMATS = {"short", "long"}
RAW = ("engaged_views", "views", "average_view_percentage",
       "stayed_to_watch_pct", "subscribers_gained", "shares",
       "watch_minutes", "ctr_pct")
MIN_GROUP = 5

def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0

def analyze(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array")
    groups = defaultdict(lambda: defaultdict(list))
    seen = set()
    for r in rows:
        if not isinstance(r, dict):
            raise ValueError("Invalid snapshot")
        brand, platform, fmt = (r.get(k) for k in ("brand", "platform", "format"))
        age = r.get("age_hours")
        vid, exp, variant = (r.get(k) for k in ("video_id", "experiment", "variant"))
        if brand not in BRANDS or platform not in PLATFORMS or fmt not in FORMATS or age not in AGES:
            raise ValueError("Unknown brand/platform/format or snapshot age")
        if not all(isinstance(s, str) and s.strip() for s in (vid, exp, variant)):
            raise ValueError("Missing video_id, experiment or variant")
        key = (brand, platform, vid, age)
        if key in seen:
            raise ValueError("Duplicate video/platform/age snapshot: " + str(key))
        seen.add(key)
        for k in RAW:
            if r.get(k) is not None and not number(r[k]):
                raise ValueError("Invalid metric: " + k)
        if any(r.get(k, 0) is not None and r.get(k, 0) > 100 for k in ("stayed_to_watch_pct", "ctr_pct")):
            raise ValueError("Percentage outside range")
        d = {k: r[k] for k in RAW if r.get(k) is not None}
        # Never silently mix engaged and total views in rates.
        denom = "engaged_views" if platform == "youtube" else "views"
        if d.get(denom, 0) > 0:
            for k in ("subscribers_gained", "shares"):
                if k in d:
                    d[k + "_per_1000_" + denom] = 1000 * d[k] / d[denom]
        groups[(brand, platform, fmt, age, exp)][variant].append(d)
    out = []
    for key, variants in sorted(groups.items()):
        brand, platform, fmt, age, exp = key
        entry = dict(brand=brand, platform=platform, format=fmt,
                     age_hours=age, experiment=exp, variants=[])
        primary = ("engaged_views" if platform == "youtube" else "views") if fmt == "short" else "watch_minutes"
        for name, items in sorted(variants.items()):
            base = variants.get("control", [])
            summary = {}
            keys = sorted(set(k for d in items for k in d))
            for k in keys:
                vals = [d[k] for d in items if k in d]
                ref = [d[k] for d in base if k in d]
                m = statistics.median(vals)
                b = statistics.median(ref) if ref else None
                summary[k] = {"median": m, "n": len(vals), "control_median": b,
                              "control_n": len(ref),
                              "relative_change_pct": round(100*(m/b-1), 2) if b and len(ref)>=MIN_GROUP and len(vals)>=MIN_GROUP else None}
            state = "baseline" if name == "control" else "collect_more_data"
            p = summary.get(primary, {})
            change = p.get("relative_change_pct")
            guard = summary.get("average_view_percentage", {})
            if name != "control" and change is not None:
                # A promising signal is not proof of causation. Retest before scaling.
                guard_change = guard.get("relative_change_pct")
                if guard_change is not None and guard_change < -10:
                    state = "review_retention_drop"
                elif change >= 20 and guard_change is not None:
                    state = "promising_retest"
                elif change <= -20:
                    state = "review_underperformance"
                else:
                    state = "continue_controlled_test"
            entry["variants"].append({"variant": name, "videos": len(items),
                                      "primary_metric": primary, "recommendation": state,
                                      "metrics": summary})
        out.append(entry)
    return {"minimum_per_arm": MIN_GROUP, "groups": out,
            "note": "Exploratory comparisons only; not causal, not YPP eligibility metrics. Retest at equal age."}

def self_test():
    base = dict(brand="VICE RADAR", platform="youtube", format="short",
                age_hours=24, experiment="hook", average_view_percentage=80)
    rows = [dict(base, video_id=str(i), variant="control" if i<5 else "question",
                 engaged_views=100 if i<5 else 150) for i in range(10)]
    report = analyze(rows)
    assert report["groups"][0]["variants"][1]["recommendation"] == "promising_retest"
    assert analyze(rows[:6])["groups"][0]["variants"][1]["recommendation"] == "collect_more_data"
    rows[-1]["average_view_percentage"] = 20
    assert analyze(rows)["groups"][0]["variants"][1]["recommendation"] == "promising_retest"
    try:
        analyze(rows + [rows[0]])
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate accepted")
    assert analyze([])["groups"] == []
    print("V6 feedback self-test passed")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.input:
        result = json.dumps(analyze(json.loads(args.input.read_text(encoding="utf-8"))),
                            ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(result + "\n", encoding="utf-8")
        else:
            print(result)
    else:
        parser.error("Use --input or --self-test")
