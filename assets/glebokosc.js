/* Głębokość brodzików (pole p.gl, wiersz „Głębokość” w tabeli danych i na karcie PDF) — 04.12.2026, wzorem portalu LM.
   Źródło: rysunki techniczne (assets/img/rys) — wymiar od górnej krawędzi do dna przy odpływie.
   Brodziki bezrantowe (Minera, Minera Plus): spadek dna w % zamiast głębokości (decyzja użytkownika).
   Wartość dla serii (fam); Lena New zależy od wysokości (12 cm → 2,5 cm, 14 cm → 3 cm); wyjątek dla indeksu: REF[EAN] = "…". */
(function (SP) {
  var FAM = {
    "Minera": "2% spadu",        // bezrantowy
    "Minera Plus": "2% spadu",   // bezrantowy
    "Atla": "2,5 cm",
    "Vina": "6 cm",
    "Merida": "7 cm",
    "Luma": "12 cm",
    "Persena": "12 cm"
  };
  var LENA = { "12": "2,5 cm", "14": "3 cm" };
  var REF = {};
  SP.products.forEach(function (p) {
    if (p.cat !== 'brodzik') return;
    var v = REF[p.ref] || (p.fam === 'Lena New' ? LENA[String(p.h)] : FAM[p.fam]);
    if (v) p.gl = v;
  });
})(window.SP);
