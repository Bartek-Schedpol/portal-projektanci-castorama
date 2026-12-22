/* Wyszukiwarka portalu (22.12.2026) — część silnika, wspólna dla sieci. Zastępuje SP.search z data.js (generowanego), dodaje SP.suggest.
   Ładować po data.js / lm.js / aktualizacja-*.js, przed a.js.
   - bez polskich znaków i wielkości liter („bialy”, „odplyw”), odmiana („czarne brodziki”, „wanny”),
   - wymiar w dowolnym zapisie: 90x90, 90 x 90, 90×90, 90/90, 90*90, 90x90x3,5, także w mm (900x900) i w obu kolejnościach,
   - liczba do 3 cyfr = wymiar (nie przypadkowy fragment EAN), dłuższa = nr ref., EAN, kod dostawcy albo RAL,
   - technologia, RAL, nazwa z karty produktu; w wersjach EN/RO także słowa po angielsku i rumuńsku (te same tłumaczenia co na stronie: window.SP_TR). */
(function (SP) {
  if (!SP || !SP.products) return;

  function N(s) {
    return String(s == null ? '' : s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l')
      .replace(/[×✕]/g, 'x').replace(/(\d),(?=\d)/g, '$1.').replace(/(\d)\s*(?:cm|mm)(?![a-z])/g, '$1 ')
      .replace(/(\d)\s*(?:[x*\/]|na|by|pe)\s*(?=\d)/g, '$1x').replace(/[„”"'®™():;,]/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function rx(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function tr(s) { return window.SP_TR && s ? window.SP_TR(String(s)) : ''; }

  var STOP = {};
  'x cm mm i w z do na dla od pod the for with and in of cu si de la din pentru'.split(' ').forEach(function (w) { STOP[w] = 1; });
  /* słowa, których nie ma w danych, a ludzie ich używają → odpowiednik z katalogu (rdzenie bez polskich znaków) */
  var SYN = { bezow: ['kaszmir'], piaskow: ['kaszmir'], beige: ['kaszmir'], bej: ['kaszmir'], popielat: ['szar'], gray: ['szar'], narozn: ['polokragl', 'pieciokat'],
    corner: ['polokragl', 'pieciokat'], colt: ['polokragl', 'pieciokat'], tub: ['wann'], bath: ['wann'], bathtub: ['wann'], drain: ['odplyw'], tray: ['brodzik'],
    round: ['polokragl'], semicirc: ['polokragl'], negr: ['czarn'], neagr: ['czarn'],
    kamien: ['struktur'], stone: ['struktur'], struktur: ['kamien'] };     // to samo wykończenie: „kamień” w LM, „strukturalny” w Castoramie

  /* ---------- indeks (budowany przy pierwszym szukaniu — tłumaczenia muszą być już wczytane) ---------- */
  var IDX = null, VOC = null;
  function build() {
    if (IDX) return IDX;
    IDX = SP.products.map(function (p) {
      var title = SP.titleOf ? SP.titleOf(p) : '';
      var h = p.h != null && p.h !== '' ? 'x' + p.h : '';
      var dims = (p.a != null && p.b != null ? p.a + 'x' + p.b + h + ' ' + p.b + 'x' + p.a + h : (p.a != null ? String(p.a) : '')) + (p.h != null ? ' ' + p.h : '');
      var words = [title, p.s, p.fam, p.cat, SP.catLabel(p.cat), p.tech, p.tn, p.shape, p.c, p.ver, p.brand];
      var txt = words.concat([p.ce, p.ral, p.t, p.sup, dims], words.map(tr));
      return { p: p, t: ' ' + N(txt.join(' | ')) + ' ', d: ' ' + N(dims) + ' ', ref: String(p.ref), ean: String(p.ean || ''), sup: N(p.sup || '') };
    });
    return IDX;
  }

  function numTest(t) {
    var num = parseFloat(t), whole = new RegExp('(^|[^\\d.])' + rx(t) + '(?![\\d.])');
    var mm = /^\d{3,4}$/.test(t) && num >= 400 ? new RegExp('(^|[^\\d.])' + rx(String(num / 10)) + '(?![\\d.])') : null;
    return function (x) {
      if (whole.test(x.t) || (mm && mm.test(x.d))) return true;
      if (t.length >= 3 && x.ref.indexOf(t) === 0) return true;
      if (t.length >= 4 && x.sup.indexOf(t) === 0) return true;
      return /^\d{5,}$/.test(t) && (x.ref.indexOf(t) !== -1 || x.ean.indexOf(t) !== -1);
    };
  }
  function dimTest(t) {
    var a = t.split('x');
    if (parseFloat(a[0]) >= 400 && parseFloat(a[1]) >= 400) t = a.map(function (v) { return String(parseFloat(v) / 10); }).join('x');     // milimetry
    var re = new RegExp('(^|[^\\d.])' + rx(t));       // początek wymiaru: „80x12” w trakcie pisania znajduje 80x120, ale „70x90” nie znajduje 170x90
    return function (x) { return re.test(x.d) || x.t.indexOf(' ' + t + ' ') !== -1; };
  }
  function wordTests(t) {                              // kolejno: całe słowo (albo synonim) → rdzeń bez końcówki
    var list = [t], n = t.length;
    if (n >= 5) list.push(t.slice(0, -1));
    if (n >= 7) list.push(t.slice(0, -2));
    var syn = [];
    Object.keys(SYN).forEach(function (k) { if (t.indexOf(k) === 0) syn = syn.concat(SYN[k]); });
    return list.map(function (w) { return function (x) { return [w].concat(syn).some(function (v) { return x.t.indexOf(v) !== -1; }); }; });
  }
  function terms(q) {
    return N(q).split(' ').filter(function (t) { return t && !STOP[t]; }).map(function (t) { return t.replace(/^(\d+(?:\.\d+)?)x$/, '$1'); });
  }
  function testFor(t) {                                // null = słowo nie pasuje do żadnego produktu
    var list = /^\d+(?:\.\d+)?(?:-\d+)?(?:x[\d.\-]+)+$/.test(t) ? [dimTest(t)] : /^\d+(?:\.\d+)?$/.test(t) ? [numTest(t)] : wordTests(t);
    for (var i = 0; i < list.length; i++) if (IDX.some(list[i])) return list[i];
    return null;
  }

  SP.search = function (q) {
    build();
    var ts = terms(q);
    if (!ts.length) return SP.products.slice();
    var fs = ts.map(testFor);
    if (fs.some(function (f) { return !f; })) return [];
    return IDX.filter(function (x) { return fs.every(function (f) { return f(x); }); }).map(function (x) { return x.p; });
  };

  /* ---------- podpowiedzi przy braku wyników ---------- */
  function dist(a, b) {                                // odległość edycyjna z przestawieniem sąsiednich liter („balnas” → „balans”)
    var d = [], i, j;
    for (i = 0; i <= a.length; i++) { d[i] = [i]; }
    for (j = 0; j <= b.length; j++) d[0][j] = j;
    for (i = 1; i <= a.length; i++) for (j = 1; j <= b.length; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
    }
    return d[a.length][b.length];
  }
  function vocab() {
    if (VOC) return VOC;
    VOC = {};
    SP.products.forEach(function (p) {
      var w = [p.s, p.fam, p.cat, p.tech, p.shape, p.c, p.brand];
      w.concat(w.map(tr)).join(' ').split(/[\s\/·,()]+/).forEach(function (o) { var k = N(o); if (k.length >= 4 && !/\d/.test(k) && !VOC[k]) VOC[k] = o; });
    });
    return VOC;
  }
  function nice(t) { return t.replace(/x/g, ' × ').replace(/\./g, ','); }
  /* zwraca { slowa: [{q, l, n}], rozmiary: [{q, l, n}] } — gotowe frazy, które na pewno coś znajdą */
  SP.suggest = function (q) {
    build();
    var ts = terms(q), out = { slowa: [], rozmiary: [] }, fixed = false;
    if (!ts.length) return out;
    var disp = ts.map(function (t) {                   // literówki
      if (/^\d/.test(t) || testFor(t) || t.length < 4) return t;
      var best = null, bd = t.length <= 5 ? 2 : 3;     // dopuszczalne: 1 błąd w krótkim słowie, 2 w dłuższym
      Object.keys(vocab()).forEach(function (k) { if (k.length < t.length - 2) return; var d = Math.min(dist(t, k), k.length > t.length + 1 ? dist(t, k.slice(0, t.length)) : 9); if (d < bd) { bd = d; best = k; } });
      if (best) { fixed = true; return VOC[best]; }
      return t;
    });
    var show = function (a) { return a.map(function (t) { return /^\d+(\.\d+)?x/.test(t) ? nice(t) : t; }).join(' '); };
    if (fixed) { var q1 = disp.join(' '), n1 = SP.search(q1).length; if (n1) out.slowa.push({ q: q1, l: show(disp), n: n1 }); }

    var di = -1; disp.forEach(function (t, i) { if (di < 0 && /^\d+(\.\d+)?x\d+(\.\d+)?/.test(t)) di = i; });
    var known = disp.filter(function (t, i) { return i !== di && testFor(N(t)); });
    if (di >= 0 && !out.slowa.length) {                // najbliższe rozmiary przy tych samych pozostałych słowach
      var m = disp[di].split('x').map(parseFloat), a = m[0], b = m[1];
      if (a >= 400 && b >= 400) { a /= 10; b /= 10; }
      var hi = Math.max(a, b), lo = Math.min(a, b), seen = {};
      (known.length ? SP.search(known.join(' ')) : SP.products).forEach(function (p) {
        if (typeof p.a !== 'number' || typeof p.b !== 'number') return;
        var H = Math.max(p.a, p.b), L = Math.min(p.a, p.b), k = L + 'x' + H;
        var o = seen[k] = seen[k] || { l: L + ' × ' + H + ' cm', d: Math.abs(H - hi) + Math.abs(L - lo), q: known.concat([k]).join(' '), n: 0 };
        o.n++;
      });
      out.rozmiary = Object.keys(seen).map(function (k) { return seen[k]; }).filter(function (o) { return o.d <= 40; })
        .sort(function (x, y) { return x.d - y.d; }).slice(0, 4);
      if (out.rozmiary.length && !out.rozmiary[0].d) { out.slowa = [out.rozmiary[0]]; out.rozmiary = []; }      // rozmiar jest, przeszkadza inne słowo
    }
    if (!out.slowa.length && !out.rozmiary.length && disp.length > 1) {      // pomiń słowo, które blokuje wynik
      disp.forEach(function (t, i) {
        var rest = disp.filter(function (x, k) { return k !== i; }), n = SP.search(rest.join(' ')).length;
        if (n && n < SP.products.length && out.slowa.length < 3) out.slowa.push({ q: rest.join(' '), l: show(rest), n: n });
      });
    }
    return out;
  };
})(window.SP);
