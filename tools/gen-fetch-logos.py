#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Make the Edukasaun OS logo for terminal system information tools (1.2.3)
from the official symbol (usr/share/icons/hicolor/scalable/apps/edukasaun-os.svg):

* usr/share/edukasaun-desktop/branding/fastfetch-logo.txt: true-color half
  blocks (▀ ▄ with 24-bit foreground and background colors), two pixels per
  character cell. fastfetch prints the escape codes as they are and does not
  count them in the width of the logo.
* usr/share/edukasaun-desktop/branding/neofetch-logo.txt: whole blocks in the
  two colors of the logo (${c1} blue, ${c2} white); neofetch counts escape
  codes as width, so it only gets its own color placeholders.

Run with a Python that has PyQt5:  python3 tools/gen-fetch-logos.py
"""
import os
import sys
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PyQt5.QtCore import QRect, QSize, Qt                # noqa: E402
from PyQt5.QtGui import QColor, QGuiApplication, QImage, QImageReader   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT/'usr/share/icons/hicolor/scalable/apps/edukasaun-os.svg'
OUT = ROOT/'usr/share/edukasaun-desktop/branding'
COLUMNS = 36            # fastfetch: 36 × 18 cells
NEO_COLUMNS = 32        # neofetch: 32 × 16 cells (one cell is about twice as tall as wide)


def render(width, height):
    """The symbol, drawn large (the SVG image plugin of Qt), cropped to the
    circle and scaled down smoothly."""
    size = 1024 * 8
    reader = QImageReader(str(SVG)); reader.setScaledSize(QSize(size, size))
    big = reader.read()
    if big.isNull():
        raise SystemExit(f'cannot read {SVG}: {reader.errorString()}')
    # The circle (r 500 × 0.844) runs from 90 to 934 of the 1024 picture.
    k = size / 1024
    big = big.copy(QRect(round(90 * k), round(90 * k), round(844 * k), round(844 * k)))
    return big.scaled(width, height, Qt.IgnoreAspectRatio, Qt.SmoothTransformation).convertToFormat(QImage.Format_ARGB32)


def pixel(img, x, y):
    c = QColor.fromRgba(img.pixel(x, y))
    if c.alpha() < 110:
        return None
    return (c.red(), c.green(), c.blue())


def fastfetch_logo():
    img = render(COLUMNS, COLUMNS)
    lines = []
    for row in range(COLUMNS // 2):
        out = ''
        for x in range(COLUMNS):
            top, bottom = pixel(img, x, row * 2), pixel(img, x, row * 2 + 1)
            if top is None and bottom is None:
                out += '\x1b[0m '
            elif bottom is None:
                out += '\x1b[0m\x1b[38;2;%d;%d;%dm▀' % top
            elif top is None:
                out += '\x1b[0m\x1b[38;2;%d;%d;%dm▄' % bottom
            else:
                out += '\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm▀' % (top + bottom)
        lines.append(out.rstrip() + '\x1b[0m')
    # Lines of only spaces at the top and bottom are left out.
    while lines and not lines[0].replace('\x1b[0m', '').strip():
        lines.pop(0)
    while lines and not lines[-1].replace('\x1b[0m', '').strip():
        lines.pop()
    return '\n'.join(lines) + '\n'


def neofetch_logo():
    img = render(NEO_COLUMNS, NEO_COLUMNS)
    lines = []
    for row in range(NEO_COLUMNS // 2):
        out, color = '', ''
        for x in range(NEO_COLUMNS):
            a, b = pixel(img, x, row * 2), pixel(img, x, row * 2 + 1)
            seen = [c for c in (a, b) if c is not None]
            if not seen:
                ch, want = ' ', color
            else:
                light = sum(sum(c) / 3 for c in seen) / len(seen) > 190
                ch, want = '█', ('${c2}' if light else '${c1}')
                if len(seen) == 1:
                    ch = '▀' if a is not None else '▄'
            if want != color and ch != ' ':
                out += want; color = want
            out += ch
        lines.append(out.rstrip())
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return '\n'.join(lines) + '\n'


def main():
    QGuiApplication(sys.argv[:1])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'fastfetch-logo.txt').write_text(fastfetch_logo(), encoding='utf-8')
    (OUT/'neofetch-logo.txt').write_text(neofetch_logo(), encoding='utf-8')
    print('wrote', OUT/'fastfetch-logo.txt', 'and', OUT/'neofetch-logo.txt')


if __name__ == '__main__':
    main()
