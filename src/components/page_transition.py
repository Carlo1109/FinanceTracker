"""
Passaggio tra pagine più fluido (PC e telefono).

Cambiando pagina Streamlit lascia la pagina vecchia a schermo mentre
disegna la nuova un pezzo alla volta: per un attimo si vedono le due
mescolate, e la scheda in basso diventa "attiva" solo alla fine.

Questo piccolo script (st.components.v2, nessun iframe, nessun dato verso
Python) appena si tocca un link di pagina:
- evidenzia subito la scheda toccata, e tiene accesa quella della pagina
  aperta anche nei cambi da codice e col tasto indietro;
- mette la classe ``ft-page-leaving`` su <html>: il CSS dissolve in fretta
  la pagina vecchia, mentre quella nuova compare con la sua dissolvenza;
- toglie la classe quando la pagina vecchia è sparita del tutto
  (o dopo qualche secondo, per sicurezza).
Funziona anche per i cambi di pagina da codice (st.switch_page).

Qui c'è anche il riscontro al tocco (classe ``ft-pressed``, stile in
refresh.py e nei componenti): è lo script caricato una volta sola per tutta
l'app.

E l'animazione di caricamento di import e backup (stile «ft-busy» in refresh.py):
sul telefono Python, mentre lavora, non riesce ad aggiornare lo schermo,
quindi st.spinner non compare mai e l'attesa va mostrata da qui.
"""

from __future__ import annotations

import html
from uuid import uuid4

import streamlit as st

from src.utils.st_compat import ensure_component_runtime


_JS = r"""
export default function (component) {
  const { parentElement } = component;
  if (parentElement) parentElement.style.display = "none";
  if (window.__ftPageFx) return;
  window.__ftPageFx = true;

  const root = document.documentElement;
  const SAFETY_MS = 8000;
  let timer = null;
  let startedAt = 0;
  let sawStale = false;

  // Scheda accesa della barra in basso: decisa solo qui, dall'indirizzo
  // della pagina (prima la decideva anche Python, e se la sua risposta
  // arrivava tardi restava accesa la scheda di prima). Regola CSS e non
  // classe: Streamlit ridisegna i link e una classe sparirebbe.
  const tabStyle = document.createElement("style");
  tabStyle.id = "ft-tab-active-style";
  document.head.appendChild(tabStyle);
  let litHref = null;

  function markTab(href) {
    if (href === litHref) return;
    litHref = href;
    const target = `.st-key-ft_mobile_tabbar [data-testid="stPageLink"] a[href="${CSS.escape(href)}"]`;
    tabStyle.textContent = `
      ${target} { background: rgba(var(--ft-accent-rgb), 0.14) !important; border-color: transparent !important; }
      ${target} [data-testid="stIconMaterial"] { color: var(--ft-accent-strong) !important; }
      ${target} [data-testid="stMarkdownContainer"] p { color: var(--ft-accent-strong) !important; }
    `;
  }

  // La scheda il cui link porta alla pagina aperta adesso.
  function syncTab() {
    const links = document.querySelectorAll('.st-key-ft_mobile_tabbar [data-testid="stPageLink"] a[href]');
    for (const link of links) {
      // Home ha href vuoto: per il browser varrebbe «la pagina attuale».
      let path;
      try { path = new URL(link.getAttribute("href") || "./", document.baseURI).pathname; } catch (error) { continue; }
      if (path === location.pathname) { markTab(link.getAttribute("href")); return; }
    }
  }

  function stop() {
    root.classList.remove("ft-page-leaving");
    clearTimeout(timer);
    clearTimeout(quietStopTimer);
  }

  // Titolo della pagina aperta: quando cambia, la pagina nuova sta arrivando.
  const pageTitle = () => {
    const el = document.querySelector('[data-testid="stMain"] h1');
    return el && !el.closest('[data-stale="true"]') ? el.textContent.trim() : "";
  };
  let leavingTitle = "";
  let quietStopTimer = null;

  function start() {
    leavingTitle = pageTitle();
    root.classList.add("ft-page-leaving");
    startedAt = performance.now();
    sawStale = false;
    clearTimeout(timer);
    timer = setTimeout(stop, SAFETY_MS);
  }


  // Riscontro al tocco: l'elemento premuto prende «ft-pressed» per un attimo
  // (si vede anche con un tocco veloce). Dentro i componenti con stile proprio
  // (lista movimenti, calendario) lo si trova con composedPath.
  const PRESSABLE = '[data-testid="stPageLink"] a, .ft-kpi.is-clickable, .ft-cat-row.is-clickable, .ft-special-row.is-clickable, .ml-row, .ftc .cal .day:not(.empty)';
  let pressed = null;
  let pressTimer = null;
  const release = () => { if (pressed) pressed.classList.remove("ft-pressed"); pressed = null; };
  document.addEventListener("pointerdown", (event) => {
    const target = event.composedPath().find((node) => node.matches && node.matches(PRESSABLE));
    if (!target) return;
    release();
    clearTimeout(pressTimer);
    pressed = target;
    target.classList.add("ft-pressed");
    pressTimer = setTimeout(release, 320);
  }, { capture: true, passive: true });
  // Era l'inizio di uno scorrimento, non un tocco: niente effetto.
  document.addEventListener("pointercancel", release, { capture: true, passive: true });

  // Barra di scorrimento della pagina: su alcuni telefoni occupa qualche
  // pixel a destra e le card si restringono. La sua larghezza va in
  // --ft-scrollbar-w, così barra in basso e «Torna su» restano allineate.
  let observedMain = null;
  const scrollbarObserver = new ResizeObserver(() => {
    if (!observedMain) return;
    const width = Math.max(0, observedMain.offsetWidth - observedMain.clientWidth);
    root.style.setProperty("--ft-scrollbar-w", width + "px");
  });
  function watchMain() {
    const main = document.querySelector('[data-testid="stMain"]');
    if (!main || main === observedMain) return;
    if (observedMain) scrollbarObserver.unobserve(observedMain);
    observedMain = main;
    scrollbarObserver.observe(main);
  }
  watchMain();

  // Campo appena scritto e tocco immediato su un'altra pagina: uscendo dal
  // campo Streamlit rieseguiva la pagina di prima e il cambio andava perso
  // (barra su Home, pagina ferma). Il campo resta attivo e sparisce con la
  // sua pagina: quel testo non inviato si sarebbe perso comunque.
  document.addEventListener("mousedown", (event) => {
    if (event.target.closest && event.target.closest('[data-testid="stPageLink"] a[href]')) event.preventDefault();
  }, true);

  // Tocco su un link di pagina (menu del PC, barra in basso del telefono).
  document.addEventListener("click", (event) => {
    const link = event.target.closest ? event.target.closest('[data-testid="stPageLink"] a[href]') : null;
    if (!link) return;
    let url;
    // Home ha href vuoto: link.href varrebbe «la pagina attuale» e il tocco verrebbe ignorato.
    try { url = new URL(link.getAttribute("href") || "./", document.baseURI); } catch (error) { return; }
    if (url.origin !== location.origin || url.pathname === location.pathname) return;
    markTab(link.getAttribute("href"));
    start();
  }, true);

  // Cambio di pagina da codice (es. dalla Home a Movimenti con una categoria).
  let lastPath = location.pathname;
  const onUrlChange = () => {
    if (location.pathname === lastPath) return;
    lastPath = location.pathname;
    syncTab();
    if (!root.classList.contains("ft-page-leaving")) start();
  };
  ["pushState", "replaceState"].forEach((name) => {
    const original = history[name];
    history[name] = function () {
      const result = original.apply(this, arguments);
      onUrlChange();
      return result;
    };
  });
  window.addEventListener("popstate", onUrlChange);

  // Blocchi che compaiono dopo un tocco (conferma di Elimina, Dividi,
  // anteprima import…): in Python stanno in un contenitore «ft_reveal_*».
  // Se finiscono fuori schermo, la pagina o il popup scorre quanto basta per
  // mostrarli; se sono già visibili non si muove niente. Solo subito dopo un
  // tocco, così riaprendo una pagina non salta da nessuna parte.
  const REVEAL_WINDOW_MS = 10000;
  const revealed = new WeakSet();
  let lastTouchAt = -Infinity;
  document.addEventListener("pointerdown", () => { lastTouchAt = performance.now(); }, { capture: true, passive: true });
  function checkReveal() {
    for (const el of document.querySelectorAll('[class*="st-key-ft_reveal_"]')) {
      if (revealed.has(el)) continue;
      revealed.add(el);
      if (performance.now() - lastTouchAt > REVEAL_WINDOW_MS) continue;
      // Un attimo di attesa: il blocco finisce di disegnarsi e prende la sua altezza.
      setTimeout(() => {
        if (!el.isConnected || el.closest('[data-stale="true"]')) return;
        // Più alto di mezzo schermo: se ne mostra l'inizio, non la fine.
        const tall = el.getBoundingClientRect().height > window.innerHeight * 0.6;
        el.scrollIntoView({ behavior: "smooth", block: tall ? "start" : "nearest" });
      }, 120);
    }
  }

  // Import e backup: animazione dal tocco (o dal file scelto) fino a quando
  // Python ha finito, cioè quando cambia il segno «ft-run-done».
  const BUSY_MIN_MS = 600;
  const BUSY_MAX_MS = 120000;
  const runDone = () => document.querySelector(".ft-run-done")?.dataset || {};
  let busy = null;
  function startBusy(text, waitsFile) {
    stopBusy();
    const el = document.createElement("div");
    el.id = "ft-busy";
    el.setAttribute("role", "status");
    const card = document.createElement("div");
    card.className = "ft-busy-card";
    card.textContent = text;
    el.appendChild(card);
    document.body.appendChild(el);
    busy = { el, waitsFile, run: runDone().run, file: runDone().file, path: location.pathname, at: performance.now(), timer: setTimeout(stopBusy, BUSY_MAX_MS) };
  }
  function stopBusy() {
    if (!busy) return;
    clearTimeout(busy.timer);
    busy.el.remove();
    busy = null;
  }
  function checkBusy() {
    if (!busy || busy.ending) return;
    const { run, file } = runDone();
    // Cambiando file Streamlit fa prima un giro senza file: quello non conta.
    const finished = (run && run !== busy.run && (!busy.waitsFile || (file && file !== busy.file)))
      || document.querySelector('[data-testid="stFileChipIconError"]')
      || location.pathname !== busy.path
      || document.querySelector('[data-testid="stException"]');
    if (!finished) return;
    busy.ending = true;
    clearTimeout(busy.timer);
    // Import velocissimo: resta un attimo, altrimenti sarebbe solo un lampo.
    busy.timer = setTimeout(stopBusy, Math.max(0, BUSY_MIN_MS - (performance.now() - busy.at)));
  }
  document.addEventListener("change", (event) => {
    if (event.target.files?.length && event.target.closest(".st-key-ft_import_file")) startBusy("Analisi del file…", true);
  }, true);
  document.addEventListener("click", (event) => {
    if (event.target.closest?.(".st-key-ft_import_confirm button:not(:disabled)")) startBusy("Importazione in corso…");
    if (event.target.closest?.(".st-key-backup_merge button")) startBusy("Unisco il backup…");
    if (event.target.closest?.(".st-key-backup_replace button")) startBusy("Ripristino il backup…");
  }, true);

  // Fine: la pagina vecchia (elementi "stale") non c'è più.
  let scheduled = false;
  new MutationObserver(() => {
    // Barra in basso appena disegnata (apertura dell'app): accendi la scheda.
    if (litHref === null) syncTab();
    watchMain();
    checkReveal();
    checkBusy();
    // Importo a mano: campo di testo (accetta la virgola) col tastierino numerico.
    const amount = document.querySelector(".st-key-ft_amount input");
    if (amount) amount.inputMode = "decimal";
    if (!root.classList.contains("ft-page-leaving")) return;
    // A volte Streamlit toglie la pagina vecchia senza segnarla «stale»: la
    // nuova è pronta quando ha il suo titolo e smette di cambiare per un attimo.
    const title = pageTitle();
    if (title && title !== leavingTitle) {
      clearTimeout(quietStopTimer);
      quietStopTimer = setTimeout(stop, 250);
    }
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      const main = document.querySelector('[data-testid="stMain"]');
      if (!main) return;
      const stale = main.querySelector('[data-stale="true"]');
      if (stale) { sawStale = true; return; }
      if (sawStale && performance.now() - startedAt > 120) stop();
    });
  }).observe(document.body, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ["data-stale", "data-run"],
  });
}
"""


ensure_component_runtime()

_page_transition = st.components.v2.component(
    "ft_page_transition",
    js=_JS,
    isolate_styles=False,
)


def mount_page_transition() -> None:
    """Da chiamare una volta per esecuzione, prima del contenuto della pagina."""
    _page_transition(key="ft_page_transition", data={}, height=0)


def mark_run_done(file_id: str = "") -> None:
    """
    In fondo alla pagina: dice allo script di togliere l'animazione «ft-busy».

    Con st.rerun() non ci si arriva, quindi resta fino alla pagina aggiornata.
    """
    st.markdown(
        f'<span class="ft-run-done" data-run="{uuid4().hex}" '
        f'data-file="{html.escape(file_id)}" hidden></span>',
        unsafe_allow_html=True,
    )
