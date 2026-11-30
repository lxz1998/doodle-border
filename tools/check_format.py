#!/usr/bin/env python3
"""Format gate for submissions. Answers only machine-checkable questions:

1. Is this a 332x102 (or 664x204) PNG with a transparent background?
2. Is there ink on all four edges (a border was actually drawn)?
3. Is the centre empty enough to hold content?
4. Does it look like line art (few colours) rather than a photo?
5. Is meta.json complete?

It never judges whether the border looks hand-drawn. That is a human call (JUDGING.md).

    python tools/check_format.py submissions/000-baseline
    python tools/check_format.py submissions/000-baseline/border.png
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

TARGET_SIZES = {(332, 102), (664, 204)}
EDGE_BAND = 14          # how far from the canvas edge counts as "border zone"
EDGE_MIN_INK = 0.02     # at least 2% of the band must be opaque
CENTRE_EMPTY_MIN = 0.85 # centre box must be at least 85% transparent
MAX_UNIQUE_COLOURS = 256

REQUIRED_META_KEYS = (
    "id", "method", "model", "model_claimed", "channel", "tools",
    "reconstructed", "attempts", "self_verdict", "human_verdict",
)
CHANNELS = {"free-web", "paid-web", "api", "relay", "local", "unknown"}
RECONSTRUCTED = {"none", "partial", "code-not-received"}
VERDICTS = {"pending", "pass", "fail"}


def check_png(path: Path) -> int:
    if not path.is_file():
        print(f"file not found: {path}")
        return 2
    try:
        im = Image.open(path)
    except Exception as exc:                       # noqa: BLE001
        print(f"cannot open as image: {exc}")
        return 1

    checks: list[tuple[str, bool, str]] = []
    checks.append(("is PNG", im.format == "PNG", im.format or "?"))
    checks.append(("has alpha", im.mode in ("RGBA", "LA", "PA"), im.mode))
    checks.append(("size 332x102 or 664x204", im.size in TARGET_SIZES, f"{im.size[0]}x{im.size[1]}"))

    im = im.convert("RGBA")
    w, h = im.size
    a = im.getchannel("A")
    px = a.load()
    total = w * h

    transparent = sum(1 for y in range(h) for x in range(w) if px[x, y] == 0)
    checks.append(("background transparent", transparent / total > 0.5,
                   f"{transparent / total:.0%} transparent"))

    edges = {
        "top": [(x, y) for y in range(min(EDGE_BAND, h)) for x in range(w)],
        "bottom": [(x, y) for y in range(max(0, h - EDGE_BAND), h) for x in range(w)],
        "left": [(x, y) for x in range(min(EDGE_BAND, w)) for y in range(h)],
        "right": [(x, y) for x in range(max(0, w - EDGE_BAND), w) for y in range(h)],
    }
    for name, pts in edges.items():
        ink = sum(1 for x, y in pts if px[x, y] > 32) / len(pts)
        checks.append((f"ink on {name} edge", ink >= EDGE_MIN_INK, f"{ink:.1%}"))

    x0, x1 = int(w * 0.12), int(w * 0.88)
    y0, y1 = int(h * 0.18), int(h * 0.82)
    box = [(x, y) for y in range(y0, y1) for x in range(x0, x1)]
    empty = sum(1 for x, y in box if px[x, y] == 0) / len(box)
    checks.append(("centre empty", empty >= CENTRE_EMPTY_MIN, f"{empty:.0%} empty"))

    rgb = im.convert("RGB")
    counted = rgb.getcolors(maxcolors=MAX_UNIQUE_COLOURS + 1)
    rgb_colours = len(counted) if counted else MAX_UNIQUE_COLOURS + 1
    checks.append(("looks like line art", rgb_colours <= MAX_UNIQUE_COLOURS,
                   f"{rgb_colours}{'+' if not counted else ''} unique colours"))

    _report(checks)
    failed = [name for name, ok, _ in checks if not ok]
    hard = {"is PNG", "has alpha", "size 332x102 or 664x204", "background transparent"}
    verdict = "FORMAT OK" if not failed else "FORMAT SUSPECT"
    if hard & set(failed):
        verdict = "FORMAT BROKEN"
    print(verdict)
    return 0 if verdict == "FORMAT OK" else 1


def check_meta(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:                       # noqa: BLE001
        return [f"not valid JSON: {exc}"]
    if not isinstance(data, dict):
        return ["top level is not a JSON object"]
    problems = [f"missing key: {k}" for k in REQUIRED_META_KEYS if k not in data]
    if data.get("channel") not in CHANNELS | {None}:
        problems.append(f"channel must be one of {sorted(CHANNELS)}")
    if data.get("reconstructed") not in RECONSTRUCTED | {None}:
        problems.append(f"reconstructed must be one of {sorted(RECONSTRUCTED)}")
    if data.get("human_verdict") not in VERDICTS | {None}:
        problems.append(f"human_verdict must be one of {sorted(VERDICTS)}")
    if not isinstance(data.get("tools", []), list):
        problems.append("tools must be a list")
    return problems


def report_meta(meta: Path | None) -> None:
    if meta is None or not meta.is_file():
        print("[!!] meta.json".ljust(34) + "not found")
        print("META MISSING")
        return
    problems = check_meta(meta)
    if problems:
        print("[!!] meta.json".ljust(34) + "; ".join(problems))
        print("META INCOMPLETE")
    else:
        print("[ok] meta.json".ljust(34) + "required keys present")
        print("META OK")


def _report(checks: list[tuple[str, bool, str]]) -> None:
    width = max(len(name) for name, _, _ in checks)
    for name, ok, detail in checks:
        print(f"[{'ok' if ok else '!!'}] {name.ljust(width)}  {detail}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_format.py <submission-dir|border.png>")
        return 2

    target = Path(argv[1])
    if target.is_dir():
        meta = target / "meta.json"
        png = target / "border.png"
        if not png.is_file():
            pngs = sorted(target.glob("*.png"))
            pngs = [p for p in pngs if not p.name.startswith("preview")]
            if len(pngs) != 1:
                print(f"no border.png and not exactly one candidate .png in {target}")
                return 2
            png = pngs[0]
    else:
        png = target
        meta = png.parent / "meta.json"

    code = check_png(png)
    report_meta(meta)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
