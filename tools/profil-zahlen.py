"""Counts AI tokens and agent runs per day on this PC and rebuilds the profile charts.

Sources (read only, nothing leaves the PC except the totals in data/zahlen.json):
  - Claude Code session logs: ~/.claude/projects/**/*.jsonl, field message.usage of every
    assistant reply. Each reply is counted once (deduplicated by message id), because
    Claude Code logs one line per content block with the same usage.
  - Paperclip run logs: ~/.paperclip/instances/default/data/run-logs/<company>/<agent>/<run>.ndjson,
    one file per agent run, the day comes from the first timestamp in the file.

Tokens = input + cache write + cache read + output. "Written" = output tokens only.
Days are counted in Europe/Berlin time. No paths, project names or costs are written out.

Run:  python tools/profil-zahlen.py            (writes data/zahlen.json, rebuilds SVGs, commits locally)
      python tools/profil-zahlen.py --no-commit
It never pushes. Pushing stays a manual step.
"""
import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
CLAUDE = HOME / ".claude" / "projects"
RUNS = HOME / ".paperclip" / "instances" / "default" / "data" / "run-logs"


def berlin_day(ts):
    """ISO UTC timestamp -> local date in Berlin (CET/CEST, last Sunday rule)."""
    t = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)
    y = t.year

    def last_sunday(month):
        d = datetime(y, month, 31 if month in (3, 10) else 30, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    start = last_sunday(3).replace(hour=1)
    end = last_sunday(10).replace(hour=1)
    off = 2 if start <= t < end else 1
    return (t + timedelta(hours=off)).date().isoformat()


def family(model):
    m = (model or "").lower()
    for k in ("opus", "sonnet", "haiku", "fable"):
        if k in m:
            return k
    return "other"


def scan_file(path):
    out = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"usage"' not in line or '"assistant"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                msg = o.get("message") or {}
                u = msg.get("usage")
                mid = msg.get("id") or o.get("requestId")
                model = msg.get("model")
                if not u or not mid or model == "<synthetic>" or not o.get("timestamp"):
                    continue
                total = sum(int(u.get(k) or 0) for k in (
                    "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
                if total == 0:
                    continue
                out[mid] = (berlin_day(o["timestamp"]), family(model), total, int(u.get("output_tokens") or 0))
    except OSError:
        pass
    return out


def first_ts(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            line = fh.readline()
        return json.loads(line).get("ts")
    except (OSError, ValueError):
        return None


def collect():
    files = [os.path.join(r, f) for r, _, fs in os.walk(CLAUDE) for f in fs if f.endswith(".jsonl")]
    seen = {}
    with ProcessPoolExecutor() as ex:
        for part in ex.map(scan_file, files, chunksize=8):
            seen.update(part)
    tokens = defaultdict(lambda: defaultdict(int))
    written = defaultdict(int)
    for day, fam, total, out in seen.values():
        tokens[day][fam] += total
        written[day] += out

    runs = defaultdict(int)
    run_files = [p for p in RUNS.glob("*/*/*.ndjson")] if RUNS.exists() else []
    with ProcessPoolExecutor() as ex:
        for ts in ex.map(first_ts, run_files, chunksize=32):
            if ts:
                runs[berlin_day(ts)] += 1

    days = sorted(set(tokens) | set(runs))
    return dict(
        updated=datetime.now().astimezone().isoformat(timespec="minutes"),
        source="Claude Code session logs and Paperclip run logs on Lean's PC",
        replies=len(seen),
        days=[dict(day=d, tokens=dict(tokens[d]), written=written[d], runs=runs[d]) for d in days],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()
    data = collect()
    (REPO / "data").mkdir(exist_ok=True)
    (REPO / "data" / "zahlen.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    tot = sum(sum(d["tokens"].values()) for d in data["days"])
    print(f"{len(data['days'])} days, {data['replies']} replies, {tot / 1e9:.2f} B tokens, "
          f"{sum(d['runs'] for d in data['days'])} runs")
    if not a.no_build:
        build = REPO / "_build"
        py = build / ".venv" / "Scripts" / "python.exe"
        subprocess.run([str(py if py.exists() else sys.executable), str(build / "build.py")], check=True, cwd=build)
    if not a.no_commit:
        subprocess.run(["git", "add", "data/zahlen.json", "assets"], cwd=REPO, check=True)
        r = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=REPO)
        if r.returncode:
            subprocess.run(["git", "commit", "-m", f"Zahlen {data['updated'][:10]}"], cwd=REPO, check=True)
            print("Committed locally. Not pushed.")


if __name__ == "__main__":
    main()
