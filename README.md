# Strefa projektanta Schedpol — oferta w Castoramie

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
