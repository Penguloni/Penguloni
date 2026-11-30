"""Pixel mascots for the profile, one per project, drawn from tiny text sprites.

Every sprite is a few frames of characters, one character per pixel. The script merges
pixels of the same colour into paths and flips between frames with CSS steps, so the
SVG stays small and works as an image on GitHub (no JavaScript).

Run:  python tools/maskottchen.py      writes assets/maskottchen-<key>-<light|dark>.svg
The README build uses it too:  from maskottchen import mascot
"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

COLORS = {
    "light": dict(K="#242521", W="#FBFAF6", D="#E3DACB", B="#6F7B98", G="#56627F", E="#CBD6F5",
                  A="#E39A72", S="#4D745F", R="#B4442F", O="#C9B79A"),
    "dark": dict(K="#121310", W="#F2F0EA", D="#E3DACB", B="#6F7B98", G="#56627F", E="#CBD6F5",
                 A="#E39A72", S="#6C9A80", R="#C8573F", O="#B9AC96"),
}

# K outline, W white, D sand, B blue, G dark blue, E ice, A apricot, S sage, R rust, O cardboard shade.
# Frame 0 is the full sprite, later frames only list the rows that change.
SPRITES = {
    # KI-Firma: a small boss robot with a rubber stamp. It stamps the next task.
    "firma": dict(dur=1.6, bob=True, frames=[[
        "........A.......",
        "........K.......",
        "...KKKKKKKKKK...",
        "..KEEEEEEEEEEK..",
        "..KEEKKEEKKEEK..",
        "..KEEKKEEKKEEK..",
        "..KEEEEEEEEEEK..",
        "..KEEEKKKKEEEK..",
        "...KKKKKKKKKK...",
        ".....KBBBBK.....",
        "...KKBBBBBBKKK..",
        "..KBKBBWWBBKRRK.",
        "..KBKBBBBBBKRRK.",
        "..KK.KBBBBK.KK..",
        ".....KK..KK.....",
        "....KKK..KKK....",
    ], {0: "........E.......", 10: "...KKBBBBBBK....", 11: "..KBKBBWWBBKK...",
        12: "..KBKBBBBBBKBK..", 13: "..KK.KBBBBK.KRRK", 14: ".....KK..KK.KRRK"},
        {4: "..KEEEEEEEEEEK..", 5: "..KEKKKEEKKKEK.."}]),
    # Navia: a round speaker with a light ring that breathes and sends out sound.
    "navia": dict(dur=1.8, bob=False, frames=[[
        "..................",
        "......KKKKKK......",
        ".....KEEEEEEK.....",
        "....KKKKKKKKKK....",
        "....KDDDDDDDDK....",
        "...KDDDDDDDDDDK...",
        "...KDDKDDDDKDDK...",
        "...KDDKDDDDKDDK...",
        "...KDDDDDDDDDDK...",
        "...KDDDKKKKDDDK...",
        "...KDDDDDDDDDDK...",
        "...KDDDDDDDDDDK...",
        "....KDDDDDDDDK....",
        ".....KKKKKKKK.....",
        "..................",
    ], {2: ".....KBBBBBBK.....", 6: "...KDDKDDDDKDDK.A.", 7: "...KDDKDDDDKDDK.A."},
        {2: ".....KAAAAAAK.....", 5: "...KDDDDDDDDDDK.A.", 6: "...KDDKDDDDKDDK..A",
         7: "...KDDKDDDDKDDK..A", 8: "...KDDDDDDDDDDK.A.", 9: "...KDDDDKKDDDDK..."}]),
    # Paket Chaos: a parcel that runs off on its own.
    "paket": dict(dur=0.5, bob=True, frames=[[
        "................",
        "..KKKKKKKKKKKK..",
        "..KDDDDRRDDDDK..",
        "..KOOOORROOOOK..",
        "..KDDDDRRDDDDK..",
        "..KDDKDRRDKDDK..",
        "..KDDKDRRDKDDK..",
        "..KDDDDRRDDDDK..",
        "..KDDDKRRKDDDK..",
        "..KDDDDKKDDDDK..",
        "..KDDDDDDDDDDK..",
        "..KKKKKKKKKKKK..",
        "....K......K....",
        "...KK......KK...",
    ], {12: ".....K....K.....", 13: ".....KK...KK...."}]),
    # Lean Builds AI: a phone that films itself. Play button, then a grin, rec light blinks.
    "channels": dict(dur=1.4, bob=True, frames=[[
        "....KKKKKKKK....",
        "...KGGGGGGGGK...",
        "...KGEEEEEEGK...",
        "...KGEEAEEEGK...",
        "...KGEEAAEEGK...",
        "...KGEEAAAEGK...",
        "...KGEEAAEEGK...",
        "...KGEEAEEEGK...",
        "...KGEEEEEEGK...",
        "...KGGGGGRGGK...",
        "....KKKKKKKK....",
        ".....K....K.....",
        "....KK....KK....",
    ], {3: "...KGEEEEEEGK...", 4: "...KGEKEEKEGK...", 5: "...KGEKEEKEGK...",
        6: "...KGEEEEEEGK...", 7: "...KGEKKKKEGK...", 9: "...KGGGGGGGGK..."}]),
    # Repwing: an envelope with wings that never forgets to follow up.
    "repwing": dict(dur=0.6, bob=True, frames=[[
        "K..................K",
        "KK................KK",
        "KEK..............KEK",
        "KEEK............KEEK",
        ".KEEK.KKKKKKKK.KEEK.",
        "..KEEKWWWWWWWWKEEK..",
        "...KKWKWWWWWWKWKK...",
        ".....KWKKWWKKWK.....",
        ".....KWWWKKWWWK.....",
        ".....KWWWWWWWWK.....",
        ".....KKKKKKKKKK.....",
        "....................",
        "....................",
    ], {0: "....................", 1: "....................", 2: "....................",
        3: "....................", 4: ".....KKKKKKKKKK.....", 5: "....KKWWWWWWWWKK....",
        6: "..KKEKWKWWWWWWKWEKK.", 7: ".KEEEKWKKWWKKWKEEEK.", 8: "KEEK.KWWWKKWWWK.KEEK",
        9: "KK...KWWWWWWWWK...KK"}]),
}


def frames_of(key):
    s = SPRITES[key]
    base = s["frames"][0]
    out = [base]
    for over in s["frames"][1:]:
        out.append([over.get(i, row) for i, row in enumerate(base)])
    return out


def size_of(key):
    f = SPRITES[key]["frames"][0]
    return len(f[0]), len(f)


def paths(grid, colors):
    """One path per colour. Horizontal runs become rectangles, in pixel units."""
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


def mascot(key, x, y, px, mode, uid=None, delay=0.0):
    """Returns (css, markup) for the mascot with its top left at x,y and px screen pixels per sprite pixel."""
    uid = uid or key
    s = SPRITES[key]
    colors = COLORS[mode]
    frames = frames_of(key)
    nf, dur = len(frames), s["dur"]
    css, groups = [], []
    if nf > 1:
        p = 100 / nf
        css.append(f"@keyframes mf{uid}{{0%{{opacity:1}}{p:.3f}%,100%{{opacity:0}}}}")
    for i, g in enumerate(frames):
        if nf > 1:
            d = -((nf - i) % nf) * dur / nf + delay
            css.append(f".mf{uid}{i}{{opacity:0;animation:mf{uid} {dur}s steps(1,end) {d:.3f}s infinite}}")
            groups.append(f'<g class="mf{uid}{i}">{paths(g, colors)}</g>')
        else:
            groups.append(paths(g, colors))
    inner = "".join(groups)
    if s["bob"]:
        css.append(f"@keyframes mb{uid}{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-1px)}}}}"
                   f".mb{uid}{{animation:mb{uid} {dur}s steps(2,end) {delay:.3f}s infinite}}")
        inner = f'<g class="mb{uid}">{inner}</g>'
    w, h = size_of(key)
    shadow = (f'<ellipse cx="{x + w * px / 2:.1f}" cy="{y + h * px + px * 0.6:.1f}" rx="{w * px * 0.36:.1f}" '
              f'ry="{px * 0.7:.1f}" fill="{colors["K"]}" opacity=".16"/>')
    markup = f'{shadow}<g transform="translate({x} {y}) scale({px})" shape-rendering="crispEdges">{inner}</g>'
    return "".join(css), markup


def standalone(key, mode, px=12):
    w, h = size_of(key)
    W, H = w * px + 2 * px, h * px + 3 * px
    css, m = mascot(key, px, px, px, mode)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="Pixel mascot: {key}"><style>{css}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{m}</svg>')


def check():
    for key in SPRITES:
        for i, f in enumerate(frames_of(key)):
            widths = {len(r) for r in f}
            if len(widths) > 1:
                raise SystemExit(f"{key} frame {i}: rows have widths {widths}")


def main():
    check()
    out = REPO / "assets"
    out.mkdir(exist_ok=True)
    for key in SPRITES:
        for mode in COLORS:
            p = out / f"maskottchen-{key}-{mode}.svg"
            p.write_text(standalone(key, mode), encoding="utf-8")
            print(f"{p.name:34s} {p.stat().st_size / 1024:5.1f} KB")


if __name__ == "__main__":
    main()
