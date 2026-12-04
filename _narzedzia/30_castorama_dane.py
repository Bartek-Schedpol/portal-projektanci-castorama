# -*- coding: utf-8 -*-
"""Dane portalu Castorama (26.11.2026): wsad do przeglądu oferty 2026.07 → assets/data.js.

Źródła (materiały/):
  - Przegląd oferty/wsad excel do przegladu 2026.07-roboczy.xlsx — 3 arkusze:
      oferta regularna (gama A/B/C, „dostępny pod kabiną”), produkty Schedpol (nośniki), kody marżowe (na zamówienie)
  - technologia serii: Cennik produkty dodatkowe kod marżowy z dnia 03.04.2025.xlsx (TYLKO technologia/odpływ — bez cen)
Klucz produktu: EAN (na castorama.pl „Kod produktu”). sup = kod katalogowy Schedpol (MA…).
Gama pusta / #N/A → '' (portal: „Zapytaj o dostępność”). Ceny nie trafiają do portalu.
Tytuły wg wzoru castorama.pl: „Brodzik zintegrowany Schedpol Lena New półokrągły 90 x 90 x 14 cm R55 biały gładki”.
Teksty serii — zgodnie z EmpCo: tylko fakty z cennika/kart; bez „Antibac”, „100% stabilności”, „przyjazny środowisku”.
Uruchom: python 30_castorama_dane.py   (nadpisuje assets/data.js; sekcję pomocniczą JS zachowuje)
"""
import io, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); A = os.path.join(ROOT, 'assets')
MAT = os.path.join(os.path.dirname(ROOT), 'materiały')
WSAD = os.path.join(MAT, 'Przegląd oferty', 'wsad excel do przegladu 2026.07-roboczy.xlsx')
sys.stdout.reconfigure(encoding='utf-8')

GW_SAFE = ('Gwarancja producenta: 10 lat na wytrzymałość na nacisk wg PN-EN 14527 oraz 5 lat na stałość barwy. '
           'Warunek: montaż zgodnie z instrukcją, przez osobę o odpowiednich kwalifikacjach. Zakres i terytorium — karta gwarancyjna '
           'Stabilsafe v15.25. Gwarancja nie ogranicza ustawowych praw kupującego.')
GW_PLUS = ('Gwarancja producenta wg karty gwarancyjnej Stabilsafe v15.25 (technologia Standard Plus). Warunek: montaż zgodnie z instrukcją, '
           'przez osobę o odpowiednich kwalifikacjach. Gwarancja nie ogranicza ustawowych praw kupującego.')
GW_GEN = 'Gwarancja producenta wg karty gwarancyjnej Stabilsafe v15.25. Gwarancja nie ogranicza ustawowych praw kupującego.'
GW_EPS = ('Gwarancja producenta: 31 lat na trwałość materiału nośnika EPS. Zakres i warunki — karta gwarancyjna Stabilsafe v15.25. '
          'Gwarancja nie ogranicza ustawowych praw kupującego.')
ANTY = 'Wersje o strukturze kamienia: właściwości antypoślizgowe grupa A wg DIN EN 16165:2023 (wg danych producenta).'

# seria Castoramy → (kategoria, technologia, tn, typ, geo = seria katalogowa dla modeli 3D/rysunków, gw, lead, cechy)
SER = {
  'Atla': ('brodzik', 'laminowany', 'Standard Plus', 'Brodzik akrylowy · Standard Plus®', 'Caspar New', GW_PLUS,
           'Płaski brodzik akrylowy z podwójną warstwą wzmocnienia dna. Wysokość 4,5–5 cm, montaż na posadzce lub w posadzce.',
           ['Dno wzmocnione podwójną warstwą (technologia Standard Plus®).', 'Montaż na posadzce lub zagłębiony w posadzce.',
            'Kształty: kwadrat, prostokąt, półokrąg R55 i pięciokąt.', 'Pasuje do kabin o odpowiednich wymiarach zewnętrznych.']),
  'Lena New': ('brodzik', 'zintegrowany', 'Stabilsafe', 'Brodzik zintegrowany · Stabilsafe®', 'Competia New', GW_SAFE,
               'Brodzik akrylowy zintegrowany z podbudową EPS — dno podparte na całej powierzchni. Wysokość 12–14 cm, montaż na posadzce.',
               ['Brodzik akrylowy zintegrowany z podbudową EPS (technologia Stabilsafe®).', 'Fabryczne kanały na rurę odpływową — odpływ bez kucia posadzki.',
                'Montaż na posadzce, bez nóżek.', 'Pasuje do kabin o odpowiednich wymiarach zewnętrznych.']),
  'Minera': ('brodzik', 'kompozytowy', 'Stabilsafe', 'Brodzik kompozytowy · Stabilsafe®', '', GW_SAFE,
             'Płaski brodzik kompozytowy zamknięty od spodu, z metalowymi wzmocnieniami. Wysokość 3 cm, do docięcia na wymiar wnęki.',
             ['Kompozyt zamknięty od spodu, z metalowymi wzmocnieniami konstrukcji (technologia Stabilsafe®).', 'Możliwość docięcia do wymiaru wnęki.',
              'Montaż na posadzce lub zlicowany z posadzką.', ANTY]),
  'Minera Plus': ('brodzik', 'kompozytowy', 'Stabilsafe', 'Brodzik kompozytowy · Stabilsafe®', '', GW_SAFE,
                  'Brodzik kompozytowy Minera w wersji podwyższonej — wysokość 11 cm.',
                  ['Kompozyt zamknięty od spodu, z metalowymi wzmocnieniami konstrukcji (technologia Stabilsafe®).', 'Wysokość 11 cm — montaż na posadzce.']),
  'Vina': ('brodzik', 'zintegrowany', 'Stabilsafe', 'Brodzik zintegrowany · Stabilsafe®', 'Medium', GW_SAFE,
           'Brodzik akrylowy z warstwą izolującą, zintegrowany z podbudową EPS i obudową akrylową do podłogi. Wysokość 16 cm.',
           ['Akryl z warstwą izolującą, zintegrowany z podbudową stabilizującą EPS (technologia Stabilsafe®).',
            'Obudowa akrylowa w kolorze brodzika przeciągnięta do podłogi.', 'Montaż na posadzce, bez nóżek.', ANTY]),
  'Merida': ('brodzik', 'zintegrowany', 'Stabilsafe', 'Brodzik zintegrowany · Stabilsafe®', 'Grando Plus', GW_SAFE,
             'Brodzik akrylowy z warstwą izolującą, zintegrowany z podbudową EPS i obudową akrylową do podłogi. Wysokość 17 cm.',
             ['Akryl z warstwą izolującą, zintegrowany z podbudową stabilizującą EPS (technologia Stabilsafe®).',
              'Obudowa akrylowa w kolorze brodzika przeciągnięta do podłogi.', 'Montaż na posadzce, bez nóżek.']),
  'Persena': ('brodzik', 'zintegrowany', 'Stabilsafe', 'Brodzik głęboki zintegrowany · Stabilsafe®', 'Grawello', GW_SAFE,
              'Głęboki brodzik akrylowy z warstwą izolującą, zintegrowany z podbudową EPS. Wysokość 26 cm.',
              ['Akryl z warstwą izolującą, zintegrowany z podbudową stabilizującą EPS (technologia Stabilsafe®).', 'Głęboki — wysokość 26 cm.']),
  'Luma': ('brodzik', 'laminowany', 'Standard Plus', 'Brodzik głęboki akrylowy · Standard Plus®', 'Zefir', GW_PLUS,
           'Głęboki brodzik akrylowy z podwójną warstwą wzmocnienia dna. Wysokość 26 cm; do serii jest panel akrylowy.',
           ['Dno wzmocnione podwójną warstwą (technologia Standard Plus®).', 'Głęboki — wysokość 26 cm.', 'Panel akrylowy do zabudowy — osobny indeks.']),
  'Panel Luma': ('akcesoria', '', '', 'Panel akrylowy do brodzika', 'Panel Zefir', GW_GEN,
                 'Panel akrylowy do zabudowy brodzika półokrągłego Luma, wysokość 22,5 cm.', []),
  'Orion': ('odpływ liniowy', '', '', 'Odpływ liniowy', 'Regular Flow', GW_GEN,
            'Odpływ liniowy o długości 60, 70 lub 80 cm, w wersji srebrnej albo czarnej.',
            ['Regulowane nóżki montażowe do poziomowania.', 'Wyjmowane sitko — czyszczenie od góry.', 'Długości 60, 70 i 80 cm.']),
  'Nośnik do brodzika': ('nośnik', 'EPS', '', 'Nośnik EPS do brodzików', 'Nośnik brodzika', GW_EPS,
                         'Nośnik z EPS do zabudowy płytkami — podstawa pod brodzik 70, 80 i 90 cm, wysokość 28 cm.', ['Do obłożenia płytkami.']),
  'Nośnik do wanien': ('nośnik', 'EPS', '', 'Nośnik EPS do wanien', 'Nośnik', GW_EPS,
                       'Nośnik z EPS do zabudowy płytkami — wanny prostokątne 120–140 cm (z elementami przedłużającymi) i półokrągłe.', ['Do obłożenia płytkami.']),
  # 04.12.2026 (audyt castorama.pl, decyzja użytkownika): najazdy MAND są w sprzedaży na castorama.pl, nie ma ich we wsadzie 2026.07
  'Najazd do brodzików': ('akcesoria', '', '', 'Najazd do brodzika', '', GW_GEN,
                          'Najazd z łagodnym profilem do niskich brodzików — ułatwia wjazd wózkiem do strefy prysznica. Szerokość 26 cm, wysokość 3,5 cm.',
                          ['Tworzywo ABS i kompozyt akrylowy.', 'Długość 78 lub 104 cm, szerokość 26 cm, wysokość 3,5 cm.',
                           'Kolory: biały gładki i czarny strukturalny.']),
}
# kolor z arkusza → (nazwa PL, nazwa EN, RAL, hex)
# 04.12.2026 (decyzja użytkownika po audycie): nazwy kolorów jak na castorama.pl — „strukturalny” zamiast „kamień”, „cement strukturalny”
COL = {
  'biały, gładki': ('biały gładki', 'Smooth White', 'RAL 9003', '#F7F7F5'),
  'biały strukturalny': ('biały strukturalny', 'White Stone', 'RAL 9003', '#EDEDEA'),
  'czarny strukturalny': ('czarny strukturalny', 'Black Stone', 'RAL 9004', '#2A2A2B'),
  'kaszmirowy strukturalny': ('kaszmirowy strukturalny', 'Cashmere Stone', 'RAL 9001', '#E9E0D2'),
  'kaszmirowy mat': ('kaszmirowy mat', 'Cashmere Matt', 'RAL 9001', '#E6DDCF'),
  'cementowy strukturalny': ('cement strukturalny', 'Cement Stone', 'RAL 7038', '#9A9892'),
  'cement strukturalny': ('cement strukturalny', 'Cement Stone', 'RAL 7038', '#9A9892'),
  'srebrny': ('srebrny', 'Silver', '', '#C9CCCF'),
  'czarny': ('czarny', 'Black', '', '#1F1F20'),
  'do zabudowy płytkami': ('do zabudowy płytkami', '', '', '#E4E1DA'),
}
SHAPE = {'kwadratowy': 'kwadratowy', 'prostokątny': 'prostokątny', 'prostokatny': 'prostokątny', 'półokrągły': 'półokrągły',
         'pięciokątny': 'pięciokątny', 'pięciokatny': 'pięciokątny'}
OPIS_T = {'Brodzik standardowy': 'Brodzik akrylowy', 'Brodzik zintegrowany': 'Brodzik zintegrowany', 'Brodzik kompozytowy': 'Brodzik kompozytowy',
          'Odpływ liniowy': 'Odpływ liniowy', 'Panel akrylowy': 'Panel akrylowy do brodzika'}


def clean(v):
    v = '' if v is None else str(v).strip()
    return '' if v in ('#N/A', '#VALUE!', 'None', '#N/D') else v


def num(s):
    s = s.replace(',', '.')
    f = float(s)
    return int(f) if f == int(f) else f


def series_of(nazwa, opis):
    n = re.sub(r'\s+', ' ', nazwa).strip()
    if n.startswith('Lena New'): return 'Lena New'
    if n.startswith('Panel akrylowy do brodzika Luma'): return 'Panel Luma'
    if n.startswith('Nośnik do brodzika'): return 'Nośnik do brodzika'
    if n.startswith('Nośnik do wan') or n.startswith('Elemen'): return 'Nośnik do wanien'
    if n.startswith('Najazd'): return 'Najazd do brodzików'
    return n


# 04.12.2026 (audyt castorama.pl, decyzja użytkownika): produkty w sprzedaży na castorama.pl, których nie ma w kolumnach B–K wsadu.
# Atla cement strukturalny — gama z listy Castoramy (kolumny N–O wsadu), dane z kart castorama.pl; najazdy MAND — karty castorama.pl.
EXTRA = [
  # (nazwa, numer katalogowy, EAN, opis, kształt / rozmiar, kolor / struktura)
  ('Atla', 'MA2330/CT/ST', '5902627729232', 'Brodzik standardowy', 'kwadratowy, 80x80x4,5 cm', 'cement strukturalny'),
  ('Atla', 'MA2331/CT/ST', '5902627729249', 'Brodzik standardowy', 'kwadratowy, 90x90x4,5 cm', 'cement strukturalny'),
  ('Atla', 'MA2333/CT/ST', '5902627729218', 'Brodzik standardowy', 'półokrągły, 80x80x4,5 cm R55', 'cement strukturalny'),
  ('Atla', 'MA2334/CT/ST', '5902627729225', 'Brodzik standardowy', 'półokrągły, 90x90x4,5 cm R55', 'cement strukturalny'),
  ('Atla', 'MA2385/CT/ST', '5905805717823', 'Brodzik standardowy', 'prostokątny, 80x90x4,5 cm', 'cement strukturalny'),
  ('Atla', 'MA2338/CT/ST', '5902627729263', 'Brodzik standardowy', 'prostokątny, 80x120x4,5 cm', 'cement strukturalny'),
  ('Atla', 'MA2345/CT/ST', '5902627729270', 'Brodzik standardowy', 'prostokątny, 90x100x4,5 cm', 'cement strukturalny'),
  ('Atla', 'MA2347/CT/ST', '5902627729287', 'Brodzik standardowy', 'prostokątny, 90x120x4,5 cm', 'cement strukturalny'),
  ('Najazd do brodzików', 'MAND2', '5902082878810', 'Najazd', '78x26x3,5 cm', 'biały, gładki'),
  ('Najazd do brodzików', 'MAND1', '5902082878803', 'Najazd', '104x26x3,5 cm', 'biały, gładki'),
  ('Najazd do brodzików', 'MAND2/C/ST', '5902082878834', 'Najazd', '78x26x3,5 cm', 'czarny strukturalny'),
  ('Najazd do brodzików', 'MAND1/C/ST', '5902082878827', 'Najazd', '104x26x3,5 cm', 'czarny strukturalny'),
]


def fix_h(s, shape, a, b, h):
    """04.12.2026 (audyt castorama.pl, decyzja użytkownika): wysokości wg castorama.pl.
    Atla pięciokątny: wsad 5 cm → 4,5 cm (castorama.pl i rysunek Caspar New pięciokątne 2026.01: 45 mm).
    Minera kwadratowy 100×100: wsad 3 cm → 3,5 cm (castorama.pl)."""
    if s == 'Atla' and shape == 'pięciokątny': return '4.5'
    if s == 'Minera' and shape == 'kwadratowy' and a == 100 and b == 100: return '3.5'
    return h


def parse(row, sheet):
    nazwa = clean(row.get('nazwa')); kod = clean(row.get('numer katalogowy')); ean = clean(row.get('kod EAN'))
    opis = clean(row.get('opis')); ks = clean(row.get('kształt / rozmiar')); kol = clean(row.get('kolor / struktura'))
    gama = clean(row.get('Gama') or row.get('gama')); kab = clean(row.get('Dostępny pod kabiną'))
    if not ean or not nazwa: return None
    ean = str(int(float(ean))) if re.match(r'^\d+(\.0)?$', ean) else ean
    s = series_of(nazwa, opis); cat, tech, tn, typ, geo, gw, lead, feats = SER[s]
    shape, a, b, h, r = '', None, None, None, ''
    m = re.match(r'^\s*([a-ząćęłńóśźż]+)\s*,\s*(.*)$', ks, re.I)
    dims = ks
    if m and m.group(1).lower() in SHAPE: shape = SHAPE[m.group(1).lower()]; dims = m.group(2)
    elif m: dims = m.group(2)
    mr = re.search(r'\bR(\d+)', dims); r = ('R' + mr.group(1)) if mr else ''
    d = re.findall(r'(\d+(?:[.,]\d+)?(?:-\d+)?)', re.sub(r'\bR\d+', '', dims.replace(' cm', '')))
    if s == 'Orion':
        a = int(d[0]); shape = ''
    elif s.startswith('Nośnik'):
        if s == 'Nośnik do brodzika': a, b, h = num(d[0]), num(d[1]), num(d[2])
        else: a, b, h = (d[0], num(d[1]), num(d[2]) if len(d) > 2 else None)
    else:
        a, b = num(d[0]), num(d[1]); h = str(num(d[2])) if len(d) > 2 else None
        h = fix_h(s, shape, a, b, h)
    c = COL[kol]
    # tytuł wg wzoru castorama.pl
    if s == 'Orion':
        t = 'Odpływ liniowy Schedpol Orion %d cm %s' % (a, c[0])
    elif s == 'Najazd do brodzików':
        t = 'Najazd do brodzików Schedpol %s x %s cm %s' % (b, a, c[0])
    elif s.startswith('Nośnik'):
        t = '%s Schedpol %s' % (nazwa.replace('Elemeny', 'Elementy'), ks.replace('x', ' x '))
    else:
        t = '%s Schedpol %s %s %s x %s x %s cm%s %s' % (OPIS_T.get(opis, opis), s.replace('Panel Luma', 'Luma'), shape, a, b,
                                                       str(h).replace('.', ','), (' ' + r) if r else '', c[0])
        t = re.sub(r'\s+', ' ', t)
    return {'ref': ean, 's': s, 'fam': s, 'cat': cat, 'tech': tech, 'tn': tn, 'brand': 'Schedpol', 'shape': shape,
            'a': a, 'b': b, 'h': h, 'r': r, 'c': c[0], 'ce': c[1], 'ral': c[2], 'hx': c[3],
            'g': gama if gama in ('A', 'B', 'C') else '', 'new': False, 'im': '', 't': t,
            'ean': ean, 'sup': kod, 'zam': sheet == 'zam', 'kab': bool(kab), 'geo': geo}


def main():
    wb = openpyxl.load_workbook(WSAD, read_only=True, data_only=True)
    prods, seen = [], {}
    # 04.12.2026: lista gam Castoramy z arkusza oferty regularnej (kolumny N–O „Kod EAN Główny” / „Kategoria”) — uzupełnia pustą gamę
    GAMA = {}
    for r in list(wb.worksheets[0].iter_rows(values_only=True))[2:]:
        if len(r) > 14 and r[13] and clean(r[14]) in ('A', 'B', 'C'): GAMA[str(int(float(r[13])))] = clean(r[14])
    for ws, sheet in zip(wb.worksheets, ('reg', 'sch', 'zam')):
        rows = [list(r) for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
        hdr = [str(h) for h in rows[1]]
        for r in rows[2:]:
            p = parse(dict(zip(hdr, r)), sheet)
            if not p: continue
            if p['ref'] in seen:
                print('DUPLIKAT EAN', p['ref'], p['sup'], '— zostaje', seen[p['ref']]['sup']); continue
            seen[p['ref']] = p; prods.append(p)
    for nazwa, kod, ean, opis, ks, kol in EXTRA:
        if ean in seen: print('EXTRA już we wsadzie:', ean); continue
        p = parse({'nazwa': nazwa, 'numer katalogowy': kod, 'kod EAN': ean, 'opis': opis, 'kształt / rozmiar': ks, 'kolor / struktura': kol}, 'reg')
        seen[ean] = p; prods.append(p)
    for p in prods:
        if not p['zam'] and not p['g'] and GAMA.get(p['ref']): p['g'] = GAMA[p['ref']]
    order = ['Atla', 'Lena New', 'Minera', 'Minera Plus', 'Vina', 'Merida', 'Persena', 'Luma', 'Panel Luma', 'Najazd do brodzików', 'Orion',
             'Nośnik do brodzika', 'Nośnik do wanien']
    series = []
    for fam in order:
        ps = [p for p in prods if p['fam'] == fam]
        if not ps: continue
        cat, tech, tn, typ, geo, gw, lead, feats = SER[fam]
        cols, hs, shs = [], [], []
        for p in ps:
            if p['c'] not in [c['n'] for c in cols]: cols.append({'n': p['c'], 'e': p['ce'], 'ral': p['ral'], 'hx': p['hx']})
            if p['h'] and str(p['h']) not in hs: hs.append(str(p['h']))
            if p['shape'] and p['shape'] not in shs: shs.append(p['shape'])
        series.append({'fam': fam, 'cat': cat, 'type': typ, 'lead': lead, 'scenes': [], 'feats': feats, 'gw': gw, 'n': len(ps), 'brand': 'Schedpol',
                       'shapes': shs, 'colors': cols, 'heights': sorted(hs, key=lambda x: float(x)), 'pack': '', 'new': False, 'files': {},
                       'geo': geo, 'zam': all(p['zam'] for p in ps)})
    prods.sort(key=lambda p: (order.index(p['fam']), p['zam'], p['c'], p['shape'], str(p['a']), str(p['b'])))
    t = io.open(os.path.join(A, 'data.js'), encoding='utf-8').read()
    i = t.index('window.SP = ') + len('window.SP = '); old, end = json.JSONDecoder().raw_decode(t[i:]); tail = t[i + end:]
    REN = {'biały kamień': 'biały strukturalny', 'kaszmirowy kamień': 'kaszmirowy strukturalny', 'czarny kamień': 'czarny strukturalny'}
    surfaces = [dict(s, pl=REN.get(s['pl'], s['pl'])) for s in old['surfaces']
                if REN.get(s['pl'], s['pl']) in ('biały gładki', 'biały strukturalny', 'kaszmirowy strukturalny', 'czarny strukturalny')]
    sp = {'meta': {'generated': '2026-12-04', 'products': len(prods), 'series': len(series), 'siec': 'Castorama',
                   'sources': ['wsad excel do przegladu 2026.07-roboczy.xlsx (Castorama)', 'Cennik kod marżowy 03.04.2025 — tylko technologia']},
          'img': {k: v for k, v in old['img'].items() if os.path.exists(os.path.join(A, 'img', v['f']))}, 'series': series, 'products': prods, 'contacts': old['contacts'], 'surfaces': surfaces}
    head = '/* Wygenerowano (_narzedzia/30_castorama_dane.py) z materiałów Schedpol dla Castoramy — klucz produktu: EAN. Bez cen. */\n'
    io.open(os.path.join(A, 'data.js'), 'w', encoding='utf-8').write(head + 'window.SP = ' + json.dumps(sp, ensure_ascii=False) + tail)
    import collections
    print(len(prods), 'indeksów,', len(series), 'serii')
    print(collections.Counter((p['fam'], p['zam']) for p in prods))
    print('bez gamy (regularna):', sum(1 for p in prods if not p['zam'] and not p['g'] and not p['fam'].startswith('Nośnik')))
    for p in prods[::23]: print(p['ref'], p['sup'], '|', p['t'])


if __name__ == '__main__':
    main()
