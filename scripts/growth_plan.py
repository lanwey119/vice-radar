"""Connect private measured feedback to actual editorial scenes. Standard library.
Candidates: list of episodes with id, brand, format, experiment, variants (control and
treatments, each containing label, source and scenes). One episode per creative.
Never publishes; output contains creative decisions, not private analytics.
"""
import argparse
import hashlib
import json
from pathlib import Path
from growth_feedback import analyze

def plan(rows, candidates):
    report = analyze(rows)
    groups = report["groups"]
    seen = set()
    queue = []
    for c in candidates:
        brand, fmt, exp, eid = (c[k] for k in ("brand", "format", "experiment", "id"))
        platform = c.get("learning_platform", "youtube")
        if brand not in ("AUTO MIND", "VICE RADAR") or fmt not in ("short", "long") or platform not in ("youtube", "tiktok"):
            raise ValueError("Invalid cohort")
        if not isinstance(eid, str) or not eid or not all(ch.isascii() and (ch.isalnum() or ch in "-_") for ch in eid) or eid in seen:
            raise ValueError("Invalid or duplicate episode id")
        seen.add(eid)
        variants = c["variants"]
        if "control" not in variants or len(variants) < 2:
            raise ValueError("Control and treatment required")
        for v in variants.values():
            if not isinstance(v.get("scenes"), list) or not v["scenes"] or not all(isinstance(s.get("spoken"), str) and s["spoken"].strip() and isinstance(s.get("visual"), str) and s["visual"].strip() for s in v["scenes"]):
                raise ValueError("Invalid creative scenes")
            if not v.get("label") or not v.get("source"):
                raise ValueError("Missing editorial metadata")
        serialized = [json.dumps(v["scenes"], sort_keys=True, ensure_ascii=False) for v in variants.values()]
        if len(set(serialized)) != len(serialized):
            raise ValueError("Variants must differ in actual creative")
        eligible = [g for g in groups if (g["brand"],g["platform"],g["format"],g["experiment"]) == (brand,platform,fmt,exp)]
        # Choose newest comparable age with a meaningful signal; avoid mixing metrics.
        group = max(eligible, key=lambda g:g["age_hours"], default=None)
        names = sorted(variants)
        digest = hashlib.sha256(eid.encode()).hexdigest()
        # Stable exploratory assignment, not a causal or randomized controlled claim.
        pick = names[int(digest[:8],16) % len(names)]
        reason = "exploratory_assignment"
        if group:
            recommendations = {v["variant"]:v["recommendation"] for v in group["variants"]}
            promising = sorted(n for n in names if recommendations.get(n)=="promising_retest")
            bad = {n for n in names if recommendations.get(n) in ("review_retention_drop","review_underperformance")}
            if promising:
                # Keep control in retest; do not scale automatically.
                pool = ["control"] + promising
                pick = pool[int(digest[:8],16) % len(pool)]
                reason = "retest_promising_with_control"
            elif pick in bad:
                pick = "control"
                reason = "protect_control_pending_review"
        v = variants[pick]
        decision = {"experiment":exp,"variant":pick,"reason":reason,"learning_platform":platform,
                    "decision_id":hashlib.sha256((eid+":"+exp+":"+pick+":"+reason).encode()).hexdigest()[:20]}
        queue.append({"id":eid,"brand":brand,"format":fmt,"label":v["label"],"source":v["source"],
                      "scenes":v["scenes"],"growth_decision":decision})
    return queue

def self_test():
    base={"brand":"VICE RADAR","platform":"youtube","format":"short","age_hours":24,"experiment":"hook","average_view_percentage":80}
    rows=[dict(base,video_id=str(i),variant="control" if i<5 else "question",engaged_views=100 if i<5 else 150) for i in range(10)]
    v=lambda spoken: {"label":"TEST","source":"synthetic fixture only","scenes":[{"spoken":spoken,"visual":"synthetic fixture"}]}
    candidates=[{"id":f"test-{i}","brand":"VICE RADAR","format":"short","experiment":"hook","variants":{"control":v("Control"),"question":v("Question"),"other":v("Other")}} for i in range(20)]
    out=plan(rows,candidates)
    assert {x["growth_decision"]["variant"] for x in out} == {"control","question"}
    assert all(x["growth_decision"]["reason"]=="retest_promising_with_control" for x in out)
    assert all(x["scenes"][0]["spoken"]==("Question" if x["growth_decision"]["variant"]=="question" else "Control") for x in out)
    assert all(x["growth_decision"]["reason"]=="exploratory_assignment" for x in plan([],candidates))
    assert plan(rows,candidates)==out
    assert "engaged_views" not in json.dumps(out)
    print("V6 feedback-to-render-queue self-test passed (synthetic data only)")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshots",type=Path)
    p.add_argument("--candidates",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test: self_test()
    elif a.snapshots and a.candidates and a.output:
        a.output.write_text(json.dumps(plan(json.loads(a.snapshots.read_text()),json.loads(a.candidates.read_text())),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    else: p.error("Provide private snapshots, candidates and output, or --self-test")
