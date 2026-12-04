# -*- coding: utf-8 -*-
"""Zdjęcia portalu Castorama (26.11.2026): packshoty, aranżacje, zdjęcia dodatkowe i rysunki techniczne dla indeksów z data.js.

Źródło: materiały/CASTORAMA — DLA MAGDY/ (foldery serii; dla serii na kodach marżowych — zdjęcia serii katalogowych:
  Vina = MEDIUM, Luma = ZEFIR, Panel Luma = PANEL DO ZEFIRA, Persena = GRAWELLO, Merida = GRANDO PLUS).
Pomijane: podfoldery robocze („nie”, „nie edytowane”, „surowy materiał”, „materiały robocze”, „SZKIC”) — skrypt wskazuje pliki
  jawnie (tabela SRC), więc nic z nich nie trafia do portalu; infografiki z twierdzeniami („Antibac”, „zalety”, przekroje
  z opisami, odznaka STABILSAFE, „Łatwy, szybki montaż”) — pominięte celowo (EmpCo).

Wynik (wszystko z prefiksem ca-):
  assets/img/ca-*-p*.webp     packshoty 760 px (webp z alfą, gdy źródło ma przezroczyste tło → tb: true)
  assets/img/ca-*-a*.webp     aranżacje 1600 px (webp q80)
  assets/img/ca-*-tex.jpg     zbliżenia struktury 720 px; ca-*-x*.webp zdjęcia dodatkowe 1200 px
  assets/img/rys/ca-*.png|jpg rysunki techniczne (przycięte do treści, maks. 1700 px)
  assets/packshoty.js         IMG → SP.img, p.im dla każdego EAN, SP.extra, scenes/pack/files/mb serii
  assets/rysunki.js           SP.rys = {EAN: {f, w, h, src}}
  assets/img-manifest.json    wpisy ca-* + dotychczasowe wpisy, których pliki nadal istnieją
Zastępstwa (brak zdjęć danego koloru/kształtu) — wypisywane na końcu i w komentarzu packshoty.js.
Uruchom: python -I 31_castorama_zdjecia.py   (po 30_castorama_dane.py; data.js nie jest zmieniany)
"""
import hashlib, json, os, re, sys, unicodedata
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); A = os.path.join(ROOT, 'assets')
OUT = os.path.join(A, 'img'); OUT_R = os.path.join(OUT, 'rys')
MAT = os.path.join(os.path.dirname(ROOT), 'materiały', 'CASTORAMA — DLA MAGDY')
EC = os.path.join(os.path.dirname(ROOT), 'materiały', '01. E-commerce Schedpol 2026.02')   # baza e-commerce Schedpol (27.11.2026)
sys.stdout.reconfigure(encoding='utf-8')
Image.MAX_IMAGE_PIXELS = None


def nfc(s):
    return unicodedata.normalize('NFC', s).casefold()


def lp(p):                                    # długie ścieżki Windows (> 260 znaków)
    p = os.path.abspath(p)
    return '\\\\?\\' + p if os.name == 'nt' and not p.startswith('\\\\?\\') else p


def resolve(base, rel):
    """Ścieżka względna z odpornością na NFC/NFD i wielkość liter; segment '~regex' = dopasowanie wzorcem."""
    cur = base
    for seg in [s for s in rel.split('/') if s]:
        kids = os.listdir(lp(cur))
        if seg.startswith('~'):
            hit = [k for k in kids if re.search(seg[1:], unicodedata.normalize('NFC', k), re.I)]
        else:
            hit = [k for k in kids if nfc(k) == nfc(seg)]
        if not hit:
            raise FileNotFoundError(os.path.join(cur, seg))
        cur = os.path.join(cur, sorted(hit)[0])
    return cur


def pick(d, spec, many=False):
    """spec = (podfolder, regex nazwy pliku); podfolder z '@' = względem MAT, z '#' = względem bazy e-commerce (EC);
    folder d z '#' = w bazie e-commerce. PDF tylko, gdy regex wprost wskazuje 'pdf'. Zwraca ścieżkę (lub listę)."""
    sub, rx = spec
    if sub.startswith('@'):
        base = resolve(MAT, sub[1:])
    elif sub.startswith('#'):
        base = resolve(EC, sub[1:])
    else:
        base = resolve(resolve(EC, d[1:]) if d.startswith('#') else resolve(MAT, d), sub)
    ext = r'(?i)\.(jpe?g|png|pdf)$' if 'pdf' in rx.lower() else r'(?i)\.(jpe?g|png)$'
    files = sorted(f for f in os.listdir(lp(base)) if os.path.isfile(lp(os.path.join(base, f))) and
                   re.search(ext, f) and re.search(rx, unicodedata.normalize('NFC', f), re.I))
    if not files:
        raise FileNotFoundError('%s :: %s' % (base, rx))
    paths = [os.path.join(base, f) for f in files]
    return paths if many else paths[0]


def rel(p):
    return os.path.relpath(p, MAT)


# ---------------------------------------------------------------------------------------------------------------
# Tabela źródeł: (seria, kolor, kształt) → pliki. Kolory: sw = biały gładki, ws = biały kamień, bs = czarny kamień,
# srebrny / black = Orion, '-' = nośniki. Kształty: kw, pr, pol, 5k (+ warianty rozmiarowe).
# pack: [główny, inne ujęcia...]; arr: aranżacje (regex może łapać kilka plików); rys; tex: zbliżenie struktury;
# x: zdjęcia dodatkowe [(podfolder, regex, podpis)].
# ---------------------------------------------------------------------------------------------------------------
L, LB = '1.LENA/Lena NEW BIAŁY GŁADKI', '1.LENA/Lena NEW BLACK STONE'
MB, MW = '2.MINERA/01. Minera Black Stone', '2.MINERA/02. Minera White Stone'
AB, AS, AW = '3.ATLA/Atla Black Stone', '3.ATLA/Atla Smooth White', '3.ATLA/Atla White Stone'
AC = '3.ATLA/Atla Cashmere mat'                       # 26.11.2026 — materiały od użytkownika (bez podfolderu „nie używać”)
AT = '3.ATLA/Atla Cement Stone'                       # 04.12.2026 — Atla cement strukturalny (audyt castorama.pl)
NW = '2. PODJAZDY DO BRODZIKÓW - SMOOTH WHITE'
NB = '1. PODJAZDY DO BRODZIKÓW - BLACK STONE/Easyaccess Black Stone'
MED = {'sw': 'MEDIUM/1. BIAŁY GŁADKI', 'ws': 'MEDIUM/2. BIAŁY KAMIEŃ', 'bs': 'MEDIUM/3. CZARNY KAMIEŃ'}
NOS_PR = 'NOŚNIK/nośnik do wanien prostokątnych/~^1\\.1 '
TILE = 'Zabudowa płytkami — zdjęcie poglądowe'

SRC = {
    # Lena New
    ('lena', 'sw', 'pr'): {'d': L + '/01. Prostokąt', 'pack': [('02. Packshot', r'PNG\.png$')],
                           'arr': [('', r'aranżacja\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    ('lena', 'sw', 'pr70'): {'d': L + '/01. Prostokąt/rozmiar 70x80,70x90/packshot', 'pack': [('', r'packshot1\.png$')],
                             'base': ('lena', 'sw', 'pr')},
    ('lena', 'sw', 'kw'): {'d': L + '/02.01. Kwadrat (dziura do góry)', 'pack': [('02. Packshot', r'PNG\.png$')],
                           'arr': [('', r'aranżacja\.jpg$')], 'rys': ('@' + L + '/rysunki techniczne lena', r'KWADRAT')},
    ('lena', 'sw', 'pol'): {'d': L + '/03. Półokrągły', 'pack': [('02. Packshot', r'PNG\.png$')],
                            'arr': [('', r'^Photorealistic.*\.jpg$')], 'rys': ('@' + L + '/rysunki techniczne lena', r'PÓŁOKR')},
    ('lena', 'sw', '5k'): {'d': L + '/04. Pieciokąt', 'pack': [('02. Packshot', r'PNG\.png$')],
                           'arr': [('', r'^Photorealistic.*\.png$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    # Minera
    ('minera', 'bs', 'kw'): {'d': MB + '/Kwadrat'}, ('minera', 'bs', 'pr'): {'d': MB + '/Prostokąt'},
    ('minera', 'bs', 'pol'): {'d': MB + '/Półokrągły'},
    ('minera', 'ws', 'pr'): {'d': MW + '/01. Prostokąt', 'pack': [('02. Packshot', r'^minera_prostok'), ('', r'^Minera_prostok.*\.png$')]},
    ('minera', 'ws', 'kw'): {'d': MW + '/02. Kwadrat', 'pack': [('02. Packshot', r'^minera_kwadrat_WS'), ('02. Packshot', r'^5905805718271')]},
    ('minera', 'ws', 'pol'): {'d': MW + '/03. Półokrągły', 'pack': [('02. Packshot', r'_2500x2500\.png$'), ('02. Packshot', r'^Minera_półokrągły\.png$')]},
    # Atla
    ('atla', 'bs', 'kw'): {'d': AB + '/01. Kwadrat', 'pack': [('02. Packshoot', r'JPG\.jpg$'), ('02. Packshoot', r'^Atla CS kwadrat\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                           'tex': ('04. zdjęcia dodatkowe', r'struktura')},
    ('atla', 'bs', 'pr'): {'d': AB + '/02. Prostokąt', 'pack': [('02. Packshot', r'^Packshot.*PNG\.png$'), ('02. Packshot', r'prostokątny\.png$')],
                           'arr': [('01. Aranżacja', r'prostokąt\.jpg$'), ('01. Aranżacja', r'#2\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'), 'tex': ('04. zdjęcia dodatkowe', r'struktura')},
    ('atla', 'bs', '5k'): {'d': AB + '/03. Pieciokąt', 'pack': [('02. Packshot', r'PNG\.png$')], 'arr': [('01. Aranżacja', r'\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'\.jpg$'), 'tex': ('04. zdjęcia dodatkowe', r'struktura')},
    ('atla', 'bs', 'pol'): {'d': AB + '/04. Półokrągły', 'pack': [('02. Packshot', r'PNG\.png$')], 'arr': [('01. Aranżacja', r'\.jpg$')],
                            'rys': ('Rysunek techniczny', r'JPG\.jpg$'), 'tex': ('04. zdjęcia dodatkowe', r'tekstura')},
    ('atla', 'sw', 'kw'): {'d': AS + '/01. Kwadrat', 'pack': [('02. Packshot', r'KWADRAT PNG\.png$'), ('02. Packshot', r'#2\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    ('atla', 'sw', 'pr'): {'d': AS + '/02. Prostokąt', 'pack': [('02. Packshot', r'PNG\.png$'), ('02. Packshot', r'prostokąt\.jpg$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    ('atla', 'sw', '5k'): {'d': AS + '/03. Pięciokąt', 'pack': [('02. Packshot', r'PNG\.png$')], 'arr': [('01. Aranżacja', r'\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'\.jpg$')},
    ('atla', 'sw', 'pol'): {'d': AS + '/04. Półokrągły', 'pack': [('02. Packshot', r'PNG\.png$')], 'arr': [('01. Aranżacja', r'gładki\.jpg$')],
                            'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    ('atla', 'ws', 'kw'): {'d': AW + '/01. Kwadrat', 'pack': [('02. Packshot', r'białastruktura.*\.jpg$'), ('02. Packshot', r'PNG #2\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                           'tex': ('04. zdjęcia dodatkowe', r'tekstura')},
    ('atla', 'ws', 'pr'): {'d': AW + '/02. Prostokąt', 'pack': [('02. Packshot', r'^5905805717809'), ('02. Packshot', r'odplyw')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                           'tex': ('04. zdjęcie dodatkowe', r'tekstura')},
    ('atla', 'ws', 'pol'): {'d': AW + '/03. Półokrągły', 'pack': [('02. Packshot', r'zdjęcie dodatkowo\.png$')],
                            'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                            'tex': ('04. zdjęcie dodatkowe', r'struktura')},
    ('atla', 'ws', '5k'): {'d': AW + '/04. Pieciokąt', 'pack': [('02. Packshot', r'pięciokąt_PNG\.png$'), ('02. Packshot', r'PNG #2\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'\.jpg$'),
                           'tex': ('04. zdjęcia dodatkowe', r'struktura')},
    ('atla', 'cm', 'kw'): {'d': AC + '/kwadrat', 'pack': [('', r'KWADRAT PNG kopia\(1\)\.png$')], 'arr': [('', r'aranżacja\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    ('atla', 'cm', 'pr'): {'d': AC + '/prostokąt', 'pack': [('', r'PNG kopia\.png$')], 'arr': [('', r'aranżacja(_2)?\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'\.jpg$')},
    ('atla', 'cm', '5k'): {'d': AC + '/pięciokąt', 'pack': [('', r'PNG kopia\.png$')], 'arr': [('', r'aranżacja1\.jpg$')],
                           'rys': ('03. Rysunek techniczny', r'\.jpg$')},
    ('atla', 'cm', 'pol'): {'d': AC + '/półokrągły', 'pack': [('', r'PNG kopia\.png$')], 'arr': [('', r'arana?żacja\.jpg$')],
                            'rys': ('03. Rysunek techniczny', r'JPG\.jpg$')},
    # Luma (= Zefir), Panel Luma (= panel do Zefira), Merida (= Grando Plus), Persena (= Grawello)
    ('luma', 'sw', 'kw'): {'d': 'ZEFIR/1. kwadrat', 'pack': [('1. packshot', r'kwadrat_PNG\.png$'), ('1. packshot', r'PNG #2\.png$')],
                           'arr': [('2. aranżacja', r'\.jpg$')], 'rys': ('3. rysunek techniczny', r'JPG\.jpg$')},
    ('luma', 'sw', 'pol'): {'d': 'ZEFIR/2. półokrągły', 'pack': [('1. packshot', r'PNG\.png$'), ('1. packshot', r'^Zefir_polokragly_2')],
                            'rys': ('3. rysunek techniczny', r'JPG\.jpg$')},
    ('panel-luma', 'sw', 'pol80'): {'d': 'PANEL DO ZEFIRA/3. 80X80X22,5 R55', 'pack': [('', r'PNG\.png$')]},
    ('panel-luma', 'sw', 'pol90'): {'d': 'PANEL DO ZEFIRA/5. 90X90X22,5 R55', 'pack': [('', r'PNG\.png$')]},
    ('merida', 'sw', 'kw'): {'d': 'GRANDO PLUS', 'pack': [('1. packshot', r'PNG\.png$')], 'arr': [('2. aranżacja', r'\.jpg$')],
                             'rys': ('3. rysunek techniczny', r'JPG\.jpg$')},
    ('persena', 'sw', 'pr'): {'d': 'GRAWELLO/PROSTOKĄT', 'pack': [('2. Packshot', r'PNG #2\.png$'), ('2. Packshot', r'PNG\.png$')],
                              'rys': ('3. Rys techniczny', r'JPG\.jpg$')},
    # Orion
    ('orion', 'srebrny', ''): {'d': 'ORION - ODPŁYWY LINIOWE/1. ORION - SREBRNY', 'pack': [('1. PACKSHOT', r'PNG\.png$')],
                               'arr': [('2. ARANŻACJE', r'\.jpg$')], 'rys': ('3. RYSUNKI TECHNICZNE', r'JPG\.jpg$')},
    ('orion', 'black', ''): {'d': 'ORION - ODPŁYWY LINIOWE/2. ORION - CZARNY', 'pack': [('1. PACKSHOT', r'PNG\.png$')],
                             'arr': [('2. ARANŻACJE', r'\.jpg$')], 'rys': ('3. RYSUNKI TECHNICZNE', r'JPG\.jpg$')},
    # Nośniki
    ('nosnik-br', '-', 'kw'): {'d': 'NOŚNIK/NOŚNIK DLA BRODZIKA', 'pack': [('2. Packshot', r'PNG #2\.png$'), ('2. Packshot', r'PNG\.png$')],
                               'rys': ('3. Rys techniczny', r'JPG\.jpg$'), 'x': [('2. Packshot', r'płytkami\.jpg$', TILE)]},
    ('nosnik-w', '-', 'pr'): {'d': NOS_PR, 'pack': [('2. Packshot', r'20cm_2500x2500px_PNG\.png$')],
                              'arr': [('1. Aranżacja', r'^Aranżacja.*\.jpg$')],
                              'x': [('1. Aranżacja', r'obudowania płytkami\.jpg$', TILE), ('1. Aranżacja', r'obudowy płytkami\.jpg$', TILE)]},
    ('nosnik-w', '-', 'pol'): {'d': 'NOŚNIK/2. NOŚNIK DO WANIEN PÓŁOKRĄGŁYCH GAMA X', 'pack': [('1. Packshot', r'PNG\.png$'), ('1. Packshot', r'PNG #2\.png$')],
                               'rys': ('3. Rys techniczny', r'JPG\.jpg$')},
    # 04.12.2026 (audyt castorama.pl): Atla cement strukturalny — zdjęcia z folderu „Atla Cement Stone” (bez infografik i przekrojów — EmpCo)
    ('atla', 'ct', 'kw'): {'d': AT + '/01. Kwadrat', 'pack': [('02. Packshot', r'kwadrat PNG\.png$'), ('02. Packshot', r'kwadrat PNG #2\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                           'tex': ('04. zdjęcia dodatkowe', r'tekstura')},
    ('atla', 'ct', 'pr'): {'d': AT + '/02. Prostokąt', 'pack': [('02. Packshot', r'prostokąt PNG\.png$')],
                           'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                           'tex': ('04. zdjęcia dodatkowe', r'tekstura')},
    ('atla', 'ct', 'pol'): {'d': AT + '/03. Półokrągły', 'pack': [('02. Packshot', r'PNG\.png$')],
                            'arr': [('01. Aranżacja', r'\.jpg$')], 'rys': ('03. Rysunek techniczny', r'JPG\.jpg$'),
                            'tex': ('04. zdjęcia dodatkowe', r'tekstura')},
    # 04.12.2026: najazdy do brodzików MAND (biały gładki = Smooth White, czarny strukturalny = Black Stone); pliki z „NIE”/„nie używać” pominięte
    ('najazd', 'sw', '104'): {'d': NW, 'pack': [('2. Packshot', r'104x26x3_Smooth_White.*PNG #3\.png$')],
                              'arr': [('1. Aranżacja/długi bok/wyższa jakość', r'^aranżacja.*\.jpg$')],
                              'rys': ('3. rys. tech', r'JPG\.jpg$')},
    ('najazd', 'sw', '78'): {'d': NW, 'pack': [('2. Packshot', r'76x26x3_Smooth_White.*PNG #3\.png$')],
                             'arr': [('1. Aranżacja/Bok krótki/wyższa jakość', r'^aranżacja.*\.jpg$')],
                             'rys': ('3. rys. tech', r'JPG\.jpg$')},
    ('najazd', 'bs', '104'): {'d': NB, 'pack': [('2. Packshot', r'JPG\.jpg$')],
                              'arr': [('1. Aranżacja/Długi bok', r'^Aranżacja.*\.jpg$')], 'rys': ('3. rys. tech', r'JPG\.jpg$')},
    ('najazd', 'bs', '78'): {'d': NB, 'pack': [('2. Packshot', r'JPG\.jpg$')],
                             'arr': [('1. Aranżacja/Krótki bok', r'^Aranżacja.*\.jpg$')], 'rys': ('3. rys. tech', r'JPG\.jpg$')},
}
for sh, sd in (('pr', '01. Prostokąt'), ('kw', '02. Kwadrat'), ('pol', '03. Półokrągły'), ('5k', '04. Pieciokąt')):   # Lena New czarny kamień
    SRC[('lena', 'bs', sh)] = {'d': LB + '/' + sd, 'pack': [('02. Packshot', r'png\.png$')], 'arr': [('', r'aranżacja.*\.jpg$')],
                               'rys': ('03. Rysunek techniczny', r'\.jpg$'), 'tex': ('04. zdjęcia dodatkowe', r'tekstura')}
for sh in ('kw', 'pr', 'pol'):                         # Minera — wspólne wzorce
    for col in ('bs', 'ws'):
        e = SRC[('minera', col, sh)]
        e.setdefault('pack', [('02. Packshot', r'PNG\.png$')])
        e['arr'] = [('01. Aranżacja', r'\.jpg$')]
        e['rys'] = ('03. Rysunek techniczny', r'^Rysunek.*JPG\.jpg$')
        e['tex'] = ('~^4\\.', r'struktura' if col == 'bs' else r'tekstura')
for col, d in MED.items():                             # Vina (= Medium)
    for sh, sd in (('kw', '1. KWADRAT'), ('pr', '2. PROSTOKĄT'), ('pol', '3. PÓŁOKRĄGŁY')):
        e = {'d': d + '/' + sd, 'pack': [('1. PACKSHOT', r'PNG\.png$'), ('1. PACKSHOT', r'PNG #2\.png$')],
             'arr': [('2. ARANŻACJA', r'#\d\.jpg$')], 'rys': ('4. RYSUNEK TECHNICZNY', r'JPG\.jpg$')}
        if col != 'sw':
            e['tex'] = ('3. ZDJECIE DODATKOWE', r'tekstura')
        SRC[('vina', col, sh)] = e

for (fam, col, sh) in [k for k in list(SRC) if k[1] == 'ws' and k[0] in ('atla', 'minera')]:   # cement tylko Minera (Atla cement poza ofertą)
    w = SRC[(fam, col, sh)]
    for c2 in (('cs', 'ct') if fam == 'minera' else ('cs',)):
        SRC[(fam, c2, sh)] = {'d': w['d'], 'pack': w['pack'][:1], 'tone': c2, 'rys': w.get('rys')} if w.get('rys') else \
            {'d': w['d'], 'pack': w['pack'][:1], 'tone': c2}

# 27.11.2026 — baza e-commerce Schedpol (decyzja użytkownika: Minera = Etrusco, Minera Plus = Solido, Merida = Grando Plus,
# Persena = Grawello, Lena New = Competia New). Packshoty Etrusco/Solido mają w kadrze syfon — Minera/Minera Plus nie mają go
# w komplecie, więc syfon (osobny obiekt obok brodzika) jest wycinany ('nosyf'); grzybek odpływu na brodziku zostaje.
# Bez aranżacji z bazy e-commerce Schedpol (decyzja użytkownika 27.11.2026) — tylko packshoty i rysunki.
# Minera cementowy kamień i Atla kaszmirowy kamień — nadal cyfrowo (brak zdjęć tych kolorów także w bazie e-commerce).
EK, EZ = '#01. Brodziki kompozytowe Stabilsound Plus', '#02. Brodziki zintegrowane Stabilsound Plus'
for sh, n1, n2 in (('kw', 'kwadrat', 'kwadrat'), ('pr', 'prostokat', 'prostokatny'), ('pol', 'polokragly', 'półokrągły')):
    SRC[('minera', 'sw', sh)] = {'d': EK + '/02. Etrusco', 'pack': [('', r'^Etrusco_%s_900px\.jpg$' % n1)], 'nosyf': 1}
    SRC[('minera', 'cs', sh)] = {'d': EK + '/02. Etrusco Cashmere stone',
                                 'pack': [('', r'^Etrusco_Cashmere_Stone_%s_900px(_PNG)?\.png$' % n2)], 'nosyf': 1}
SRC[('minera-plus', 'sw', 'kw')] = {'d': EZ + '/00. Solido', 'pack': [('', r'^Solido_kwadrat_1000px\.jpg$')], 'nosyf': 1, 'rys': ('rys tech', r'^Solido kwadratowy.*\.jpg$')}
SRC[('minera-plus', 'sw', 'pr')] = {'d': EZ + '/00. Solido', 'pack': [('', r'^Solido_prostokat_1000px\.jpg$')], 'nosyf': 1, 'rys': ('rys tech', r'^Solido prostokatny.*\.jpg$')}
SRC[('merida', 'sw', 'pol')] = {'d': EZ + '/04. Grando Plus', 'pack': [('', r'^GrandoPlus_półokrągły_900px\.jpg$')],
                                'rys': ('rys tech', r'półokrągłe.*\.jpg$')}
SRC[('persena', 'sw', 'kw')] = {'d': EZ + '/05. Grawello', 'pack': [('', r'^Grawello_kwadratowy_900px\.jpg$')],
                                'rys': ('rys tech', r'kwadratowe.*\.pdf$')}
SRC[('persena', 'sw', 'pol')] = {'d': EZ + '/05. Grawello', 'pack': [('', r'^Grawello_półokrągły_900px\.jpg$')],
                                 'rys': ('rys tech', r'półokrągłe.*\.pdf$')}
for sh, n in (('kw', r'kwadratowe 2021'), ('pr', r'prostokatne 2021'), ('pol', r'polokragle 2021'), ('5k', r'pieciokatne 2021')):
    SRC[('lena', 'bs', sh)]['rys'] = ('#' + EZ[1:] + '/02. Competia New Black Stone/rys tech', n + r'\.jpg$')

# Rysunki zależne od rozmiaru (nazwy plików nie mają wymiaru — przypisanie ręczne wg treści rysunku)
RYS_SIZE = {
    # Minera półokrągły: rysunek serii pokazuje tylko 100×100; dla 80/90 — rysunek z folderu Minera (plik „Minera_polokragly_2021”, wymiary 800 (900))
    ('minera', 'pol'): lambda p: ('@2.MINERA', r'^5905805718523_rys') if p['a'] == 100 else ('@' + MW + '/03. Półokrągły/03. Rysunek techniczny', r'^Minera_polokragly.*\.jpg$'),
}
# Atla prostokąt: rysunek „SMOOTH” obejmuje 70×… i …×140 — używany dla białego gładkiego (i kaszmiru mat)

FAM = {'Atla': 'atla', 'Lena New': 'lena', 'Minera': 'minera', 'Minera Plus': 'minera-plus', 'Vina': 'vina', 'Merida': 'merida',
       'Persena': 'persena', 'Luma': 'luma', 'Panel Luma': 'panel-luma', 'Orion': 'orion',
       'Nośnik do brodzika': 'nosnik-br', 'Nośnik do wanien': 'nosnik-w', 'Najazd do brodzików': 'najazd'}
# 04.12.2026: nazwy kolorów jak na castorama.pl („strukturalny” zamiast „kamień”)
COL = {'biały gładki': 'sw', 'biały strukturalny': 'ws', 'czarny strukturalny': 'bs', 'kaszmirowy mat': 'cm', 'kaszmirowy strukturalny': 'cs',
       'cement strukturalny': 'ct', 'srebrny': 'srebrny', 'czarny': 'black', 'do zabudowy płytkami': '-'}
SHP = {'kwadratowy': 'kw', 'prostokątny': 'pr', 'półokrągły': 'pol', 'pięciokątny': '5k', '': ''}
COL_PL = {'sw': 'biały gładki', 'ws': 'biały strukturalny', 'bs': 'czarny strukturalny', 'cm': 'kaszmirowy mat', 'cs': 'kaszmirowy strukturalny',
          'ct': 'cement strukturalny'}
SHP_PL = {'kw': 'kwadratowy', 'pr': 'prostokątny', 'pol': 'półokrągły', '5k': 'pięciokątny'}


def product_key(p):
    """→ (klucz SRC packshotu, klucz SRC rysunku lub None, uwaga o zastępstwie lub '')."""
    fam, col, sh = FAM[p['fam']], COL[p['c']], SHP[p['shape']]
    note = []
    if fam == 'lena' and col == 'sw' and sh == 'pr' and p['a'] == 70 and p['b'] in (80, 90):
        sh = 'pr70'
    if fam == 'panel-luma':
        sh = 'pol%d' % p['a']
    if fam == 'najazd':
        sh = str(p['a'])
    if fam == 'nosnik-w':
        sh = {'1.001': 'pr', '1.083': 'pol', '1.002': 'pr'}[p['sup']]
        if p['sup'] == '1.002':
            note.append('elementy przedłużające bez własnego zdjęcia — packshot nośnika prostokątnego (z przedłużką)')
    k = (fam, col, sh)
    if SRC.get(k, {}).get('tone') in ('cs', 'ct'):        # tylko gdy kolor powstaje cyfrowo (brak zdjęć tego koloru)
        note.append('Kolor odwzorowany cyfrowo na podstawie zdjęcia wersji biały strukturalny')
    if k not in SRC:                                    # inny kolor, ten sam kształt
        for c2 in ('ws', 'sw', 'bs'):
            if (fam, c2, sh) in SRC:
                note.append('kolor %s → zdjęcie %s' % (p['c'], COL_PL[c2])); k = (fam, c2, sh); break
    if k not in SRC:                                    # inny kształt (ostatnia deska ratunku)
        for k2 in SRC:
            if k2[0] == fam:
                note.append('kształt %s → zdjęcie %s (brak zdjęć tego kształtu)' % (p['shape'], SHP_PL.get(k2[2], k2[2]))); k = k2; break
    # rysunek: ta sama seria i kształt (kolor może się różnić — geometria wspólna); bez zastępstw kształtu i serii
    rk = None
    if True:
        for cand in [(k[0], k[1], k[2]), (k[0], COL[p['c']], sh)] + [(k[0], c2, sh) for c2 in ('sw', 'ws', 'bs')]:
            e = SRC.get(cand)
            if e and (e.get('rys') or (e.get('base') and SRC[e['base']].get('rys'))) and cand[2] == sh:
                rk = cand; break
        if FAM[p['fam']] == 'nosnik-w' and p['sup'] != '1.083':
            rk = None
    return k, rk, '; '.join(note)


# ---------------------------------------------------------------------------------------------------------------
def load_sp():
    s = open(os.path.join(A, 'data.js'), encoding='utf-8').read()
    m = re.search(r'window\.SP = ', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def md5(p):
    return hashlib.md5(open(lp(p), 'rb').read()).hexdigest()


IMG, MAN, MADE, BYHASH, SRCSZ = {}, {}, set(), {}, {}


def reg(key, f, w, h, tb, k, src, kind, alpha, orig):
    IMG[key] = {'f': f, 'w': w, 'h': h, 'tb': tb, 'k': k, 'src': rel(src)}
    MAN[key] = {'file': f, 'w': w, 'h': h, 'kind': kind, 'alpha': alpha, 'src': rel(src), 'base': 'ca', 'orig': list(orig), 'tb': tb}
    MADE.add(f); SRCSZ[key] = os.path.getsize(lp(src))


# Tonowanie packshotów (26.11.2026, uwagi użytkownika): jednolity odcień białego kamienia oraz kolory bez własnych zdjęć
# (kaszmirowy / cementowy kamień) odwzorowane cyfrowo z packshotu białego kamienia — luminancja (faktura, cienie) zostaje,
# zmienia się tylko barwa i średnia jasność produktu. Tło/przezroczystość bez zmian.
TONE = {'ws': (226, 225, 221), 'cs': (217, 211, 199), 'ct': (168, 167, 162)}   # cs = średnia z packshotów Atla kaszmir mat


def tone(im, rgb):
    from PIL import ImageChops, ImageStat
    im = im.convert('RGBA'); a = im.getchannel('A')
    L = im.convert('L')
    mask = a.point(lambda v: 255 if v > 8 else 0)
    if a.getextrema()[0] >= 250:                        # bez przezroczystości: produkt = piksele ciemniejsze od białego tła
        mask = ImageChops.multiply(mask, L.point(lambda v: 255 if v < 246 else 0))
    m = ImageStat.Stat(L, mask).mean[0] or 1
    ch = [L.point(lambda v, c=c: min(255, int(v * c / m))) for c in rgb]
    col = Image.merge('RGB', ch)
    out = Image.composite(col, im.convert('RGB'), mask)
    out = out.convert('RGBA'); out.putalpha(a)
    return out


def only_main(im):
    """Zostawia na packshocie tylko największy spójny obiekt (brodzik); inne obiekty (syfon obok) → tło."""
    from collections import deque
    from PIL import ImageFilter
    im = im.convert('RGBA'); a = im.getchannel('A'); tb = a.getextrema()[0] < 250
    m = a.point(lambda v: 255 if v > 8 else 0) if tb else ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 10 else 0)
    s = 4; w, h = m.width // s, m.height // s
    sm = m.resize((w, h), Image.NEAREST).filter(ImageFilter.MaxFilter(3)); px = sm.load()
    lab = [[0] * w for _ in range(h)]; sizes = {}; n = 0
    for y in range(h):
        for x in range(w):
            if px[x, y] and not lab[y][x]:
                n += 1; q = deque([(x, y)]); lab[y][x] = n; c = 0
                while q:
                    cx, cy = q.popleft(); c += 1
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and px[nx, ny] and not lab[ny][nx]:
                            lab[ny][nx] = n; q.append((nx, ny))
                sizes[n] = c
    if len(sizes) < 2:
        return im, False
    keep = max(sizes, key=sizes.get)
    rm = Image.new('L', (w, h), 0); rp = rm.load()
    for y in range(h):
        for x in range(w):
            if lab[y][x] and lab[y][x] != keep:
                rp[x, y] = 255
    rm = rm.resize(m.size, Image.NEAREST).filter(ImageFilter.MaxFilter(9))
    if tb:
        a2 = a.copy(); a2.paste(0, mask=rm); im.putalpha(a2)
    else:
        im.paste((255, 255, 255, 255), mask=rm)
    return im, True


def conv(src, key, mode, tn=None, nosyf=False):
    """mode: pack | arr | tex | x. Ten sam plik źródłowy (po treści) → ten sam klucz."""
    h = md5(src) + mode + (tn or '') + ('-ns' if nosyf else '')
    if h in BYHASH:
        return BYHASH[h]
    im = Image.open(lp(src)); orig = im.size
    if mode == 'pack':
        im = im.convert('RGBA')
        if nosyf:
            im, cut = only_main(im)
            if not cut: print('  UWAGA: nie wycięto syfonu (stykający się obiekt?)', key)
        a = im.getchannel('A'); tb = a.getextrema()[0] < 250
        box = a.point(lambda v: 255 if v > 8 else 0).getbbox() if tb else \
            ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 12 else 0).getbbox()
        if box:
            pad = 0 if tb else int(max(im.size) * 0.03)
            im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
        im.thumbnail((760, 760), Image.LANCZOS)
        if tn:
            im = tone(im, TONE[tn])
        if not tb:
            im = im.convert('RGB')
        f = key + '.webp'; im.save(os.path.join(OUT, f), 'WEBP', quality=86, method=6)
        reg(key, f, im.width, im.height, tb, 'pack', src, 'pack', tb, orig)
    else:
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
        im = im.convert('RGB')
        mx = {'arr': 1600, 'tex': 720, 'x': 1200}[mode]
        im.thumbnail((mx, mx), Image.LANCZOS)
        if mode == 'tex':
            f = key + '.jpg'; im.save(os.path.join(OUT, f), 'JPEG', quality=84, optimize=True, progressive=True)
        else:
            f = key + '.webp'; im.save(os.path.join(OUT, f), 'WEBP', quality=80, method=6)
        k = {'arr': 'sq' if abs(im.width - im.height) < 8 else 'hero', 'tex': 'tex', 'x': 'extra'}[mode]
        reg(key, f, im.width, im.height, False, k, src, {'arr': 'scene', 'tex': 'tex', 'x': 'extra'}[mode], False, orig)
    BYHASH[h] = key
    return key


RYS, RYS_BY, RYS_KEY = {}, {}, {}


def conv_rys(src, key):
    h = md5(src)
    if h in RYS_BY:
        return RYS_BY[h]
    assert key not in RYS_KEY, 'ten sam klucz rysunku dla różnych plików: ' + key
    RYS_KEY[key] = h
    if src.lower().endswith('.pdf'):                  # rysunek tylko w PDF (np. Grawello) → render strony 1, 200 dpi
        import fitz
        pix = fitz.open(lp(src))[0].get_pixmap(dpi=200)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    else:
        im = Image.open(lp(src))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    diff = ImageOps.invert(ImageOps.grayscale(im))
    box = diff.point(lambda v: 255 if v > 18 else 0).getbbox()
    if box:
        pad = int(max(im.size) * 0.015)
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    im.thumbnail((1700, 1700), Image.LANCZOS)
    if src.lower().endswith(('.png', '.pdf')):
        f = key + '.png'; im.save(os.path.join(OUT_R, f), 'PNG', optimize=True)
    else:
        f = key + '.jpg'; im.save(os.path.join(OUT_R, f), 'JPEG', quality=88, optimize=True, progressive=True)
    MADE.add('rys/' + f)
    RYS_BY[h] = {'f': f, 'w': im.width, 'h': im.height, 'src': rel(src)}
    return RYS_BY[h]


def entry(k):
    e = dict(SRC[k])
    if e.get('base'):
        b = SRC[e['base']]
        for f in ('arr', 'rys', 'tex', 'x'):
            if f not in e and f in b:
                e[f] = b[f]; e.setdefault('_d_' + f, b['d'])
    return e


def kname(k):
    return 'ca-' + '-'.join(x for x in k if x and x != '-')


def main():
    os.makedirs(OUT_R, exist_ok=True)
    SP = load_sp()
    prods = SP['products']
    IM, EX, RY, NOTES, MISS = {}, {}, {}, {}, []
    SCN = {}                                            # klucz SRC → lista kluczy aranżacji
    TEX, XK = {}, {}
    for k in SRC:                                       # konwersja wszystkich źródeł (raz)
        e = entry(k); nm = kname(k)
        packs = []
        tn = e.get('tone') or ('ws' if k[1] == 'ws' else None)   # biały kamień: jednolity odcień wszystkich packshotów
        for i, spec in enumerate(e.get('pack', [])):
            packs.append(conv(pick(e['d'], spec), nm + '-p' + ('' if i == 0 else str(i + 1)), 'pack', tn, e.get('nosyf')))
        e['_packs'] = packs
        if 'arr' in e and '_d_arr' not in e:
            ks, n = [], 0
            for spec in e['arr']:
                for f in pick(e['d'], spec, many=True):
                    n += 1; ks.append(conv(f, nm + '-a' + str(n), 'arr'))
            SCN[k] = list(dict.fromkeys(ks))
        if 'tex' in e and '_d_tex' not in e:
            TEX[k] = conv(pick(e['d'], e['tex']), kname(k) + '-tex', 'tex')
        if 'x' in e and '_d_x' not in e:
            XK[k] = [(conv(pick(e['d'], (s, r)), nm + '-x' + str(i + 1), 'x'), cap) for i, (s, r, cap) in enumerate(e['x'])]
        SRC[k]['_packs'] = packs
    for p in prods:
        k, rk, note = product_key(p)
        e = SRC[k]
        IM[p['ref']] = e['_packs'][0]
        ex = [{'k': x, 'kind': 'pack', 'cap': 'Packshot — inne ujęcie'} for x in e['_packs'][1:]]
        base = e.get('base') or k
        if base in TEX or k in TEX:
            ex.append({'k': TEX.get(k) or TEX[base], 'kind': 'extra', 'cap': 'Struktura powierzchni — zbliżenie'})
        for x, cap in XK.get(k, []) + (XK.get(base, []) if base != k else []):
            ex.append({'k': x, 'kind': 'extra', 'cap': cap})
        seen = set(); ex = [x for x in ex if not (x['k'] in seen or seen.add(x['k']))]
        if ex:
            EX[p['ref']] = ex
        if note:
            NOTES[p['ref']] = note
        # rysunek
        sh = SHP[p['shape']]; fam = k[0]
        spec = None
        if rk:
            if (fam, sh) in RYS_SIZE:
                spec = RYS_SIZE[(fam, sh)](p); d0 = ''
            else:
                er = entry(rk); spec = er['rys']; d0 = er.get('_d_rys', er['d'])
            if fam == 'atla' and sh == 'pr':           # rysunek „SMOOTH” (70… i …140) dla białego gładkiego i kaszmiru mat
                er = entry(('atla', 'sw', 'pr')) if p['c'] in ('biały gładki', 'kaszmirowy mat') else entry(('atla', COL[p['c']], 'pr'))
                spec, d0 = er['rys'], er['d']
            src = pick(d0, spec)
            ckey = 'ca-%s-%s' % (fam, '-'.join(x for x in (rk[1], sh) if x and x != '-'))
            if (fam, sh) in RYS_SIZE:
                ckey += '-%d' % p['a']
            RY[p['ref']] = dict(conv_rys(src, ckey))
        else:
            MISS.append(p['ref'])
    # serie: aranżacje (kolejność: kształty pr, kw, pol, 5k; kolory sw, ws, bs), packshot serii, liczniki plików
    order_sh = {'pr': 0, 'pr70': 0, 'kw': 1, 'pol': 2, 'pol80': 2, 'pol90': 2, '5k': 3, '': 0}
    order_c = {'sw': 0, 'ws': 1, 'bs': 2, 'cm': 3, 'cs': 4, 'ct': 5, 'srebrny': 0, 'black': 1, '-': 0}
    SER = {}
    PACK = {'Atla': 'ca-atla-sw-pr-p', 'Lena New': 'ca-lena-sw-pr-p', 'Minera': 'ca-minera-ws-pr-p', 'Minera Plus': 'ca-minera-plus-sw-kw-p',
            'Vina': 'ca-vina-sw-pr-p', 'Merida': 'ca-merida-sw-kw-p', 'Persena': 'ca-persena-sw-pr-p', 'Luma': 'ca-luma-sw-kw-p',
            'Panel Luma': 'ca-panel-luma-sw-pol90-p', 'Orion': 'ca-orion-srebrny-p', 'Nośnik do brodzika': 'ca-nosnik-br-kw-p',
            'Nośnik do wanien': 'ca-nosnik-w-pr-p', 'Najazd do brodzików': 'ca-najazd-sw-104-p'}
    for s in SP['series']:
        fam = s['fam']; code = FAM[fam]
        mine = [p for p in prods if p['fam'] == fam]
        keys = sorted({product_key(p)[0] for p in mine}, key=lambda k: (order_sh.get(k[2], 9), order_c.get(k[1], 9)))
        scenes = []
        if True:
            for k in sorted([k for k in SCN if k[0] == code], key=lambda k: (order_sh.get(k[2], 9), order_c.get(k[1], 9))):
                scenes += [x for x in SCN[k] if x not in scenes]
        packs = list(dict.fromkeys(IM[p['ref']] for p in mine)) + \
            list(dict.fromkeys(x['k'] for p in mine for x in EX.get(p['ref'], []) if x['kind'] == 'pack'))
        packs = list(dict.fromkeys(packs))
        extra = list(dict.fromkeys(x['k'] for p in mine for x in EX.get(p['ref'], []) if x['kind'] != 'pack'))
        rys = list(dict.fromkeys(RY[p['ref']]['f'] for p in mine if p['ref'] in RY))
        files = {k: v for k, v in (('packshot', len(packs)), ('aranżacja', len(scenes)), ('rysunek', len(rys)),
                                   ('zdjęcie dodatkowe', len(extra))) if v}
        mb = sum(SRCSZ[x] for x in packs + scenes + extra) + \
            sum(os.path.getsize(lp(os.path.join(MAT, r['src']))) for r in {RY[p['ref']]['f']: RY[p['ref']] for p in mine if p['ref'] in RY}.values())
        SER[fam] = {'scenes': scenes, 'pack': PACK[fam], 'files': files, 'mb': round(mb / 1048576, 1)}
    # sprzątanie poprzednich ca-* i zapis
    for d, pre in ((OUT, ''), (OUT_R, 'rys/')):
        for f in os.listdir(d):
            if f.startswith('ca-') and (pre + f) not in MADE:
                os.remove(os.path.join(d, f))
    js = ('/* Wygenerowano (_narzedzia/31_castorama_zdjecia.py): packshoty, aranżacje i zdjęcia dodatkowe indeksów Castoramy (klucz: EAN)\n'
          '   z materiałów „CASTORAMA — DLA MAGDY” (Vina = zdjęcia Medium, Luma = Zefir, Panel Luma = panel do Zefira, Persena = Grawello,\n'
          '   Merida = Grando Plus). Zastępstwa (brak zdjęć koloru/kształtu) — NOTE. Bez infografik z twierdzeniami (EmpCo). */\n'
          '(function (SP) {\n'
          '  var IMG = ' + json.dumps(IMG, ensure_ascii=False) + ';\n'
          '  var IM = ' + json.dumps(IM, ensure_ascii=False) + ';\n'
          '  var EX = ' + json.dumps(EX, ensure_ascii=False) + ';\n'
          '  var SER = ' + json.dumps(SER, ensure_ascii=False) + ';\n'
          '  var NOTE = ' + json.dumps(NOTES, ensure_ascii=False) + ';   // EAN → zdjęcie zastępcze (informacyjnie)\n'
          '  Object.keys(IMG).forEach(function (k) { SP.img[k] = IMG[k]; });\n'
          '  SP.extra = EX;\n'
          '  SP.imgNote = NOTE;\n'
          '  SP.products.forEach(function (p) { if (IM[p.ref]) p.im = IM[p.ref]; });\n'
          '  SP.series.forEach(function (s) { var x = SER[s.fam]; if (x) { s.scenes = x.scenes; s.pack = x.pack; s.files = x.files; s.mb = x.mb; } });\n'
          '})(window.SP);\n')
    open(os.path.join(A, 'packshoty.js'), 'w', encoding='utf-8').write(js)
    open(os.path.join(A, 'rysunki.js'), 'w', encoding='utf-8').write(
        '/* Wygenerowano (_narzedzia/31_castorama_zdjecia.py): rysunki techniczne indeksów Castoramy (klucz: EAN; pliki w assets/img/rys/). */\n'
        'window.SP.rys = ' + json.dumps(RY, ensure_ascii=False) + ';\n')
    mpath = os.path.join(A, 'img-manifest.json')
    old = json.load(open(mpath, encoding='utf-8')) if os.path.exists(mpath) else {}
    man = {k: v for k, v in old.items() if not k.startswith('ca-') and v.get('base') != 'ca' and os.path.exists(os.path.join(OUT, v['file']))}
    man.update(MAN)
    for r in {v['f']: v for v in RY.values()}.values():
        man['rys:' + r['f']] = {'file': 'rys/' + r['f'], 'w': r['w'], 'h': r['h'], 'kind': 'draw', 'alpha': False, 'src': r['src'], 'base': 'ca', 'tb': False}
    json.dump(man, open(mpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # raport
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in MADE)
    print('obrazy ca-*: %d plików, %.1f MB (packshoty %d, aranżacje %d, rysunki %d)' % (
        len(MADE), tot / 1e6, sum(1 for v in IMG.values() if v['k'] == 'pack'), sum(1 for v in IMG.values() if v['k'] in ('sq', 'hero')),
        len({v['f'] for v in RY.values()})))
    print('indeksy: %d | z packshotem %d | z rysunkiem %d | ze zdjęciami dodatkowymi %d' % (
        len(prods), sum(1 for p in prods if p['ref'] in IM), len(RY), len(EX)))
    by = {}
    for p in prods:
        if p['ref'] in NOTES:
            by.setdefault((p['fam'], NOTES[p['ref']]), []).append(p['ref'])
    print('\nZASTĘPSTWA:')
    for (fam, n), refs in sorted(by.items()):
        print(' %-18s %3d × %s' % (fam, len(refs), n))
    print('\nBRAK RYSUNKU:')
    for r in MISS:
        p = [x for x in prods if x['ref'] == r][0]
        print(' ', r, p['t'])
    for fam, x in SER.items():
        print(' seria %-18s scen %2d  pack %-28s files %s  %.1f MB' % (fam, len(x['scenes']), x['pack'], x['files'], x['mb']))


if __name__ == '__main__':
    main()
