/* Filmy z oficjalnego kanału YouTube SCHEDPOL (youtube.com/@schedpol) — ID sprawdzone przez oEmbed 19.11.2026.
   Portal Castorama (26.11.2026): Akademia jak w portalu LM (decyzja użytkownika); usunięty film Ipsilon z leroymerlin.pl,
   fams przepięte na serie Castoramy (Balans→Minera, zintegrowane→Lena New/Vina/Merida/Persena, Nośnik→nośniki).
   26.11.2026 (decyzja użytkownika): tylko filmy o produktach Schedpol dostępnych w Castoramie + poradnik i filmy o firmie;
   27.11.2026: przywrócone filmy o montażu brodzików kompozytowych i zintegrowanych (Stabilsound / Stabilsound Plus) — decyzja użytkownika.
   Usunięte: Wall Comfort, obudowy, najazd, zestaw naprawczy.
   Pominięte wcześniej: tytuły z twierdzeniami do korekty EmpCo
   („Antibac”, „idealne wygłuszenie”, „najwyższe właściwości izolacyjne”, „ekstremalnie wytrzymały”, DIN 51097),
   serie spoza oferty LM (Etrusco, Medium, Protos, Stabilsound…).
   Pola: id, t (tytuł z YouTube), kind, g (grupa w Akademii), y (rok), fams (serie w portalu), cats (kategorie — film ogólny), short (pionowy 9:16). */
window.SP = window.SP || {};
window.SP.ytChannel = 'https://www.youtube.com/@schedpol';
window.SP.videos = [
  { id: 'Pi-RpbXVFWk', t: 'Docinanie brodzika kompozytowego bez bałaganu! Zobacz, jakie to proste!', kind: 'Montaż', g: 'brodziki', y: 2026, fams: ['Minera'] },
  { id: 'NgdrtUwx9ic', t: 'Montaż i docinanie brodzika kompozytowego w technologii STABILSOUND PLUS® | Schedpol', kind: 'Montaż · technologia Stabilsound Plus', g: 'brodziki', y: 2021, fams: ['Minera'] },
  { id: 'H92RaxaBTNI', t: 'Montaż brodzika STABILSOUND PLUS® na nośniku z podcięciem panelu | SCHEDPOL®', kind: 'Montaż · technologia Stabilsound Plus', g: 'brodziki', y: 2022, fams: ['Lena New', 'Vina', 'Merida', 'Persena'] },
  { id: 'X-IB6cWoc5Q', t: 'STABILNE BRODZIKI WYSOKIE – DOCINANE NA WYMIAR! ŁATWY MONTAŻ BEZ PODKUWANIA - SCHEDPOL', kind: 'Prezentacja · brodziki wysokie', g: 'brodziki', y: 2023 },
  { id: 'hZ-liL5so1U', t: 'Brodziki w technologii STABILSOUND® - cechy innowacyjnego brodzika. | Schedpol', kind: 'Prezentacja · technologia Stabilsound', g: 'brodziki', y: 2022 },
  { id: '7ZoJDkV-WTA', t: 'Brodziki kompozytowe do nowoczesnych łazienek | SCHEDPOL® | Stabilsound Plus®', kind: 'Prezentacja · technologia Stabilsound Plus', g: 'brodziki', y: 2021 },
  { id: 'MroB--d6IdE', t: 'Montaż odpływu liniowego Schedpol bezkołnierzowego w podłodze – krok po kroku', kind: 'Montaż', g: 'odplywy', y: 2026, cats: ['odpływ liniowy'] },
  { id: '_cToQnNQMiA', t: 'Montaż odpływu liniowego | SCHEDPOL®', kind: 'Montaż', g: 'odplywy', y: 2019, cats: ['odpływ liniowy'] },
  { id: '2P3OgAbFNtA', t: 'Prosty montaż nośnika do wanien prostokątnych | SCHEDPOL®', kind: 'Montaż', g: 'wanny', y: 2022, fams: ['Nośnik do wanien'] },
  { id: '2bKzwbdqJ9k', t: 'Nośnik stabilizujący - trwała zabudowa wanien prostokątnych', kind: 'Montaż', g: 'wanny', y: 2018, fams: ['Nośnik do wanien'] },
  { id: 'eXR4nlPoDv8', t: 'Jak bardzo wytrzymały jest Nośnik do wanien kąpielowych? Szybki test!', kind: 'Prezentacja', g: 'wanny', y: 2018, fams: ['Nośnik do wanien'] },
  { id: 'kbgA3BYcQis', t: 'Nośnik uniwersalny do wanien prostokątnych akrylowych i stalowych', kind: 'Montaż', g: 'wanny', y: 2012, fams: ['Nośnik do wanien'] },
  { id: 'TaaInRD35lM', t: 'Nośnik uniwersalny do wanien półokrągłych | Schedpol®', kind: 'Montaż', g: 'wanny', y: 2012, fams: ['Nośnik do wanien'] },
  { id: '8f6ZambCwZc', t: 'Jaki brodzik wybrać do łazienki marzeń? Poradnik', kind: 'Poradnik', g: 'serwis', y: 2018 },
  { id: '-dXUx7hlCXg', t: 'Schedpol - Poznaj nas!', kind: 'O firmie', g: 'firma', y: 2025 },
  { id: '9e9Rp8cNWB0', t: 'SCHEDPOL FIRMA 2021', kind: 'O firmie', g: 'firma', y: 2021 }
];
window.SP.videoGroups = [
  { k: 'brodziki', l: 'Montaż brodzików' }, { k: 'odplywy', l: 'Odpływy liniowe' }, { k: 'wanny', l: 'Nośniki do wanien' },
  { k: 'serwis', l: 'Poradniki' }, { k: 'firma', l: 'O firmie' }
];
/* prezentacje i katalog do Akademii — pliki w assets/akademia/ (ok = gotowe do publikacji) */
window.SP.academyDocs = [
  { k: 'przeglad', t: 'Przegląd oferty Castorama', d: 'Brodziki, odpływy liniowe i nośniki Schedpol w ofercie Castoramy — serie, wymiary, kolory i kody EAN. Wydanie 07.2026 · PDF, 12 stron, 9 MB.',
    f: 'Przeglad-oferty-Castorama_2026.07.pdf', ok: true },
  { k: 'prezentacja', kind: 'Prezentacja PDF', t: 'Prezentacja Schedpol dla Castoramy', d: 'Schedpol dla Castoramy: firma, współpraca, technologie brodzików i oferta. Wydanie 05.2026 · PDF, 56 slajdów, 10 MB.',
    f: 'Prezentacja-Castorama_2026.05.pdf', ok: true }
];
