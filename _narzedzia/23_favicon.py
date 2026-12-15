# -*- coding: utf-8 -*-
"""Favicon portalu (15.12.2026, wariant C): biała ekierka na zaokrąglonym kwadracie w kolorze sieci.
Kolor: z assets/siec.js (kolor.glowny) albo z argumentu, np.  python 23_favicon.py "#0074BE" <katalog_portalu>
Zapisuje do assets/img/: favicon.svg, favicon-32.png, apple-touch-icon.png (180 px, bez przezroczystości — iOS)."""
import os, sys, io
from PIL import Image, ImageDraw

ROOT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) > 1 and sys.argv[1].startswith('#'):
    KOLOR = sys.argv[1]
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import siec
    KOLOR = siec.wczytaj(ROOT)['kolor']['glowny']
OUT = os.path.join(ROOT, 'assets', 'img')
os.makedirs(OUT, exist_ok=True)

SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
       '<rect width="32" height="32" rx="7" fill="%s"/>'
       '<path d="M8 24V8l16 16z" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></svg>\n')
io.open(os.path.join(OUT, 'favicon.svg'), 'w', encoding='utf-8', newline='\n').write(SVG % KOLOR)


def png(size, radius, path):
    s = 16                                   # nadpróbkowanie = gładkie krawędzie
    n = size * s
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=radius * n / 32, fill=KOLOR)
    k = n / 32.0
    pts = [(8 * k, 24 * k), (8 * k, 8 * k), (24 * k, 24 * k)]
    w = int(3 * k)
    d.line(pts + [pts[0]], fill='white', width=w, joint='curve')
    for x, y in pts:                         # zaokrąglone narożniki ekierki
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill='white')
    im.resize((size, size), Image.LANCZOS).save(path)


png(32, 7, os.path.join(OUT, 'favicon-32.png'))
png(180, 0, os.path.join(OUT, 'apple-touch-icon.png'))   # iOS sam zaokrągla rogi
print('Favicon %s -> %s' % (KOLOR, OUT))
