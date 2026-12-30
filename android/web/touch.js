/*
 * Ritocchi per il touch (app Android).
 *
 * 1. Menu a tendina senza tastiera: i selectbox di Streamlit hanno un campo
 *    di ricerca; su telefono toccarli aprirebbe anche la tastiera, che copre
 *    metà dell'elenco. Con inputmode="none" si apre solo l'elenco.
 * 2. Tastiera aperta: il campo in cui si scrive torna al centro dello schermo.
 * 3. Grafici: con il tocco Plotly mostra il dettaglio ma non lo toglie più
 *    (non esiste "mouse fuori"). Lo nascondiamo dopo qualche secondo o
 *    quando si tocca altrove.
 */
(function () {
  "use strict";

  // ---------------------------------------------------------------- tastiera

  function patchSelectInputs() {
    document
      .querySelectorAll(
        '[data-testid="stSelectbox"] input:not([inputmode="none"]),' +
        '[data-testid="stMultiSelect"] input:not([inputmode="none"]),' +
        'input[role="combobox"]:not([inputmode="none"])'
      )
      .forEach(function (input) {
        input.setAttribute("inputmode", "none");
      });
  }

  // Un solo controllo per fotogramma, anche se Streamlit cambia mille nodi.
  var patchScheduled = false;
  function schedulePatch() {
    if (patchScheduled) return;
    patchScheduled = true;
    requestAnimationFrame(function () {
      patchScheduled = false;
      patchSelectInputs();
    });
  }

  function watchSelects() {
    patchSelectInputs();
    new MutationObserver(schedulePatch).observe(document.documentElement, {
      childList: true,
      subtree: true,
    });
  }

  if (document.documentElement) watchSelects();
  else document.addEventListener("DOMContentLoaded", watchSelects);

  // Aprendo la tastiera la pagina si accorcia (adjustResize) e il campo può
  // finire sul bordo o sotto la barra: lo si riporta al centro. Vale anche nei
  // popup e passando da un campo all'altro a tastiera già aperta.
  var centerTimer = null;
  function centerField() {
    clearTimeout(centerTimer);
    // Un attimo di attesa: la tastiera finisce di salire (più ridimensionamenti).
    centerTimer = setTimeout(function () {
      var field = document.activeElement;
      if (!field || !field.matches('input:not([inputmode="none"]):not([type="checkbox"]):not([type="radio"]):not([type="file"]), textarea')) return;
      field.scrollIntoView({ behavior: "smooth", block: "center" });
    }, 180);
  }

  document.addEventListener("focusin", centerField);
  var lastHeight = window.innerHeight;
  window.addEventListener("resize", function () {
    // Solo quando lo schermo si accorcia: chiudendo la tastiera non si muove.
    if (window.innerHeight < lastHeight) centerField();
    lastHeight = window.innerHeight;
  });

  // ---------------------------------------------------------------- grafici

  var HOVER_TIMEOUT_MS = 2500;
  var timers = new WeakMap();

  function hideHover(plot) {
    var drag = plot.querySelector(".nsewdrag") || plot;
    drag.dispatchEvent(new MouseEvent("mouseout", { bubbles: true }));
    plot.querySelectorAll(".hoverlayer > *").forEach(function (node) {
      node.remove();
    });
  }

  document.addEventListener(
    "touchend",
    function (event) {
      var plot = event.target.closest && event.target.closest(".js-plotly-plot");
      if (!plot) return;
      clearTimeout(timers.get(plot));
      timers.set(plot, setTimeout(function () { hideHover(plot); }, HOVER_TIMEOUT_MS));
    },
    { passive: true }
  );

  document.addEventListener(
    "touchstart",
    function (event) {
      // Solo i grafici che stanno davvero mostrando un dettaglio.
      document.querySelectorAll(".js-plotly-plot .hoverlayer").forEach(function (layer) {
        if (!layer.firstChild) return;
        var plot = layer.closest(".js-plotly-plot");
        if (plot && !plot.contains(event.target)) hideHover(plot);
      });
    },
    { passive: true }
  );
})();
