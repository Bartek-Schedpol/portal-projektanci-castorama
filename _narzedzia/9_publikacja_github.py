# -*- coding: utf-8 -*-
"""Przygotowanie publicznej wersji makiety A „Biblioteka” do repozytorium GitHub (GitHub Pages).

Portal Castorama (26.11.2026). Kopiuje z „20. Castorama - Portal\\portal” do folderu repozytorium tylko to, co potrzebne makiecie A:
  a-biblioteka/, karta/, assets/ (dane, ikony, fonty, zdjęcia, rysunki, znaki, karty PDF), _narzedzia/ (bez tego skryptu nie zmienia się nic)
Pomija: opracowanie (index.html, PDF), koncepcje B i C, zrzuty ekranów.
W a-biblioteka/index.html włącza tryb SPP_SOLO (pasek prezentera bez linków do opracowania i koncepcji B/C).

Użycie:  python 9_publikacja_github.py  [folder_repo]
Domyślny folder repo: "20. Castorama - Portal\\github-portal-castorama" (repo Bartek-Schedpol/portal-projektanci-castorama).
Potem: git add -A, commit, push — TYLKO po „Tak, publikuj” użytkownika.
"""
import os, sys, io, re, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
DST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(SRC), "github-portal-castorama")

DIRS = ["v2", "en", "a-biblioteka", "karta", "assets/fonts", "assets/img", "assets/znaki", "assets/karty", "assets/dokumenty", "assets/akademia", "assets/cad", "_narzedzia"]
FILES = ["assets/data.js", "assets/glebokosc.js", "assets/bokmapa.js", "assets/filmy.js", "assets/modele3d.js", "assets/packshoty.js", "assets/rysunki.js", "assets/dokumenty.js", "assets/icons.js", "assets/proto.js", "assets/staty.js", "assets/tytul.js", "assets/szukaj.js", "assets/rozmiary.js", "assets/i18n.js", "assets/i18n-en.js",
         "assets/logo.svg", "assets/logo-white.svg", "assets/img-manifest.json"]
SKIP = ("__pycache__", ".tmp", "Thumbs.db", "_audyt_odplyw", "_kontrola_3d")   # arkusze audytu tylko lokalnie

INDEX = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow">
<title>Strefa projektanta Schedpol</title>
<script>/* wersja językowa: zapamiętany wybór, inaczej język przeglądarki — pl → v2, pozostałe → en */
(function(){var k;try{k=localStorage.getItem('sp-lang')}catch(e){}
if(!k){var l=(navigator.language||'pl').toLowerCase();k=l.indexOf('pl')===0?'pl':'en'}
location.replace(({pl:'v2',en:'en'}[k]||'v2')+'/index.html'+location.hash)})();</script>
<noscript><meta http-equiv="refresh" content="0; url=v2/index.html"></noscript>
</head>
<body><p><a href="v2/index.html">Polski</a> · <a href="en/index.html">English</a></p></body>
</html>
"""

README = """# Strefa projektanta Schedpol — oferta w Castoramie

Portal dla architektów i projektantów: wyszukiwarka po kodzie EAN (na castorama.pl „Kod produktu”) i kodzie Schedpol,
katalog z filtrami (seria, kształt, wymiar, kolor, dostępność), karta produktu z plikami do pobrania, Centrum plików z paczkami serii,
teczka plików, Akademia oraz karty produktów PDF (A4) dla 192 indeksów Schedpol w ofercie Castoramy.

**Adres:** https://bartek-schedpol.github.io/portal-projektanci-castorama/

> Ceny i dostępność produktów: w Castoramie. Zdjęcia aranżacyjne są wizualizacjami poglądowymi.

## Struktura

| Folder | Zawartość |
|---|---|
| `a-biblioteka/` | aplikacja portalu (HTML/CSS/JS bez frameworków, router na hashach) |
| `v2/`, `en/` | strony PL i EN (EN generowane z PL: `_narzedzia/19_wersje_jezykowe.py`) |
| `karta/` | szablon karty produktu A4 — podgląd: `karta/index.html?ref=<EAN>` |
| `assets/data.js` | 192 indeksy i 12 serii (`_narzedzia/30_castorama_dane.py` z przeglądu oferty Castorama 2026.07) |
| `assets/packshoty.js`, `assets/rysunki.js` | zdjęcia i rysunki techniczne indeksów |
| `assets/modele3d.js`, `assets/cad/` | modele 3D (DWG/OBJ/GLB) |
| `assets/dokumenty.js`, `assets/dokumenty/` | karta gwarancyjna Stabilsafe i instrukcje montażu przypisane do indeksów |
| `assets/filmy.js`, `assets/akademia/` | filmy YouTube Schedpol, przegląd oferty i prezentacja |
| `assets/karty/` | karty produktów PDF |
| `assets/znaki/` | logo Schedpol, znak Castoramy, znaki gwarancji |
| `_narzedzia/` | skrypty Pythona do odświeżenia danych, zasobów i kart (wymagają materiałów źródłowych spoza repozytorium) |

© SCHEDPOL Sp. z o.o. Materiały produktowe (zdjęcia, rysunki, opisy) są własnością Schedpol i nie podlegają licencji open source.
Znak Castorama należy do jego właściciela i jest użyty za zgodą. Zdjęcie na stronie startowej: licencja Freepik.
"""


LANG_DETECT = """<script>/* pierwsze wejście: język przeglądarki (pl → ta strona, pozostałe → en/); zapamiętany wybór ma pierwszeństwo */
(function(){try{if(localStorage.getItem('sp-lang'))return;}catch(e){return;}var l=(navigator.language||'pl').toLowerCase();
if(l.indexOf('pl')===0)return;location.replace('en/index.html'+location.hash);})();</script>"""

STUB = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<title>Strefa projektanta Schedpol</title>
<script>location.replace('../%s'+location.search+location.hash);</script>
<noscript><meta http-equiv="refresh" content="0; url=../%s"></noscript></head>
<body><p><a href="../%s">Strefa projektanta Schedpol</a></p></body></html>
"""


def root_pl():
    """26.11.2026: wersja PL w katalogu głównym (adres bez „v2/”) — kopia v2/*.html z poprawionymi ścieżkami;
    v2/*.html w repozytorium = przekierowania (stare linki działają), v2/hero.jpg zostaje (używa go też en/)."""
    for f in ("index.html", "podstrony.html"):
        t = io.open(os.path.join(SRC, "v2", f), encoding="utf-8").read()
        t = t.replace("../assets/", "assets/").replace("../a-biblioteka/", "a-biblioteka/")
        t = t.replace("url(hero-castorama-3.jpg)", "url(v2/hero-castorama-3.jpg)").replace('src="hero-castorama-3.jpg"', 'src="v2/hero-castorama-3.jpg"')
        t = t.replace('<script src="assets/data.js', '<script>window.SP_UP = "";</script>\n<script src="assets/data.js', 1)
        if f == "index.html":
            t = t.replace("</title>", "</title>\n" + LANG_DETECT, 1)
        io.open(os.path.join(DST, f), "w", encoding="utf-8", newline="").write(t)
    a = os.path.join(DST, "a-biblioteka", "index.html")
    t = io.open(a, encoding="utf-8").read().replace("../v2/podstrony.html", "../podstrony.html").replace("../v2/index.html", "../index.html")
    io.open(a, "w", encoding="utf-8", newline="").write(t)


def ign(d, names):
    return [n for n in names if n in SKIP or n.endswith(SKIP)]


def main():
    os.makedirs(DST, exist_ok=True)
    for d in DIRS + ["assets"]:                          # wyczyść tylko to, czym zarządza skrypt (zostaje .git)
        p = os.path.join(DST, d)
        if d != "assets" and os.path.isdir(p):
            shutil.rmtree(p)
    for d in DIRS:
        shutil.copytree(os.path.join(SRC, d), os.path.join(DST, d), ignore=ign)
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(DST, f)), exist_ok=True)
        shutil.copy2(os.path.join(SRC, f), os.path.join(DST, f))
    a = os.path.join(DST, "a-biblioteka", "v1.html")   # portal Castorama: bez V1 (a-biblioteka/index.html = przekierowanie na V2)
    s = io.open(a, encoding="utf-8").read() if os.path.exists(a) else "SPP_SOLO"
    if "SPP_SOLO" not in s:
        s = re.sub(r'(<script src="\.\./assets/proto\.js[^"]*"></script>)', r'<script>window.SPP_SOLO = 1;</script>\n\1', s, count=1)
        if "SPP_SOLO" not in s:                         # odnośnik może mieć ?v=… — bez trybu SOLO nie publikujemy
            sys.exit("BŁĄD: nie znaleziono odnośnika do proto.js — tryb SOLO nie został włączony")
    if os.path.exists(a): io.open(a, "w", encoding="utf-8", newline="").write(s)
    root_pl()                                           # 26.11.2026: PL w katalogu głównym (bez v2/ w adresie)
    shutil.rmtree(os.path.join(DST, "v2"), ignore_errors=True)   # 15.12.2026: bez v2/ na serwerze — PL w katalogu głównym, zdjęcia hero w assets/img
    io.open(os.path.join(DST, "README.md"), "w", encoding="utf-8", newline="\n").write(README)
    io.open(os.path.join(DST, ".nojekyll"), "w").write("")
    io.open(os.path.join(DST, ".gitignore"), "w", encoding="utf-8").write("__pycache__/\n*.tmp\nThumbs.db\n")
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(DST) if ".git" not in r for f in fs)
    print("Gotowe: %s  (%.1f MB)" % (DST, size / 1e6))


if __name__ == "__main__":
    main()
