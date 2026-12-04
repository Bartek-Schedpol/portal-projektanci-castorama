# -*- coding: utf-8 -*-
"""Modele 3D (DWG/OBJ/GLB) dla indeksów Castoramy — na bazie 10_modele_3d.py (pipeline LM), 26.11.2026.

Baza brył: katalog Schedpol 2021 z folderu portalu LM („18. Leroy Merlin - Portal/materiały/008 Modele 3D”) — TYLKO odczyt
(parametr --src <folder 01. 3D_SCHEDPOL_2021>). Odpływ Orion: materiały/modele 3D/Regular Flow 3D.obj (Castorama).
Mapa serii (decyzja użytkownika): Atla = Caspar New, Lena New = Competia New, Vina = Medium, Luma = Zefir,
Persena = Grawello, Merida = Grando Plus, Panel Luma = panel Zefir (24. PANEL GRAWELLO - ZEFIR), Orion = Regular Flow.
Bez modelu: Minera, Minera Plus (brak decyzji), nośniki (portal LM nie ma modeli nośników — nic do reużycia).

Dopasowanie jak w LM: po ZMIERZONYCH wymiarach głównej bryły i kształcie; brak wymiaru -> najbliższa bryła serii tego samego
kształtu przeskalowana do wymiaru produktu (src: „skalowana z …”, approx/from w modele3d.js).
Kolor nie zmienia bryły: jeden zestaw plików na serię + kształt + wymiar; wiele EAN wskazuje na te same pliki.
Odpływ wg rysunków technicznych Castoramy (materiały/CASTORAMA — DLA MAGDY/<seria>/…/Rysunek techniczny), odczyt 26.11.2026 — drain_rule().
Wysokość: Lena New biała 14 cm (bryła Competia New 12) -> obudowa przedłużona; Persena 26 (skorupa Grawello 11,8) -> podbudowa EPS;
Luma 26 (skorupa Zefir 11,9) -> stelaż 2 szyny + 4 nogi (rysunek Zefir). Medium i Zefir w paczce są w calach (Medium też Z-up) ->
przeliczenie na cm przed Blenderem; z nich tylko OBJ (cm) + GLB, bez DWG/3DS (jednostki źródła niepewne).

Uruchom:  python 32_castorama_modele_3d.py [--src <01. 3D_SCHEDPOL_2021>] [--plan = tylko przypisanie, bez Blendera]
          [--fam Minera,"Minera Plus" = przebuduj tylko te serie, reszta assets/cad i modele3d.js bez zmian]
Minera = bryła Etrusco (decyzja użytkownika 27.11: bryły Libry brak), Minera Plus = Solido 2025 (STEP -> OBJ przez FreeCAD 0.20, 32b).
          -> assets/cad/* (czyszczony) + assets/modele3d.js (nadpisany) + _narzedzia/modele3d_castorama_log.json
Potem:    python 16_rozmiary_plikow.py
"""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile, collections

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APK = os.path.dirname(os.path.dirname(ROOT))                                   # „Claude Apk”
SRC = os.path.join(APK, '18. Leroy Merlin - Portal', 'materiały', '008 Modele 3D', '01. 3D_SCHEDPOL_2021')
if '--src' in sys.argv: SRC = sys.argv[sys.argv.index('--src') + 1]
RF_OBJ = os.path.join(os.path.dirname(ROOT), 'materiały', 'modele 3D', 'Regular Flow 3D.obj')
OUT = os.path.join(ROOT, 'assets', 'cad')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'

SERIES = {'Atla': '17. CASPAR NEW', 'Lena New': '11. COMPETIA NEW', 'Vina': '09. MEDIUM', 'Merida': '12. GRANDO PLUS',
          'Persena': '13. GRAWELLO', 'Luma': '20. ZEFIR',
          # 27.11 (decyzja użytkownika): Minera = w Schedpol Libra, ale bryły Libry nie ma -> bryła Etrusco (płaski kompozyt
          # Stabilsafe do docięcia, wskazany przez użytkownika jako odpowiednik); Minera Plus = Solido (STEP -> OBJ przez FreeCAD)
          'Minera': '01. ETRUSCO', 'Minera Plus': '00. SOLIDO (STEP)'}
GEO = {'Atla': 'Caspar New', 'Lena New': 'Competia New', 'Vina': 'Medium', 'Merida': 'Grando Plus', 'Persena': 'Grawello', 'Luma': 'Zefir',
       'Minera': 'Etrusco', 'Minera Plus': 'Solido', 'Panel Luma': 'Panel Zefir', 'Orion': 'Regular Flow'}   # seria bryły (data.js bez zmian)
SOLIDO_STP = os.path.join(os.path.dirname(ROOT), 'materiały', '01. E-commerce Schedpol 2026.02', '02. Brodziki zintegrowane Stabilsound Plus',
                          '00. Solido', 'model 3D')
FREECAD = os.path.join(r'C:\Program Files', 'FreeCAD 0.20', 'bin', 'FreeCADCmd.exe')
PANELS = {'Panel Luma': '24. PANEL GRAWELLO - ZEFIR'}
CONV = {'09. MEDIUM': (2.54, True), '20. ZEFIR': (2.54, False), '00. SOLIDO (STEP)': (0.1, True)}   # folder -> (skala do cm, źródło Z-up)
COVER = {'Atla': 10.0, 'Lena New': 10.0, 'Vina': 10.0, 'Merida': 10.0, 'Persena': 7.0, 'Luma': 7.0, 'Minera': 10.0, 'Minera Plus': 10.0}   # Ø dekla odpływu, cm (otwór Ø90 / Ø52 wg rysunków)
SHELL_ONLY = ('Persena', 'Luma')    # bryła = sama skorupa (12 cm), wysokość produktu 26 z podbudową/stelażem -> bez filtra wysokości
H_TOL = 2.0
CONS = {'kompozytowy': 'kompozyt', 'zintegrowany': 'zintegr', 'laminowany': 'lamin'}
RULE_TAG = {'corner': 'N', 'corner_opp': 'N', 'corner_adj': 'N', 'short_mid': 'K', 'long_mid': 'D'}
NO_MODEL = {'Nośnik do brodzika': 'portal LM nie ma modeli nośników — nic do reużycia',
            'Nośnik do wanien': 'portal LM nie ma modeli nośników — nic do reużycia'}


def shape_of_name(f):
    n = f.lower()
    if '5k' in n: return 'pięciokątny'
    if 'r55' in n or 'r90' in n: return 'półokrągły'
    return None


def main_dims(path):
    """Wymiary największej bryły w pliku OBJ (bez kratek / akcesoriów obok), posortowane malejąco (jak 10_modele_3d.py)."""
    verts, faces, cur = [], {}, '_'
    with open(path, encoding='latin-1') as f:
        for l in f:
            if l.startswith('v '):
                verts.append([float(x) for x in l.split()[1:4]])
            elif l[:2] in ('o ', 'g '):
                cur = l.strip()
            elif l.startswith('f '):
                s = faces.setdefault(cur, set())
                for t in l.split()[1:]:
                    i = int(t.split('/')[0]); s.add(i - 1 if i > 0 else len(verts) + i)
    best = None
    for idx in faces.values():
        P = [verts[i] for i in idx]
        d = sorted(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3))
        if best is None or d[1] * d[2] > best[1] * best[2]:
            best = d
    return [round(best[2], 1), round(best[1], 1), round(best[0], 1)] if best else None


def convert_obj(src, dst, scale, zup):
    """Kopia OBJ w cm i w układzie Y-up (import Blendera: Y = góra)."""
    with open(src, encoding='latin-1') as f, open(dst, 'w', encoding='latin-1') as o:
        for l in f:
            if l.startswith('v ') or l.startswith('vn '):
                t = l.split(); x, y, z = (float(v) for v in t[1:4])
                if t[0] == 'v': x, y, z = x * scale, y * scale, z * scale
                if zup: y, z = z, -y
                o.write('%s %.5f %.5f %.5f\n' % (t[0], x, y, z))
            elif l.startswith('mtllib') or l.startswith('usemtl'):
                continue
            else:
                o.write(l)


TMP = None


def catalog(folder):
    out = []
    if folder == '00. SOLIDO (STEP)':                    # STEP -> OBJ (mm, Z-up) przez FreeCADCmd, potem jak pozostałe konwersje
        if not os.path.exists(FREECAD): sys.exit('Brak FreeCAD 0.20 (konwersja STEP Solido)')
        for f in sorted(os.listdir(SOLIDO_STP)):
            if not f.lower().endswith('.stp'): continue
            raw = os.path.join(TMP, 'solido_' + re.sub(r'[^\w,.-]+', '_', f[:-4]) + '_mm.obj')
            subprocess.run([FREECAD, os.path.join(HERE, '32b_freecad_step_obj.py')], check=True, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, env=dict(os.environ, STP_IN=os.path.join(SOLIDO_STP, f), OBJ_OUT=raw))
            conv = raw.replace('_mm.obj', '.obj'); convert_obj(raw, conv, *CONV[folder])
            out.append({'obj': conv, 'orig': os.path.join(SOLIDO_STP, f), 'conv': True, 'folder': folder,
                        'stem': os.path.splitext(f)[0], 'dims': main_dims(conv), 'shape': None})
        return out
    for dp, dn, fn in os.walk(os.path.join(SRC, folder)):
        for f in fn:
            if not f.lower().endswith('.obj'): continue
            p = os.path.join(dp, f); conv = None
            if folder in CONV:
                conv = os.path.join(TMP, re.sub(r'[^\w,.-]+', '_', folder + '_' + f))
                convert_obj(p, conv, *CONV[folder])
            out.append({'obj': conv or p, 'orig': p, 'conv': bool(conv), 'folder': folder,
                        'stem': os.path.splitext(f)[0], 'dims': main_dims(conv or p), 'shape': shape_of_name(f)})
    return out


def sibling(objpath, ext):
    stem = os.path.splitext(os.path.basename(objpath))[0].strip().lower()
    base = os.path.dirname(os.path.dirname(objpath))
    for dp, dn, fn in os.walk(base):
        for f in fn:
            n, e = os.path.splitext(f)
            if n.strip().lower() == stem and e.lower() == '.' + ext:
                return os.path.join(dp, f)
    return None


# Położenie odpływu wg rysunków technicznych Castoramy (odczyt 26.11.2026; wymiary od zewnętrznej krawędzi):
#   Atla:     prostokątne i kwadratowe — narożnik 15 cm; półokrągłe — narożnik naprzeciw łuku 15; pięciokątne — narożnik przy ścięciu 15.
#   Lena New: prostokątne — środek dłuższego boku, 14 cm od krawędzi; kwadratowe — narożnik 15,2; półokrągłe — naprzeciw łuku 15;
#             pięciokątne — narożnik przy ścięciu 15.
#   Vina (Medium): kwadratowe i prostokątne — narożnik 15; półokrągłe — naprzeciw łuku 15.
#   Merida (Grando Plus): kwadratowe — narożnik 18 (półokrągłe: brak rysunku -> odpływ z bryły).
#   Persena (Grawello): prostokątne — narożnik 18; kwadratowe jak prostokątne (ta sama seria); półokrągłe: brak rysunku -> z bryły.
#   Luma (Zefir): kwadratowe — narożnik 18; półokrągłe — narożnik przy łuku 18.
#   (Bryły Grando Plus, Grawello, Zefir, Medium nie mają osobnej maskownicy — 10b nie przenosi wtedy odpływu, zostaje jak w bryle.)
def drain_rule(p):
    fam, shp = p['fam'], p.get('shape')
    if fam == 'Minera':      # rysunki Minery (Castorama): narożnik 15; półokrągły 80/90 naprzeciw łuku 15, 100×100 R55 — 22 cm
        if shp == 'półokrągły': return ['corner_opp', 22 if float(p['a']) >= 100 else 15]
        return ['corner', 15]
    if fam == 'Minera Plus': # rysunki Solido 2025.04: narożnik 15
        return ['corner', 15]
    if fam == 'Atla':
        return {'półokrągły': ['corner_opp', 15], 'pięciokątny': ['corner_adj', 15]}.get(shp, ['corner', 15])
    if fam == 'Lena New':
        return {'prostokątny': ['long_mid', 14], 'półokrągły': ['corner_opp', 15], 'pięciokątny': ['corner_adj', 15]}.get(shp, ['corner', 15.2])
    if fam == 'Vina':
        return ['corner_opp', 15] if shp == 'półokrągły' else ['corner', 15]
    if fam == 'Merida':
        return None if shp == 'półokrągły' else ['corner', 18]
    if fam == 'Persena':
        return None if shp == 'półokrągły' else ['corner', 18]
    if fam == 'Luma':
        return ['corner_adj', 18] if shp == 'półokrągły' else ['corner', 18]
    return None


def fnum(x):
    return ('%g' % float(x)).replace('.', ',')


def orion(prods, out):
    """Odpływy liniowe Orion: bryła Schedline 2025 „Regular Flow” (10d), syfon 100 mm od końca, wylot boczny (rysunek Orion)."""
    hp = [p for p in prods if p['fam'] == 'Orion' and p.get('a')]
    if not hp or not os.path.exists(RF_OBJ):
        print('Orion: brak produktów albo pliku Regular Flow'); return {}
    jobs, refs = {}, {}
    for p in hp:
        black = p.get('c') == 'czarny'; L = int(round(float(p['a']) * 10))
        key = 'Schedpol_Orion%s_%d' % ('-Black' if black else '', L)
        jobs[key] = {'obj': RF_OBJ, 'glb': os.path.join(OUT, key + '.glb'), 'objout': os.path.join(OUT, key + '.obj'),
                     'L': L, 'prime': False, 'black': black}
        refs[p['ref']] = key
    jf = os.path.join(OUT, '_jobs_o.json'); rf = os.path.join(OUT, '_pomiar_o.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'))
    subprocess.run([BLENDER, '-b', '--factory-startup', '--python', os.path.join(HERE, '10d_blender_odplyw.py'), '--', jf, rf], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    meas = json.load(open(rf, encoding='utf-8')); os.remove(jf); os.remove(rf)
    files = {}
    for key, J in jobs.items():
        if 'err' in meas.get(key, {'err': 1}) or not os.path.exists(J['glb']):
            print('  BŁĄD Orion', key, meas.get(key)); continue
        zp = os.path.join(OUT, key + '.obj.zip')
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            z.write(J['objout'], key + '.obj')
        os.remove(J['objout'])
        files[key] = [{'ext': 'OBJ', 'f': key + '.obj.zip', 'kb': os.path.getsize(zp) // 1024, 'zip': 1},
                      {'ext': 'GLB', 'f': key + '.glb', 'kb': os.path.getsize(J['glb']) // 1024, 'view': 1}]
    for ref, key in refs.items():
        if key not in files: continue
        dm = meas[key]['dims_mm']
        out[ref] = {'src': 'Schedline 2025 · Regular Flow', 'dims': [round(dm[0] / 10, 1), round(dm[1] / 10, 1), round(dm[2] / 10, 1)],
                    'files': files[key], 'fix': 1,
                    'note': 'bryła Regular Flow (Schedline 2025): długość i syfon (100 mm od końca, wylot boczny) wg rysunku technicznego Orion'}
    print('Orion: modeli', len(files), 'indeksów', len([r for r in refs if refs[r] in files]))
    return {k: meas.get(k) for k in jobs}


def main():
    global TMP
    if not os.path.isdir(SRC):
        sys.exit('Brak bazy brył: %s (podaj --src)' % SRC)
    TMP = tempfile.mkdtemp(prefix='cast3d_')
    PLAN = '--plan' in sys.argv          # --plan: tylko przypisanie brył (bez Blendera, bez zmian w assets)
    # --fam A,B: przebuduj tylko bryły tych serii, resztę plików i wpisów modele3d.js zostaw bez zmian
    ONLY = set(sys.argv[sys.argv.index('--fam') + 1].split(',')) if '--fam' in sys.argv else None
    os.makedirs(OUT, exist_ok=True)
    if not PLAN and not ONLY:
        for f in os.listdir(OUT):
            os.remove(os.path.join(OUT, f))
    t = open(os.path.join(ROOT, 'assets', 'data.js'), encoding='utf-8').read()
    i = t.index('window.SP = ') + len('window.SP = ')
    prods = json.JSONDecoder().raw_decode(t[i:])[0]['products']
    cats = {}
    def cat(folder):
        if folder not in cats: cats[folder] = catalog(folder)
        return cats[folder]

    models, refs, miss, approx = {}, {}, [], {}
    for p in prods:
        fam = p['fam']
        try:
            h = float(str(p.get('h') or '0').split('/')[0].replace(',', '.'))
        except ValueError:
            h = 0
        size = None; extra = {}
        if fam in SERIES and p.get('a') and p.get('b'):
            folder = SERIES[fam]
            want = sorted([float(p['a']), float(p['b'])], reverse=True)
            shp = p.get('shape') if p.get('shape') in ('półokrągły', 'pięciokątny') else None
            cand = [m for m in cat(folder) if m['dims'] and abs(m['dims'][0] - want[0]) <= 0.6 and abs(m['dims'][1] - want[1]) <= 0.6 and m['shape'] == shp]
            if fam not in SHELL_ONLY and h:
                cand = [m for m in cand if abs(m['dims'][2] - h) <= H_TOL]
            near = False
            if not cand:                       # brak wymiaru -> najbliższy wymiar tej serii i kształtu, przeskalowany do wymiaru produktu
                pool = [m for m in cat(folder) if m['dims'] and m['shape'] == shp and m['dims'][0] < 300]
                if fam not in SHELL_ONLY and h:
                    pool = [m for m in pool if abs(m['dims'][2] - h) <= H_TOL]
                if not pool:
                    miss.append((p, 'brak bryły tego kształtu w serii %s' % folder)); continue
                cand = [min(pool, key=lambda m: (m['dims'][0] - want[0]) ** 2 + (m['dims'][1] - want[1]) ** 2 +
                                                400 * (m['dims'][0] / m['dims'][1] - want[0] / want[1]) ** 2)]
                near = True
            def named(m):                      # nazwy plików w paczce bywają błędne (np. Caspar „70x100” = bryła 100×80) -> wolę zgodną nazwę
                n = sorted([float(x.replace(',', '.')) for x in re.findall(r'\d+(?:,\d+)?', re.sub(r'^BC\d+\s*', '', m['stem']))[:2]], reverse=True)
                return n == [float(m['dims'][0]), float(m['dims'][1])] or n == [round(m['dims'][0]), round(m['dims'][1])]
            m = sorted(cand, key=lambda m: (abs(m['dims'][2] - h), not named(m), m['stem']))[0]
            if near:
                approx[p['ref']] = m['dims']; size = want
            rule = drain_rule(p)
            # Persena: skorupa Grawello zostaje cała (wycięcie spodu „zintegrowanego” 10b zjadało misę), EPS = osobna podbudowa
            cons = None if fam in ('Persena', 'Minera Plus') else CONS.get(p.get('tech'))   # Solido: bryła STEP pełna, bez przeróbki spodu
            mh = m['dims'][2]
            if fam == 'Persena': extra['podbudowa'] = round(h - mh, 1)
            elif fam == 'Luma': extra['stelaz'] = round(h - mh, 1)
            elif h and h - mh >= 0.45: extra['h_ext'] = round(h - mh, 1)
            dims_name = want + [h if h else mh]
        elif fam in PANELS:
            m = next((m for m in cat(PANELS[fam]) if m['stem'].startswith('%g' % float(p['a']))), None)
            if not m:
                miss.append((p, 'brak panelu %s w %s' % (p['a'], PANELS[fam]))); continue
            rule = cons = None
            dims_name = sorted([float(p['a']), float(p['b'])], reverse=True) + [h or m['dims'][2]]
        else:
            if fam not in ('Orion',):
                miss.append((p, NO_MODEL.get(fam, 'brak mapy serii')))
            continue
        tag = '-R55' if m['shape'] == 'półokrągły' else ('-5k' if m['shape'] == 'pięciokątny' else '')
        if rule: tag += '-o' + RULE_TAG[rule[0]]
        key = 'Schedpol_%s_%sx%sx%s%s' % (fam.replace(' ', '-'), fnum(dims_name[0]), fnum(dims_name[1]), fnum(dims_name[2]), tag)
        src = ('Schedpol 2025 · Solido (STEP) · %s' % m['stem']) if fam == 'Minera Plus' else '2021 · %s · %s' % (m['folder'].split('. ', 1)[1], m['stem'])
        nm = [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:,\d+)?', re.sub(r'^BC\d+\s*', '', m['stem']))[:2]]
        if len(nm) == 2 and max(abs(x - y) for x, y in zip(sorted(nm, reverse=True), m['dims'][:2])) > 1.0 and m['shape'] != 'pięciokątny':
            src += ' (bryła %s×%s)' % (fnum(m['dims'][0]), fnum(m['dims'][1]))
        if size: src += ' · skalowana z %s×%s do %s×%s cm' % (fnum(m['dims'][0]), fnum(m['dims'][1]), fnum(size[0]), fnum(size[1]))
        models.setdefault(key, {'fam': fam, 'm': m, 'src': src, 'dims': dims_name, 'refs': [], 'size': size, 'rule': rule, 'cons': cons, 'extra': extra})
        models[key]['refs'].append(p['ref'])
        refs[p['ref']] = key

    if ONLY:
        models = {k: M for k, M in models.items() if M['fam'] in ONLY}
        refs = {r: k for r, k in refs.items() if k in models}
        for k in models:
            for f in os.listdir(OUT):
                if f.startswith(k + '.'): os.remove(os.path.join(OUT, f))
    if PLAN:
        for key, M in models.items():
            print('%-42s %-50s rule=%s cons=%s %s EAN=%d' % (key, M['src'], M['rule'], M['cons'], M['extra'], len(M['refs'])))
        print('brył %d, indeksów %d, bez modelu %d' % (len(models), len(refs), len(miss)))
        shutil.rmtree(TMP, ignore_errors=True); return
    jobs = {}
    for key, M in models.items():
        J = {'obj': M['m']['obj'], 'glb': os.path.join(OUT, key + '.glb'), 'metal': True, 'size': M['size'], 'rule': M['rule'],
             'cons': M['cons'], 'objout': os.path.join(OUT, key + '.obj'), 'fam': key.split('_')[1]}
        fam_ = M['fam']
        if fam_ in SERIES:
            # 26.11 (uwagi użytkownika): odpływ dokładnie wg rysunku (tolerancja 1 cm zamiast 3,5), płaski dekiel zlicowany z dnem
            # zamiast kopułki z katalogu 2021, bez warstwy „płyta/laminat” pod pojedynczą powierzchnią (przebijała przez akryl)
            # 04.12.2026 (użytkownik): spód Atli jak Ipsilon w LM (ta sama bryła Caspar New) — płyta w ramce akrylowej
            # i kołnierz otworu odpływu, bez płaskiej płyty 1,5 mm nad posadzką (zasłaniała ramkę) -> lam_safe tylko dla innych serii
            J.update({'find_drain': True, 'drain_tol': 1.0, 'cover': COVER[fam_], 'lam_safe': fam_ != 'Atla'})
        J.update(M['extra'])
        jobs[key] = J
    jf = os.path.join(OUT, '_jobs.json'); rf = os.path.join(OUT, '_pomiar.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'))
    print('Blender: %d brył…' % len(jobs), flush=True)
    subprocess.run([BLENDER, '-b', '--factory-startup', '--python', os.path.join(HERE, '10b_blender_brodzik.py'), '--', jf, rf], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    meas = json.load(open(rf, encoding='utf-8')); os.remove(jf); os.remove(rf)

    for key, M in models.items():
        r = meas.get(key, {}); files = []; m = M['m']
        if r.get('modified') or m['conv']:
            # poprawiona bryła albo źródło w calach -> tylko OBJ w cm (DWG/3DS z katalogu miałyby stary odpływ/wymiar/jednostki)
            src = os.path.join(OUT, key + '.obj') if r.get('modified') else m['obj']
            zp = os.path.join(OUT, key + '.obj.zip')
            with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                z.write(src, key + '.obj')
            files.append({'ext': 'OBJ', 'f': key + '.obj.zip', 'kb': os.path.getsize(zp) // 1024, 'zip': 1})
        else:
            for ext in ('dwg', 'obj', '3ds'):
                src = m['orig'] if ext == 'obj' else sibling(m['orig'], ext)
                if src and ext == 'obj':
                    zp = os.path.join(OUT, key + '.obj.zip')
                    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                        z.write(src, key + '.obj')
                    files.append({'ext': 'OBJ', 'f': key + '.obj.zip', 'kb': os.path.getsize(zp) // 1024, 'zip': 1})
                elif src:
                    shutil.copy2(src, os.path.join(OUT, key + '.' + ext))
                    files.append({'ext': ext.upper(), 'f': key + '.' + ext, 'kb': os.path.getsize(src) // 1024})
        if os.path.exists(os.path.join(OUT, key + '.obj')): os.remove(os.path.join(OUT, key + '.obj'))
        if os.path.exists(os.path.join(OUT, key + '.glb')):
            files.append({'ext': 'GLB', 'f': key + '.glb', 'kb': os.path.getsize(os.path.join(OUT, key + '.glb')) // 1024, 'view': 1})
        M['files'] = files
        if r.get('dims'):
            d = r['dims']; M['mdims'] = sorted(d[:2], reverse=True) + [d[2]]

    out = {}
    for ref, key in refs.items():
        M = models[key]
        if 'err' in meas.get(key, {}) or not any(f['ext'] == 'GLB' for f in M['files']): continue
        e = {'geo': GEO.get(M['fam'], ''), 'src': M['src'], 'dims': M.get('mdims') or M['dims'], 'files': M['files']}
        if ref in approx: e['approx'] = 1; e['from'] = approx[ref]
        if M['rule']: e['fix'] = 1
        notes = []
        if M['extra'].get('h_ext'): notes.append('obudowa przedłużona do wysokości produktu %s cm' % fnum(M['dims'][2]))
        if M['extra'].get('podbudowa'): notes.append('skorupa Grawello z podbudową EPS do wysokości %s cm' % fnum(M['dims'][2]))
        if M['extra'].get('stelaz'): notes.append('skorupa Zefir ze stelażem (2 szyny, 4 nogi) wg rysunku, wysokość %s cm' % fnum(M['dims'][2]))
        if not M['rule'] and M['m']['folder'] not in PANELS.values(): notes.append('odpływ jak w bryle katalogowej (brak rysunku dla tego kształtu)')
        if notes: e['note'] = '; '.join(notes)
        out[ref] = e
    if ONLY:                                     # dopisz do istniejącego spisu
        old = open(os.path.join(ROOT, 'assets', 'modele3d.js'), encoding='utf-8').read()
        old = json.loads(old[old.index('window.SP.cad = ') + 16:].rstrip().rstrip(';'))
        famof = {p['ref']: p['fam'] for p in prods}
        old = {r: e for r, e in old.items() if famof.get(r) not in ONLY}
        for r, e in old.items():
            if 'geo' not in e: old[r] = dict({'geo': GEO.get(famof.get(r), '')}, **e)
        old.update(out); out = old
        lg = json.load(open(os.path.join(HERE, 'modele3d_castorama_log.json'), encoding='utf-8'))
        lg['bryly'].update(meas); ometa = lg.get('orion')
    else:
        ometa = orion(prods, out)
    shutil.rmtree(TMP, ignore_errors=True)

    js = ('/* Modele 3D przypisane do indeksów Castoramy (klucz: EAN) — generuje _narzedzia/32_castorama_modele_3d.py (+10b, 10d)\n'
          '   z katalogu brył Schedpol 2021 (Atla = Caspar New, Lena New = Competia New, Vina = Medium, Luma = Zefir, Persena = Grawello,\n'
          '   Merida = Grando Plus, Panel Luma = panel Zefir, Minera = Etrusco), Solido 2025 ze STEP (Minera Plus) i bryły Regular Flow (Orion). Poprawione: wymiar produktu, odpływ wg rysunku\n'
          '   technicznego Castoramy, spód wg konstrukcji. Kolor nie zmienia bryły — warianty kolorystyczne wskazują na te same pliki. */\n'
          'window.SP = window.SP || {};\nwindow.SP.cad = ' + json.dumps(out, ensure_ascii=False) + ';\n')
    open(os.path.join(ROOT, 'assets', 'modele3d.js'), 'w', encoding='utf-8').write(js)
    json.dump({'bryly': lg['bryly'] if ONLY else meas, 'orion': ometa}, open(os.path.join(HERE, 'modele3d_castorama_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # --- pokrycie ---
    errs = {k: v for k, v in meas.items() if 'err' in v}
    by = collections.OrderedDict()
    for p in prods:
        s = by.setdefault(p['fam'], [0, 0, 0]); s[0] += 1
        if p['ref'] in out: s[1] += 1
        if p['ref'] in approx and p['ref'] in out: s[2] += 1
    print('\nPOKRYCIE (indeksy z modelem / wszystkie, w tym skalowane):')
    for fam, (n, k, a) in by.items(): print('  %-20s %3d / %3d   skalowane: %d' % (fam, k, n, a))
    print('  RAZEM %d / %d indeksów, unikalnych brył %d (+ Orion), poprawionych: %d, błędów Blendera: %d' % (
        len(out), len(prods), len(models), sum(1 for k in models if meas.get(k, {}).get('modified')), len(errs)))
    for k, v in errs.items(): print('  BŁĄD', k, v['err'], v.get('tb', '')[-300:])
    print('\nBEZ MODELU (%d):' % len(miss))
    for reason, ps in collections.Counter(r for p, r in miss).items():
        fams = sorted(set(p['fam'] for p, r in miss if r == reason))
        print('  %3d  %s — %s' % (ps, ', '.join(fams), reason))
    print('\nSKALOWANE:')
    for key, M in models.items():
        if M['size']: print('  %s <- %s (%d EAN)' % (key, M['src'], len(M['refs'])))
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print('\nassets/cad: %d plików, %.1f MB' % (len(os.listdir(OUT)), tot / 1048576))


if __name__ == '__main__':
    main()
