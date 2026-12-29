import csv
import statistics as stats
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

vals = defaultdict(list)
out = {}
with open(sys.argv[1] if len(sys.argv) > 1 else "data/2026-12-29.csv", newline="") as f:
    observations = list(csv.reader(f))[1:]
for r, k, v, t in observations:
    if int(r):
        vals[k].append(float(t))
        out[k] = v if v == "42" else "HTTP " + v
rows = sorted((stats.median(a), sorted(a)[18], k, out[k]) for k, a in vals.items())
assert rows and all(len(a) == 20 for a in vals.values())
extra = max(0, len(rows) - 9) * 96
im = Image.new("RGB", (2000, 1480 + extra), "#faf9f5")
d = ImageDraw.Draw(im)
ink = "#23231f"
grey = "#61615c"
rule = "#d8d7cf"
rejected = "#b34433"
correct = "#216857"


def label(x, y, s, z, c=ink, a="lm", font="Arial"):
    path = Path("/System/Library/Fonts/Supplemental") / (font + ".ttf")
    if path.exists():
        f = ImageFont.truetype(str(path), z)
    else:
        f = ImageFont.truetype(
            "LiberationSerif-Regular.ttf"
            if font == "Georgia"
            else "LiberationSans-Regular.ttf",
            z,
        )
    d.text((x, y), s, font=f, fill=c, anchor=a)


label(96, 119, "Time to first number", 93, font="Georgia")
label(
    98,
    220,
    "Sandbox APIs without credentials and local Docker commands, 20 trials each",
    42,
    grey,
)
for x, s, a in [
    (100, "Service or command", "lm"),
    (552, "Result", "lm"),
    (902, "Median latency (ms)", "lm"),
    (1900, "p95 (ms)", "rm"),
]:
    label(x, 341, s, 34, grey, a)
d.line((100, 388, 1900, 388), ink, 2)
table = ""
for i, (med, p, k, o) in enumerate(rows):
    y = 442 + i * 96
    color = rejected if o != "42" else correct
    label(100, y, k, 43)
    result = "42 · Correct" if o == "42" else f"{o[-3:]} · Rejected"
    label(552, y, result, 39, color)
    w = med / rows[-1][0] * 690
    d.rectangle((902, y - 20, 902 + w, y + 20), color)
    label(927 + w, y, f"{med:,.0f}", 38)
    label(1900, y, f"{p:,.0f}", 38, ink, "rm")
    d.line((100, y + 48, 1900, y + 48), rule, 2)
    table += f"| {k} | {o} | {med:,.0f} ms | {p:,.0f} ms |\n"
label(
    100,
    1331 + extra,
    "Cloud APIs rejected the requests. Docker calculated 6 × 7 locally.",
    37,
)
label(
    100,
    1396 + extra,
    "Times include CLI startup and network latency where applicable. No cloud sandbox was started.",
    35,
    grey,
)
im.save("benchmark.png")
print(table)
