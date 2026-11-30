"""Penguloni, a pixel penguin, eats my GitHub contribution graph square by square.

Runs in a GitHub Action twice a day (.github/workflows/pinguin.yml) and writes
pinguin-light.svg and pinguin-dark.svg. Only the Python standard library is used.

Contribution data, first source that works:
  1. GraphQL API with GITHUB_TOKEN (in the Action)
  2. the public contributions page github.com/users/<user>/contributions (local test,
     --html takes a saved copy when Python can't verify certificates)
  3. --sample: made-up data, for a quick look without internet

Run:  python tools/pinguin-graph.py --user Penguloni --out dist [--sample]
"""
import argparse
import json
import os
import random
import re
import urllib.request
from datetime import date, timedelta
from pathlib import Path

CELL, GAP = 12, 3
STEP = CELL + GAP
DT = 0.05          # seconds per square
REST = 2.6         # seconds the penguin rests on an empty graph before it all grows back

THEMES = {
    "light": dict(bg="#F2F0EA", line="#E3DACB", empty="#E6E1D6", lv=["#CBD6F5", "#9DA9C8", "#6F7B98", "#56627F"],
                  K="#242521", W="#FBFAF6", A="#E39A72", P="#242521"),
    "dark": dict(bg="#242521", line="#43423C", empty="#2F2F2B", lv=["#3B4358", "#56627F", "#8692B0", "#CBD6F5"],
                 K="#0E0F0D", W="#F2F0EA", A="#E39A72", P="#5A6683"),
}

# P body, W belly and eye, K pupil, A beak and feet. Facing right.
PENGUIN = [
    [
        "....PPPP...",
        "...PPPPPP..",
        "..PPPPWKPP.",
        "..PPPPWWPAA",
        "..PPPWWWAA.",
        ".PPPWWWWWP.",
        "PPPPWWWWWPP",
        ".PPPWWWWWP.",
        "..PPWWWWWP.",
        "..PPPWWWPP.",
        "...PPPPPP..",
        "...AA..AA..",
    ],
    {3: "..PPPPWWPAA", 4: "..PPPWWW.AA", 11: "....AA.AA.."},  # beak open, other foot
]


def fetch_graphql(user, token):
    q = ('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{'
         'contributionDays{date contributionCount contributionLevel}}}}}}')
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "pinguin-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    levels = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], levels[d["contributionLevel"]]) for d in w["contributionDays"]] for w in weeks]


def fetch_public(user, html_file=None):
    if html_file:
        html = Path(html_file).read_text(encoding="utf-8", errors="replace")
    else:
        req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                     headers={"User-Agent": "pinguin-graph"})
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode("utf-8", "replace")
    cells = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        d = re.search(r'data-date="([\d-]+)"', tag)
        lv = re.search(r'data-level="(\d)"', tag)
        if d and lv:
            cells[d.group(1)] = int(lv.group(1))
    if not cells:
        raise ValueError("no cells found")
    return to_weeks(cells)


def sample():
    rnd = random.Random(7)
    end = date.today()
    cells = {}
    for i in range(365):
        d = end - timedelta(days=i)
        busy = 0.25 + 0.6 * (i < 60)
        cells[d.isoformat()] = rnd.choice([1, 2, 2, 3, 4]) if rnd.random() < busy else 0
    return to_weeks(cells)


def to_weeks(cells):
    """Groups dates into columns Sunday..Saturday, like GitHub."""
    days = sorted(cells)
    first = date.fromisoformat(days[0])
    first -= timedelta(days=(first.weekday() + 1) % 7)
    weeks, cur = [], first
    last = date.fromisoformat(days[-1])
    while cur <= last:
        weeks.append([(cur + timedelta(days=k)).isoformat() for k in range(7)])
        cur += timedelta(days=7)
    return [[(d, cells[d]) for d in w if d in cells] for w in weeks]


def sprite_paths(grid, colors):
    runs = {}
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            c = row[x]
            if c == ".":
                x += 1
                continue
            x0 = x
            while x < len(row) and row[x] == c:
                x += 1
            runs.setdefault(c, []).append(f"M{x0} {y}h{x - x0}v1h-{x - x0}z")
    return "".join(f'<path fill="{colors[c]}" d="{"".join(r)}"/>' for c, r in runs.items())


def n(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s or "0"


def draw(weeks, t):
    cols = len(weeks)
    W = 860
    ox = (W - (cols * STEP - GAP)) / 2
    oy = 30
    H = oy + 7 * STEP - GAP + 30

    # serpentine walk: down the first column, up the next one
    path = []
    for c in range(cols):
        rows = range(7) if c % 2 == 0 else range(6, -1, -1)
        for r in rows:
            path.append((c, r))
    walk = len(path) * DT
    T = walk + REST
    when = {cr: i * DT for i, cr in enumerate(path)}

    cells, eaten = [], []
    for c, week in enumerate(weeks):
        for d, lv in week:
            r = (date.fromisoformat(d).weekday() + 1) % 7
            x, y = ox + c * STEP, oy + r * STEP
            cells.append(f'<rect x="{n(x)}" y="{n(y)}" width="{CELL}" height="{CELL}" rx="2.5"/>')
            if lv:
                a = (when[(c, r)] + DT * 0.6) / T
                b = min(a + 0.004, 0.96)
                eaten.append(
                    f'<rect x="{n(x)}" y="{n(y)}" width="{CELL}" height="{CELL}" rx="2.5" fill="{t["lv"][lv - 1]}">'
                    f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{n(a)};{n(b)};.97;1" '
                    f'dur="{n(T)}s" repeatCount="indefinite"/></rect>')

    # penguin: centred on the current square, a little bigger than one square
    px = 2.7
    pw, ph = len(PENGUIN[0][0]) * px, len(PENGUIN[0]) * px
    pts = [f"{n(ox + c * STEP + CELL / 2 - pw / 2)},{n(oy + r * STEP + CELL / 2 - ph / 2 - 3)}" for c, r in path]
    colors = dict(P=t["P"], W=t["W"], K=t["K"], A=t["A"])
    f0 = PENGUIN[0]
    f1 = [PENGUIN[1].get(i, row) for i, row in enumerate(f0)]
    css = ("@keyframes wa{0%{opacity:1}50%,100%{opacity:0}}"
           ".w0{animation:wa .3s steps(1,end) infinite}.w1{opacity:0;animation:wa .3s steps(1,end) -.15s infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    penguin = (f'<g><animateMotion dur="{n(T)}s" repeatCount="indefinite" calcMode="linear" '
               f'keyPoints="0;1;1" keyTimes="0;{n(walk / T)};1" path="M{" L".join(pts)}"/>'
               f'<g transform="scale({px})" shape-rendering="crispEdges">'
               f'<g class="w0">{sprite_paths(f0, colors)}</g><g class="w1">{sprite_paths(f1, colors)}</g></g></g>')
    shadow = ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{n(H)}" viewBox="0 0 {W} {n(H)}" '
            f'role="img" aria-label="A pixel penguin eats my GitHub contribution graph, square by square">'
            f'<title>Penguloni eats my contribution graph</title><style>{css}</style>'
            f'<rect x="1" y="1" width="{W - 2}" height="{n(H - 2)}" rx="20" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
            f'<g fill="{t["empty"]}">{"".join(cells)}</g>{"".join(eaten)}{shadow}{penguin}</svg>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Penguloni")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--html", help="saved copy of the public contributions page")
    a = ap.parse_args()
    if a.sample:
        weeks, src = sample(), "sample"
    elif os.environ.get("GITHUB_TOKEN"):
        weeks, src = fetch_graphql(a.user, os.environ["GITHUB_TOKEN"]), "graphql"
    else:
        weeks, src = fetch_public(a.user, a.html), "public page"
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for mode, t in THEMES.items():
        p = out / f"pinguin-{mode}.svg"
        p.write_text(draw(weeks, t), encoding="utf-8")
        print(f"{p} {p.stat().st_size / 1024:.1f} KB ({src}, {sum(len(w) for w in weeks)} days)")


if __name__ == "__main__":
    main()
