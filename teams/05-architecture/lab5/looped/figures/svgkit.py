"""What the figures here share: surfaces, palette, fonts and the SVG writer.

Adapted from Team 12's helper (teams/12-quantization/quant_error/figures/svgkit.py), copied in minimal form so that
nothing is imported across teams: the same soft surfaces, Inter for text and JetBrains Mono for numbers (SIL Open Font
License 1.1, see OFL.txt), the same palette (navy, brass, green, red; checked for light and dark surfaces) and the same
type scale. GitHub shows an SVG as an image, which loads no outside font, so each SVG embeds a subset of fonts/*.woff2
holding only the glyphs it uses (the two base subsets are the ones in Team 12's folder, unchanged).

Needs fonttools and brotli (pip install fonttools==4.68.0 brotli==1.2.1); with these versions a rerun reproduces the
SVGs byte for byte.
"""
from __future__ import annotations

import base64, html, io
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE / 'fonts'
W = 880

PAL = {
    'light': dict(bg='#FBFAF7', card='#FFFFFF', line='#E6E1D6', ink='#1C1B19', muted='#6F695F', grid='#EEEAE1',
                  accent='#A08B63', link='#D8D2C6', soft='#F3F0E9',
                  navy='#2E558F', brass='#B8892D', green='#1C9273', red='#A3423E'),
    'dark': dict(bg='#0F1115', card='#15181D', line='#272B33', ink='#ECE8E0', muted='#9A958A', grid='#21252C',
                 accent='#B9A27A', link='#3A3F48', soft='#1B1F25',
                 navy='#6090D8', brass='#B58629', green='#009775', red='#A74541'),
}
SANS_STACK = "'G12 Inter', Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO_STACK = "'G12 Mono', 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, Consolas, monospace"
MONO_CLASSES = {'n', 'nb', 'big', 'ax', 'sl', 'file'}
FONT_FILES = {'G12 Inter': ('Inter-subset.woff2', '400 600'), 'G12 Mono': ('JetBrainsMono-subset.woff2', '400 500')}

_cache: dict = {}


def font_face(family: str, chars: str) -> str:
    """@font-face with a data URI of the base subset cut down to `chars`."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    chars = ''.join(sorted(set(chars) | {' '}))
    if (family, chars) not in _cache:
        base, weights = FONT_FILES[family]
        font = TTFont(FONTS / base, recalcTimestamp=False)
        missing = set(chars) - {chr(c) for c in font.getBestCmap()}
        if missing:
            raise SystemExit(f'{family}: no glyph for {sorted(missing)}')
        o = subset.Options()
        o.name_IDs, o.name_languages, o.notdef_outline = ['*'], ['*'], True      # keep the copyright and licence names
        o.layout_features = ['kern', 'liga', 'calt', 'tnum', 'case']
        s = subset.Subsetter(o)
        s.populate(text=chars)
        s.subset(font)
        b = io.BytesIO()
        font.flavor = 'woff2'
        font.save(b)
        data = base64.b64encode(b.getvalue()).decode()
        _cache[family, chars] = (f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weights};"
                                 f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return _cache[family, chars]


SIZES = {'t': 21, 'st': 12.5, 'cap': 10, 'lab': 12, 'lab2': 12.5, 'n': 11.5, 'nb': 12, 'file': 13, 'sl': 11, 'big': 32, 'ax': 10.5}


def est(s: str, cls: str) -> float:
    """Rough width of a line in px: Inter averages about .5 em a character (.62 em in caps with tracking), the mono font .6 em."""
    c = set(cls.split())
    size = next((SIZES[k] for k in cls.split() if k in SIZES), 12)
    if MONO_CLASSES & c:
        return len(s) * size * .6
    return len(s) * size * (.66 if 'cap' in c else .5)


class Svg:
    def __init__(self, theme: str, h: int):
        self.p, self.h, self.parts = PAL[theme], h, []
        self.chars = {'G12 Inter': '', 'G12 Mono': ''}

    def add(self, s: str):
        self.parts.append(s)

    def text(self, x, y, s, cls='lab', anchor='start', fill=None, extra='', maxw=None):
        """One line of text; `cls` may hold several classes (mono ones switch the embedded font).
        maxw: a width in px the line must fit in (estimated by est(); raises if it does not)."""
        if maxw is not None and est(s, cls) > maxw:
            raise SystemExit(f'text too wide ({est(s, cls):.0f} > {maxw}): {s!r}')
        self.chars['G12 Mono' if MONO_CLASSES & set(cls.split()) else 'G12 Inter'] += s
        f = f' fill="{fill}"' if fill else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{f}{extra}>'
                 f'{html.escape(s, quote=False)}</text>')

    def render(self, title: str, desc: str, extra_css: str = '') -> str:
        p = self.p
        faces = ''.join(font_face(fam, ch) for fam, ch in self.chars.items() if ch)
        css = (faces + f'text{{font-family:{SANS_STACK};fill:{p["ink"]};font-kerning:normal}}'
               f'.t{{font-size:21px;font-weight:600;letter-spacing:-.012em}}'
               f'.st{{font-size:12.5px;fill:{p["muted"]}}}'
               f'.cap{{font-size:10px;font-weight:600;letter-spacing:.14em;fill:{p["muted"]}}}'
               f'.lab{{font-size:12px;fill:{p["muted"]}}}'
               f'.lab2{{font-size:12.5px;font-weight:500}}'
               f'.n{{font-family:{MONO_STACK};font-size:11.5px;font-variant-numeric:tabular-nums}}'
               f'.nb{{font-family:{MONO_STACK};font-size:12px;font-weight:500;font-variant-numeric:tabular-nums}}'
               f'.file{{font-family:{MONO_STACK};font-size:13px;font-weight:500}}'
               f'.sl{{font-family:{MONO_STACK};font-size:11px;fill:{p["muted"]}}}'
               f'.big{{font-family:{MONO_STACK};font-size:32px;font-weight:500;letter-spacing:-.02em}}'
               f'.ax{{font-family:{MONO_STACK};font-size:10.5px;fill:{p["muted"]};font-variant-numeric:tabular-nums}}'
               + extra_css)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}" '
                f'role="img" aria-labelledby="t d"><title id="t">{html.escape(title)}</title>'
                f'<desc id="d">{html.escape(desc)}</desc><style>{css}</style>'
                f'<rect x=".5" y=".5" width="{W - 1}" height="{self.h - 1}" rx="16" fill="{p["bg"]}" stroke="{p["line"]}"/>'
                + ''.join(self.parts) + '</svg>\n')


def header(s: Svg, kicker: str, title: str, sub: str):
    s.text(36, 44, kicker, 'cap')
    s.text(36, 72, title, 't')
    s.text(36, 94, sub, 'st')


def dot(s: Svg, x, y, col, r=5.0, hollow=False):
    """A marker (r >= 4) with a 2px ring in the surface colour; hollow = out of distribution (surface fill, coloured edge)."""
    if hollow:
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{s.p["bg"]}" stroke="{col}" stroke-width="2"/>')
    else:
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke="{s.p["bg"]}" stroke-width="2"/>')
