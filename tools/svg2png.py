#!/usr/bin/env python3
"""SVG -> PNG，带透明底。用 PySide6 的 QSvgRenderer，不额外装库。

    python tools/svg2png.py border.svg border.png [--width 664]
"""

from __future__ import annotations

import sys

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: svg2png.py <in.svg> <out.png> [--width N]")
        return 2

    src, dst = argv[1], argv[2]
    width = 332
    if "--width" in argv:
        width = int(argv[argv.index("--width") + 1])

    renderer = QSvgRenderer(src)
    if not renderer.isValid():
        print("invalid SVG")
        return 1

    default = renderer.defaultSize()
    height = round(width * default.height() / default.width()) if default.width() else width
    img = QImage(width, height, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    renderer.render(p)
    p.end()
    img.save(dst)
    print(f"{dst}  {width}x{height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
