/* 15.12.2026: nazwa sieci na końcu tytułu karty przeglądarki (zakładki, skróty na pulpicie): „… - Castorama”.
   Odpowiednik bloku z assets/siec.js portalu LM; i18n.js tłumaczy część przed dopiskiem. Ładowany w <head> zaraz po <title>. */
(function () {
  var SUF = ' - Castorama';
  window.SIEC_SUF = SUF;
  function fix() { var t = document.title; if (t && t.slice(-SUF.length) !== SUF) document.title = t + SUF; }
  fix();
  var el = document.querySelector('title');
  if (el && window.MutationObserver) new MutationObserver(fix).observe(el, { childList: true, characterData: true, subtree: true });
})();
