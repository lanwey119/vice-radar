#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks.

    python3 retention.py retention.csv
    python3 retention.py retention.csv --transcript transcript.srt   # names what was said at each drop
    python3 retention.py retention.csv --unit seconds --json

Get the file from Studio: Analytics -> a video -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention". Two columns, a position (percent or seconds) and a
percentage still watching. If units are unlabeled and the axis could be seconds or percent,
pass --unit explicitly. --duration converts a percent axis to seconds.

It reports three things, because they are three different problems with three different fixes:
  HOOK LEAK    what you lost in the opening window (default 30 seconds)
  CLIFFS       single steep drops - a specific moment people left at
  SLIDE        the steady bleed rate across the flat middle

With --transcript it prints what you were saying at each cliff, which is the only version of this
report you can act on without scrubbing the video yourself.
"""
import argparse
import csv
import json
import math
import os
import re
import sys


def number(value):
    text = value.strip().removesuffix("%").strip()
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "")
        else:
            text = text.replace(",", "")
    return float(text.replace(",", "."))


def load_export(path):
    rows = []
    units = set()
    column_count = None
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as stream:
        sample = stream.read(8192)
        stream.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            first_line = next((line for line in sample.splitlines() if line.strip()), "")
            try:
                dialect = csv.Sniffer().sniff(first_line, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
        for row in csv.reader(stream, dialect):
            if not row or not any(cell.strip() for cell in row):
                continue
            if column_count is None:
                column_count = len(row)
            elif dialect.delimiter == "," and len(row) > column_count:
                raise ValueError("ambiguous CSV fields: quote decimal commas or use a semicolon delimiter")
            values = []
            for cell in row:
                try:
                    value = number(cell)
                except ValueError:
                    continue
                if math.isfinite(value):
                    values.append((value, cell))
            if len(values) >= 2:
                (position, first), (retention, _) = values[:2]
                if first.strip().endswith("%"):
                    units.add("percent")
                rows.append((position, retention))
            elif not rows:
                label = row[0].casefold()
                if "%" in label or re.search(r"\b(?:percent(?:age)?|porcentaje)\b", label):
                    units.add("percent")
                if re.search(r"(?:\b(?:sec(?:s|ond(?:s)?)?|seg(?:s|undo(?:s)?)?)\b|\(s\)|\[s\]|(?:^|\s)s$)", label):
                    units.add("seconds")
    return rows, units


def load_csv(path):
    """Read the first two numeric columns from a YouTube retention export."""
    return load_export(path)[0]


def main():
    parser = argparse.ArgumentParser(description="Diagnose a YouTube audience-retention CSV.")
    parser.add_argument("csv")
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--transcript")
    parser.add_argument("--duration", type=float, help="Video duration in seconds (for a percent axis).")
    parser.add_argument("--hook-seconds", type=float, help="Opening window in seconds, for example 2 for a Short.")
    parser.add_argument("--unit", choices=("auto", "seconds", "percent"), default="auto",
                        help="Unit of the CSV position axis. Auto detects labeled exports.")
    args = parser.parse_args()
    as_json = args.as_json
    tr = args.transcript
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):
        parser.error("--duration must be a positive number of seconds")
    if args.hook_seconds is not None and (not math.isfinite(args.hook_seconds) or args.hook_seconds <= 0):
        parser.error("--hook-seconds must be a positive number of seconds")
    try:
        rows, units = load_export(args.csv)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    if len(rows) < 8:
        parser.error("could not read at least 8 data points from that CSV")
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    unit = args.unit
    if unit == "auto":
        if len(units) == 1:
            unit = units.pop()
        elif not units and max(xs) > 100.5:
            unit = "seconds"
        else:
            parser.error("ambiguous position axis: specify --unit seconds or --unit percent")
    pct_axis = unit == "percent"
    if min(xs) < 0 or (pct_axis and max(xs) > 100.5):
        parser.error("position is outside the range for the selected axis unit")
    dur = args.duration
    if pct_axis and not dur and args.hook_seconds is not None:
        parser.error("--hook-seconds on a percent axis requires --duration")
    def at(x): return (x / 100.0 * dur) if (pct_axis and dur) else x
    start = ys[0]
    # HOOK: the first 30 seconds, or the first 10% when the axis is a percentage and we have no duration
    opening_seconds = args.hook_seconds or 30.0
    cutoff = opening_seconds if not pct_axis else (opening_seconds / dur * 100 if dur else 10.0)
    opening = [y for x, y in rows if xs[0] < x <= cutoff]
    hook_leak = round(start - min([start, *opening]), 2) if opening or args.hook_seconds is None else None
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)
    cliffs = [{"from": round(a1, 2), "to": round(b1, 2), "lost": round(d, 2),
               "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None}
              for _, a1, b1, d in drops[:5] if d > 0.8]
    mid = [d for d, x0, _, _ in [(r[0], r[1], r[2], r[3]) for r in drops] if x0 > cutoff]
    slide = sum(mid) / len(mid) if mid else 0
    said = {}
    if tr and os.path.exists(tr):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
        from deadair import load as load_cues
        cues = load_cues(tr)
        for c in cliffs:
            if c["at_seconds"] is None: continue
            t = c["at_seconds"]
            near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
            said[str(c["from"])] = " ".join(near)[:140]
    out = {"points": len(rows), "start": start, "hook_leak": hook_leak,
           "position_unit": unit, "opening_window": {"value": opening_seconds, "unit": "seconds"}
           if not pct_axis or dur else {"value": cutoff, "unit": "percent"},
           "end": ys[-1], "cliffs": cliffs, "slide_per_unit": round(slide, 3), "said": said}
    if as_json: print(json.dumps(out, indent=1)); return
    print(f"\n  {args.csv}   {len(rows)} points   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    if hook_leak is None:
        print("  HOOK LEAK   no samples available inside the requested opening window\n")
    else:
        print(f"  HOOK LEAK   {hook_leak:.1f} percentage points lost across the opening samples\n")
    print("  CLIFFS      the moments people actually left")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        print(f"    -{c['lost']:5.1f}%  at {where:>8}" + (f"   \"{said.get(str(c['from']),'')}\"" if said else ""))
    if not cliffs: print("    none steeper than 0.8% - the loss is all slide, not moments")
    print(f"\n  SLIDE       {slide:.3f}% per unit across the middle")
    print( "              a flat slide is pacing, not content. Cut the middle, do not rewrite it.\n")

if __name__ == "__main__":
    main()
