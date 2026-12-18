#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Build "Matadalan Edukasaun OS", the printed handbook of Edukasaun OS.

    python3 docs/matadalan/build-matadalan.py

Formal Tetun first, Portuguese (the other official language) below it. The
chapters of the user guide (docs/manual/content_tet.py and content_pt.py,
which have the same blocks in the same order) are taken as they are; the
other chapters are in book.py and the ch_*.py files of this folder. The
pictures are screenshots of Edukasaun OS 1.2.20 (docs/manual/images and
images/ of this folder). Chromium (Playwright) prints the HTML twice: the
first time to learn on which page each chapter starts, the second time with
those numbers in the table of contents. The cover is printed on its own,
without page number, and put in front (pdfunite).

Output: docs/matadalan/Matadalan-Edukasaun-OS.pdf (A4, for printing).

Chromium writes OpenType-CFF fonts (Debian's fonts-inter) into a PDF as
Type 3 fonts, which some print shops refuse. With fontTools (Debian:
python3-fonttools) the Inter fonts are first converted to TrueType (in
~/.cache/edukasaun-matadalan) and embedded as TrueType; without it the
fonts of the system are used.
"""
import functools, html, importlib.util, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANUAL = ROOT/'docs'/'manual'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MANUAL))
sys.path.insert(0, str(ROOT/'usr'/'lib'/'edukasaun-desktop'))

import book                     # noqa: E402  (after sys.path)
import content_tet as guide_tet  # noqa: E402
import content_pt as guide_pt    # noqa: E402
from tetun import formal         # noqa: E402

ACCENT = '#2f7fd1'
DARK = '#14304d'
PT_COLOR = '#3c5875'

CSS = """
@page { size: A4; margin: 20mm 19mm 22mm 19mm;
        @bottom-center { content: FOOTER_TEXT counter(page); font-family: 'Inter', sans-serif; font-size: 7.4pt;
                         color: #5d7088; vertical-align: middle; } }
@page plain { @bottom-center { content: none; } }
.titlepage, .colophon, section.part { page: plain; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Inter', 'DejaVu Sans', sans-serif; font-size: 10pt; line-height: 1.48; color: #1b2a3a; margin: 0;
       font-feature-settings: 'cv11', 'ss01'; hyphens: auto; }
h1, h2, h3, h4 { font-family: 'Inter Display', 'Inter', sans-serif; color: DARK; line-height: 1.22; }
p { margin: 0 0 3pt 0; text-align: justify; }
b { font-weight: 650; }
.pt { color: PT_COLOR; font-size: 9.1pt; }
p.pt { margin: 0 0 8pt 0; padding-left: 7pt; border-left: 1.6pt solid #cfe0f2; }
.bi { break-inside: avoid-page; }
/* A heading stays with the block after it (Chromium does not always keep break-after: avoid). */
.keep { break-inside: avoid-page; }
ul.head, ol.head { margin-bottom: 0; }
ul.tail, ol.tail { margin-top: 0; }

/* the parts and the chapters */
/* Block layout with the title at the same height on every part page: a fixed-height flex box lost its page
   break in Chromium after a picture that had been pushed to the next page. */
section.part { break-before: page; break-after: page; padding: 34mm 6mm 0 6mm; }
section.part .pn { font-size: 11pt; letter-spacing: 3pt; color: ACCENT; font-weight: 700; }
section.part h1 { font-size: 30pt; margin: 6mm 0 2mm 0; }
section.part .ptitle { font-size: 16pt; color: PT_COLOR; margin-bottom: 10mm; }
section.part ol { list-style: none; padding: 0; margin: 0; border-top: 1pt solid #cfe0f2; }
section.part li { padding: 3.2pt 0; margin: 0; border-bottom: 1pt solid #e3edf7; font-size: 10.5pt; line-height: 1.36; }
section.part li .n { display: inline-block; width: 26pt; color: ACCENT; font-weight: 700; }
section.part li .pt { display: block; margin-left: 26pt; font-size: 9pt; }
section.chapter { break-before: page; }
.chead { margin: 0 0 10pt 0; padding: 0 0 8pt 0; border-bottom: 2.6pt solid ACCENT; break-after: avoid; }
.chead .cn { font-size: 8.6pt; letter-spacing: 2pt; color: ACCENT; font-weight: 700; }
.chead h2 { font-size: 21pt; margin: 4pt 0 1pt 0; }
.chead .ct { font-size: 12.5pt; color: PT_COLOR; }
h3 { font-size: 12.6pt; margin: 15pt 0 5pt 0; break-after: avoid; }
h3 .pt { display: block; font-size: 9.6pt; font-weight: 500; margin-top: 1pt; }
h4 { font-size: 10.8pt; margin: 11pt 0 3pt 0; break-after: avoid; }
h4 .pt { display: block; font-size: 9pt; font-weight: 500; }

ul, ol { margin: 0 0 9pt 0; padding-left: 15pt; }
li { margin: 0 0 4pt 0; }
li > .t { display: block; }
li > .pt { display: block; margin-top: 1pt; }
ol.steps { list-style: none; padding-left: 0; counter-reset: st; }
ol.steps > li { counter-increment: st; position: relative; padding-left: 24pt; margin-bottom: 6pt; break-inside: avoid; }
ol.steps > li::before { content: counter(st); position: absolute; left: 0; top: 0; width: 16pt; height: 16pt; border-radius: 8pt;
                        background: ACCENT; color: #fff; font-weight: 700; font-size: 8.6pt; text-align: center; line-height: 16pt; }

figure { margin: 8pt 0 12pt 0; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; border: 0.8pt solid #c4d3e4; border-radius: 5pt; box-shadow: 0 1.5pt 5pt rgba(20,50,90,0.14); }
figure.half img { max-width: 64%; }
figure.third img { max-width: 46%; }
figure.wide img { max-width: 100%; }
figcaption { font-size: 8.5pt; color: #42566c; margin-top: 4pt; line-height: 1.35; }
figcaption .fn { font-weight: 700; color: DARK; }
figcaption .pt { display: block; font-size: 8.1pt; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 9pt; align-items: start; break-inside: avoid; }
.grid2 figure { margin: 3pt 0 6pt 0; }

.tip, .note, .warn { border-radius: 5pt; padding: 7pt 10pt; margin: 8pt 0 11pt 0; break-inside: avoid; }
.tip { background: #eaf3fc; border-left: 4pt solid ACCENT; }
.note { background: #f1f4f8; border-left: 4pt solid #8a9bb0; }
.warn { background: #fff4e5; border-left: 4pt solid #e8a33d; }
.tip .label, .note .label, .warn .label { display: block; font-size: 8.2pt; letter-spacing: 0.6pt; text-transform: uppercase;
    color: #2f5f93; margin-bottom: 2pt; font-weight: 700; }
.warn .label { color: #9a5b00; }
.tip p, .note p, .warn p { text-align: left; }
.tip p.pt, .note p.pt, .warn p.pt { border-left: 0; padding-left: 0; margin-bottom: 0; }

table { width: 100%; border-collapse: collapse; margin: 6pt 0 12pt 0; font-size: 8.9pt; break-inside: auto; }
th { background: #e2edf8; color: DARK; text-align: left; padding: 4pt 6pt; border-bottom: 1.2pt solid #b5cbe3; vertical-align: bottom; }
th .pt { display: block; font-size: 7.9pt; font-weight: 500; }
td { padding: 3.6pt 6pt; border-bottom: 0.6pt solid #d9e3ee; vertical-align: top; }
td .pt { display: block; font-size: 8.2pt; margin-top: 1pt; }
tr { break-inside: avoid; }
kbd { font-family: 'Inter', sans-serif; font-size: 8.2pt; background: #f4f7fb; border: 0.8pt solid #b8c6d8; border-bottom-width: 1.6pt;
      border-radius: 3pt; padding: 0 3pt; white-space: nowrap; }

/* front matter */
.titlepage { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; break-after: page; padding: 18mm 4mm 0 4mm; }
.titlepage .logo img { height: 18mm; }
.titlepage h1 { font-size: 34pt; margin: 14mm 0 2mm 0; letter-spacing: 0.5pt; }
.titlepage .sub { font-size: 17pt; color: PT_COLOR; }
.titlepage .ver { margin-top: 10mm; font-size: 12pt; color: DARK; }
.titlepage .ver .pt { display: block; font-size: 11pt; }
.titlepage .pub { font-size: 9.5pt; color: #4d6177; line-height: 1.6; }
.colophon { break-after: page; height: 250mm; display: flex; flex-direction: column; justify-content: flex-end; font-size: 8.6pt;
            color: #3c4d60; }
.colophon p { text-align: left; margin-bottom: 4pt; }
.colophon p.pt { border-left: 0; padding-left: 0; margin-bottom: 10pt; }
.frontsec { break-before: page; }
.frontsec h2 { font-size: 20pt; margin: 0 0 2pt 0; }
.frontsec .ct { font-size: 12pt; color: PT_COLOR; margin-bottom: 10pt; padding-bottom: 7pt; border-bottom: 2.6pt solid ACCENT; }

/* table of contents */
.toc { break-before: page; }
.toc h2 { font-size: 20pt; margin: 0 0 2pt 0; }
.toc .ct { font-size: 12pt; color: PT_COLOR; margin-bottom: 8pt; padding-bottom: 7pt; border-bottom: 2.6pt solid ACCENT; }
.toc .tp { margin: 9pt 0 3pt 0; font-weight: 700; color: ACCENT; font-size: 9pt; letter-spacing: 1pt; text-transform: uppercase;
           break-after: avoid; }
.toc .tp .pt { font-weight: 500; letter-spacing: 0; text-transform: none; color: PT_COLOR; }
.toc .tc { display: flex; align-items: baseline; padding: 2.4pt 0; border-bottom: 0.5pt dotted #c3d2e2; break-inside: avoid; }
.toc .tc .n { width: 22pt; flex: none; color: ACCENT; font-weight: 700; }
.toc .tc .t { flex: 1; }
.toc .tc .t .pt { font-size: 8.6pt; margin-left: 6pt; }
.toc .tc .pg { flex: none; width: 26pt; text-align: right; font-weight: 600; color: DARK; }
""".replace('PT_COLOR', PT_COLOR).replace('ACCENT', ACCENT).replace('DARK', DARK)

COVER_CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'Inter', sans-serif; }
.cover { width: 210mm; height: 297mm; position: relative; overflow: hidden;
         background: linear-gradient(165deg, #0f3d6e 0%, #1d63ad 46%, #3b8be0 100%); color: #fff; }
.cover .glow { position: absolute; width: 190mm; height: 190mm; border-radius: 50%; right: -70mm; top: -60mm;
               background: radial-gradient(circle, rgba(255,255,255,0.18), rgba(255,255,255,0) 70%); }
.cover .top { position: absolute; left: 18mm; right: 18mm; top: 20mm; }
.cover .top img { height: 15mm; }
.cover h1 { font-family: 'Inter Display', 'Inter', sans-serif; font-size: 40pt; line-height: 1.05; margin: 16mm 0 3mm 0;
            letter-spacing: 0.5pt; font-weight: 800; }
.cover .sub { font-size: 19pt; color: #d8e9ff; font-weight: 500; }
.cover .tag { margin-top: 6mm; font-size: 11.5pt; color: #eaf3ff; line-height: 1.5; max-width: 150mm; }
.cover .tag .pt { display: block; color: #bcd6f7; font-size: 10.5pt; }
.cover .shot { position: absolute; left: 18mm; right: 18mm; top: 128mm; }
.cover .shot img { width: 100%; border-radius: 9pt; border: 2pt solid rgba(255,255,255,0.7);
                   box-shadow: 0 10pt 30pt rgba(0,20,50,0.45); }
.cover .foot { position: absolute; left: 18mm; right: 18mm; bottom: 16mm; display: flex; justify-content: space-between;
               align-items: flex-end; font-size: 10pt; color: #e4f0ff; }
.cover .foot .v { font-size: 13pt; font-weight: 700; color: #fff; }
.cover .foot .pt { display: block; color: #bcd6f7; font-size: 9.5pt; }
"""


# ------------------------------------------------------------------ fonts
FONT_SOURCE = Path('/usr/share/fonts/opentype/inter')
# (CSS family, weight, file of fonts-inter): the faces the book uses.
FACES = [('Inter', 400, 'Inter-Regular'), ('Inter', 500, 'Inter-Medium'), ('Inter', 600, 'Inter-SemiBold'),
         ('Inter', 700, 'Inter-Bold'), ('Inter', 800, 'Inter-ExtraBold'),
         ('Inter Display', 500, 'InterDisplay-Medium'), ('Inter Display', 600, 'InterDisplay-SemiBold'),
         ('Inter Display', 700, 'InterDisplay-Bold'), ('Inter Display', 800, 'InterDisplay-ExtraBold')]


def _otf_to_ttf(src, dst):
    """The otf2ttf recipe of fontTools: cubic CFF outlines to quadratic
    TrueType ones (error below one unit of 2048 per em)."""
    from fontTools.ttLib import TTFont, newTable
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    font = TTFont(str(src))
    order = font.getGlyphOrder()
    glyphset = font.getGlyphSet()
    glyphs = {}
    for name in glyphset.keys():
        pen = TTGlyphPen(glyphset)
        glyphset[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyphs[name] = pen.glyph()
    font['loca'] = newTable('loca')
    font['glyf'] = glyf = newTable('glyf')
    glyf.glyphOrder = order
    glyf.glyphs = glyphs
    del font['CFF ']
    if 'VORG' in font:
        del font['VORG']
    glyf.compile(font)
    hmtx = font['hmtx']
    for name, g in glyf.glyphs.items():
        if hasattr(g, 'xMin'):
            hmtx[name] = (hmtx[name][0], g.xMin)
    font['maxp'] = maxp = newTable('maxp')
    maxp.tableVersion = 0x00010000
    maxp.maxZones = 1
    for attr in ('maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs', 'maxStackElements',
                 'maxSizeOfInstructions'):
        setattr(maxp, attr, 0)
    maxp.maxComponentElements = max((len(getattr(g, 'components', []) or []) for g in glyf.glyphs.values()), default=0)
    maxp.compile(font)
    post = font['post']
    post.formatType, post.extraNames, post.mapping, post.glyphOrder = 2.0, [], {}, order
    try:
        post.compile(font)
    except OverflowError:
        post.formatType = 3
    font.sfntVersion = '\000\001\000\000'
    tmp = dst.with_suffix('.part')
    font.save(str(tmp))
    tmp.replace(dst)


@functools.lru_cache(maxsize=None)
def font_faces():
    """@font-face rules with TrueType copies of the Inter fonts, or '' (the
    fonts of the system) without fontTools or fonts-inter."""
    if importlib.util.find_spec('fontTools') is None:
        print('fontTools is not installed: the fonts go into the PDF as Type 3 fonts')
        return ''
    cache = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'edukasaun-matadalan'/'fonts'
    rules = []
    for family, weight, name in FACES:
        src = FONT_SOURCE/f'{name}.otf'
        if not src.exists():
            return ''
        dst = cache/f'{name}-{int(src.stat().st_mtime)}.ttf'
        if not dst.exists():
            cache.mkdir(parents=True, exist_ok=True)
            _otf_to_ttf(src, dst)
        rules.append(f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: normal; "
                     f"src: url('{dst.as_uri()}') format('truetype'); }}")
    return '\n'.join(rules) + '\n'


# ------------------------------------------------------------------ text
def css_string(text):
    """A CSS string: "Matadalan … · "."""
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def inline(text):
    """Escape, then [[Key]] becomes keys and **text** bold."""
    t = html.escape(text, quote=False)
    # Ctrl+Shift+S → three keys; a "+" that ends the keys is the plus key (Ctrl++).
    t = re.sub(r'\[\[(.+?)\]\]', lambda m: '+'.join(f'<kbd>{k}</kbd>' for k in re.split(r'\+(?=.)', m.group(1))), t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return t


def pair(tet, pt, tag='p'):
    if pt is None or pt == tet:
        return f'<{tag}>{inline(tet)}</{tag}>'
    return f'<div class="bi"><{tag}>{inline(tet)}</{tag}><{tag} class="pt" lang="pt">{inline(pt)}</{tag}></div>'


def cell(tet, pt):
    if pt is None or pt == tet:
        return inline(tet)
    return f'{inline(tet)}<span class="pt" lang="pt">{inline(pt)}</span>'


def image_path(name):
    for d in (HERE/'images', MANUAL/'images'):
        p = d/f'{name}.jpg'
        if p.exists():
            return p
    raise FileNotFoundError(name)


# ------------------------------------------------------------------ blocks
class Figures:
    def __init__(self):
        self.chapter = 0
        self.n = 0

    def next(self):
        self.n += 1
        return f'{self.chapter}.{self.n}'


PRINT_DPI = 150        # a picture is never printed coarser than this
MAX_HEIGHT_MM = 150    # nor taller than this


def print_width(path):
    """The printed width of a picture in mm: small (narrow, tall) pictures get
    no bigger than PRINT_DPI allows and no taller than MAX_HEIGHT_MM; the
    width of the page (or of half of it) limits the others in the CSS."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
    except Exception:
        return None
    return min(w * 25.4 / PRINT_DPI, MAX_HEIGHT_MM * w / h)


def figure(name, tet, pt, size, figs):
    num = figs.next()
    path = image_path(name)
    width = print_width(path)
    style = f' style="width: {width:.1f}mm"' if width else ''
    cap = (f'<span class="fn">{book.LABELS["figure"][0]} {num}</span> — {inline(tet)}'
           f'<span class="pt" lang="pt"><span class="fn">{book.LABELS["figure"][1]} {num}</span> — {inline(pt)}</span>')
    return (f'<figure class="{size or ""}"><img src="{path.as_uri()}" alt=""{style}>'
            f'<figcaption>{cap}</figcaption></figure>')


def render(b, figs):
    """One block of the handbook: the kinds of book.py (Tetun, Portuguese)."""
    kind = b[0]
    if kind == 'p':
        return pair(b[1], b[2])
    if kind == 'h3':
        return f'<h3>{inline(b[1])}<span class="pt" lang="pt">{inline(b[2])}</span></h3>'
    if kind == 'h4':
        return f'<h4>{inline(b[1])}<span class="pt" lang="pt">{inline(b[2])}</span></h4>'
    if kind in ('ul', 'ol'):
        items = ''.join(f'<li><span class="t">{inline(t)}</span>'
                        + (f'<span class="pt" lang="pt">{inline(p)}</span>' if p != t else '') + '</li>'
                        for t, p in zip(b[1], b[2]))
        return f'<{kind}>{items}</{kind}>'
    if kind == 'steps':
        items = ''.join(f'<li><span class="t">{inline(t)}</span><span class="pt" lang="pt">{inline(p)}</span></li>'
                        for t, p in b[1])
        return f'<ol class="steps">{items}</ol>'
    if kind in ('tip', 'note', 'warn'):
        lt, lp = book.LABELS[kind]
        return (f'<div class="{kind}"><span class="label">{html.escape(lt)} · {html.escape(lp)}</span>'
                f'<p>{inline(b[1])}</p><p class="pt" lang="pt">{inline(b[2])}</p></div>')
    if kind == 'img':
        return figure(b[1], b[2], b[3], b[4] if len(b) > 4 else '', figs)
    if kind == 'img2':
        return '<div class="grid2">' + ''.join(figure(n, t, p, '', figs) for n, t, p in b[1]) + '</div>'
    if kind == 'table':
        head_t, head_p, rows_t, rows_p = b[1], b[2], b[3], b[4]
        th = ''.join(f'<th>{cell(t, p)}</th>' for t, p in zip(head_t, head_p))
        rows = ''.join('<tr>' + ''.join(f'<td>{cell(t, p)}</td>' for t, p in zip(rt, rp)) + '</tr>'
                       for rt, rp in zip(rows_t, rows_p))
        return f'<table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>'
    if kind == 'plaintable':
        th = ''.join(f'<th>{inline(h)}</th>' for h in b[1])
        rows = ''.join('<tr>' + ''.join(f'<td>{inline(x)}</td>' for x in r) + '</tr>' for r in b[2])
        return f'<table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>'
    if kind == 'html':
        return b[1]
    raise ValueError(kind)


def _split_list(b, figs):
    """A list as (its first item, the other items) in HTML, so that a heading
    can stay with the first item and the list still goes on over the page."""
    if b[0] == 'steps':
        head = render((b[0], b[1][:1]), figs).replace('<ol class="steps">', '<ol class="steps head">', 1)
        tail = render((b[0], b[1][1:]), figs).replace('<ol class="steps">',
                                                     '<ol class="steps tail" style="counter-reset: st 1">', 1)
    else:
        tag = b[0]
        head = render((tag, b[1][:1], b[2][:1]), figs).replace(f'<{tag}>', f'<{tag} class="head">', 1)
        tail = render((tag, b[1][1:], b[2][1:]), figs).replace(f'<{tag}>', f'<{tag} class="tail"'
                                                               + (' start="2"' if tag == 'ol' else '') + '>', 1)
    return head, tail


def render_all(blocks, figs):
    """The blocks in order. A heading stays on the page of what follows it:
    the whole block, the first item of a list, or a table of up to six rows
    (a longer table may start under its heading and go on over the page)."""
    out, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if b[0] in ('h3', 'h4') and nxt is not None and nxt[0] not in ('h3', 'h4'):
            if nxt[0] in ('ul', 'ol', 'steps') and len(nxt[1]) > 1:
                head, tail = _split_list(nxt, figs)
                out.append('<div class="keep">' + render(b, figs) + head + '</div>' + tail)
                i += 2
                continue
            rows = nxt[3] if nxt[0] == 'table' else nxt[2] if nxt[0] == 'plaintable' else ()
            if len(rows) <= 6:
                out.append('<div class="keep">' + render(b, figs) + render(nxt, figs) + '</div>')
                i += 2
                continue
        out.append(render(b, figs))
        i += 1
    return out


def guide_blocks(gid, stop=None):
    """The blocks of a chapter of the user guide, Tetun (formal) and Portuguese
    together. Both files have the same blocks in the same order. |stop| keeps
    only that many "What is new in …" lists (the history chapter has them all)."""
    tet = next(s for s in guide_tet.SECTIONS if s[0] == gid)[2]
    pt = next(s for s in guide_pt.SECTIONS if s[0] == gid)[2]
    if stop:
        import content_en
        en = next(s for s in content_en.SECTIONS if s[0] == gid)[2]
        news = [i for i, b in enumerate(en) if b[0] == 'h3' and b[1].startswith('What is new in')]
        if len(news) > stop:
            tet, pt = tet[:news[stop]], pt[:news[stop]]
    out = []
    for a, c in zip(tet, pt):
        kind = a[0]
        assert kind == c[0], (gid, a, c)
        if kind in ('p', 'h3', 'tip', 'note', 'warn'):
            out.append((kind, formal(a[1]), c[1]))
        elif kind in ('ul', 'ol'):
            out.append((kind, [formal(x) for x in a[1]], c[1]))
        elif kind == 'img':
            out.append(('img', a[1], formal(a[2]), c[2]) + tuple(a[3:4]))
        elif kind == 'img2':
            out.append(('img2', [(x[0], formal(x[1]), y[1]) for x, y in zip(a[1], c[1])]))
        elif kind == 'table':
            out.append(('table', [formal(h) for h in a[1]], c[1], [[formal(x) for x in r] for r in a[2]], c[2]))
        else:
            raise ValueError(kind)
    return out


# ------------------------------------------------------------------ the book
def chapters():
    """[(part, [(number, chapter)])] with the chapters numbered through."""
    n = 0
    out = []
    for part in book.PARTS:
        items = []
        for ch in part['chapters']:
            n += 1
            items.append((n, ch))
        out.append((part, items))
    return out


def chapter_blocks(ch):
    """before + the chapter of the user guide (with the blocks of 'insert'
    put right after the picture they name) + blocks + after."""
    blocks = list(ch.get('before', []))
    if ch.get('guide'):
        extra = dict(ch.get('insert', {}))
        for b in guide_blocks(ch['guide'], ch.get('guide_stop')):
            blocks.append(b)
            names = [b[1]] if b[0] == 'img' else [x[0] for x in b[1]] if b[0] == 'img2' else []
            for name in names:
                blocks += extra.pop(name, [])
        if extra:
            raise ValueError(f'{ch["id"]}: no picture {sorted(extra)} in the guide to insert after')
    blocks += list(ch.get('blocks', []))
    blocks += list(ch.get('after', []))
    return blocks


def build_html(pages):
    """The body of the book (without the cover); |pages| maps chapter numbers
    and part numerals to their pages (empty the first time)."""
    out = [f'<!doctype html><html lang="tet"><head><meta charset="utf-8"><title>{html.escape(book.TITLE[0])}</title>'
           f'<style>{font_faces()}{CSS.replace("FOOTER_TEXT", css_string(book.FOOTER + "  ·  "))}</style></head><body>']
    logo = (ROOT/'usr'/'share'/'edukasaun-desktop'/'assets'/'edukasaun-os-wordmark.svg').as_uri()
    # title page and colophon
    out.append(f'<div class="titlepage"><div><div class="logo"><img src="{logo}" alt=""></div>'
               f'<h1>{html.escape(book.TITLE[0])}</h1><div class="sub">{html.escape(book.TITLE[1])}</div>'
               f'<div class="ver">{inline(book.EDITION[0])}<span class="pt">{inline(book.EDITION[1])}</span></div></div>'
               f'<div class="pub">{book.PUBLISHER_HTML}</div></div>')
    out.append('<div class="colophon">' + ''.join(pair(t, p) for t, p in book.COLOPHON) + '</div>')
    # front sections (preface, how to read the book)
    figs = Figures()
    for sec in book.FRONT:
        out.append(f'<section class="frontsec"><h2>{html.escape(sec["title"][0])}</h2>'
                   f'<div class="ct">{html.escape(sec["title"][1])}</div>')
        out.extend(render_all(sec['blocks'], figs))
        out.append('</section>')
    # contents
    out.append(f'<div class="toc"><h2>{html.escape(book.LABELS["contents"][0])}</h2>'
               f'<div class="ct">{html.escape(book.LABELS["contents"][1])}</div>')
    for part, items in chapters():
        pg = pages.get(part['num'], '')
        out.append(f'<div class="tp">{book.LABELS["part"][0]} {part["num"]} · {html.escape(part["title"][0])} '
                   f'<span class="pt">({html.escape(part["title"][1])})</span></div>')
        for n, ch in items:
            out.append(f'<div class="tc"><span class="n">{n}</span><span class="t">{html.escape(ch["title"][0])}'
                       f'<span class="pt">{html.escape(ch["title"][1])}</span></span><span class="pg">{pages.get(n, "")}</span></div>')
        del pg
    out.append('</div>')
    # parts and chapters
    for part, items in chapters():
        out.append(f'<section class="part"><div class="pn">{book.LABELS["part"][0].upper()} {part["num"]} · '
                   f'{book.LABELS["part"][1].upper()} {part["num"]}</div><h1>{html.escape(part["title"][0])}</h1>'
                   f'<div class="ptitle">{html.escape(part["title"][1])}</div><ol>'
                   + ''.join(f'<li><span class="n">{n}</span>{html.escape(ch["title"][0])}'
                             f'<span class="pt">{html.escape(ch["title"][1])}</span></li>' for n, ch in items)
                   + '</ol></section>')
        for n, ch in items:
            figs = Figures(); figs.chapter = n
            out.append(f'<section class="chapter" id="{ch["id"]}"><div class="chead">'
                       f'<div class="cn">{book.LABELS["chapter"][0].upper()} {n} · {book.LABELS["chapter"][1].upper()} {n}</div>'
                       f'<h2>{html.escape(ch["title"][0])}</h2><div class="ct">{html.escape(ch["title"][1])}</div></div>')
            out.extend(render_all(chapter_blocks(ch), figs))
            out.append('</section>')
    out.append('</body></html>')
    return '\n'.join(out)


def build_cover():
    logo = (ROOT/'usr'/'share'/'edukasaun-desktop'/'assets'/'edukasaun-os-wordmark-light.svg').as_uri()
    shot = image_path(book.COVER_IMAGE).as_uri()
    c = book.COVER
    return (f'<!doctype html><html lang="tet"><head><meta charset="utf-8"><title>{html.escape(book.TITLE[0])}</title>'
            f'<style>{font_faces()}{COVER_CSS}</style></head><body><div class="cover"><div class="glow"></div>'
            f'<div class="top"><img src="{logo}" alt=""><h1>{html.escape(book.TITLE[0])}</h1>'
            f'<div class="sub">{html.escape(book.TITLE[1])}</div>'
            f'<div class="tag">{inline(c["tag"][0])}<span class="pt">{inline(c["tag"][1])}</span></div></div>'
            f'<div class="shot"><img src="{shot}" alt=""></div>'
            f'<div class="foot"><div><span class="v">{inline(c["version"][0])}</span><span class="pt">{inline(c["version"][1])}</span></div>'
            f'<div style="text-align:right">{inline(c["base"][0])}<span class="pt">{inline(c["base"][1])}</span></div></div>'
            '</div></body></html>')


def print_pdf(html_text, pdf, cover=False):
    page = HERE/('cover.html' if cover else 'body.html')
    page.write_text(html_text, encoding='utf-8')
    try:
        subprocess.run(['node', str(HERE/'print-book.js'), str(page), str(pdf), 'cover' if cover else 'body'],
                       check=True)
    finally:
        page.unlink()


def find_pages(pdf):
    """{chapter number: page, part numeral: page} from the printed body."""
    info = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True, check=True).stdout
    count = int(re.search(r'Pages:\s+(\d+)', info).group(1))
    found = {}
    ch_re = re.compile(r'%s (\d+) · %s \1' % (book.LABELS['chapter'][0].upper(), book.LABELS['chapter'][1].upper()))
    part_re = re.compile(r'%s ([IVX]+) · %s \1' % (book.LABELS['part'][0].upper(), book.LABELS['part'][1].upper()))
    for i in range(1, count + 1):
        text = subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), '-layout', str(pdf), '-'],
                              capture_output=True, text=True).stdout
        head = '\n'.join(text.strip().splitlines()[:6])
        m = ch_re.search(head)
        if m and int(m.group(1)) not in found:
            found[int(m.group(1))] = i
        m = part_re.search(head)
        if m and m.group(1) not in found:
            found[m.group(1)] = i
    return found


def main():
    out = HERE/'Matadalan-Edukasaun-OS.pdf'
    body = HERE/'body.pdf'
    cover = HERE/'cover.pdf'
    print_pdf(build_html({}), body)
    pages = find_pages(body)
    print_pdf(build_html(pages), body)
    again = find_pages(body)
    if again != pages:
        print('page numbers moved, printing once more')
        print_pdf(build_html(again), body)
    print_pdf(build_cover(), cover, cover=True)
    subprocess.run(['pdfunite', str(cover), str(body), str(out)], check=True)
    body.unlink(); cover.unlink()
    count = re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(out)], capture_output=True, text=True).stdout).group(1)
    print(f'{out.relative_to(ROOT)}: {count} pages')


if __name__ == '__main__':
    main()
