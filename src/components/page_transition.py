"""
Passaggio tra pagine più fluido (PC e telefono).

Cambiando pagina Streamlit lascia la pagina vecchia a schermo mentre
disegna la nuova un pezzo alla volta: per un attimo si vedono le due
mescolate, e la scheda in basso diventa "attiva" solo alla fine.

Questo piccolo script (st.components.v2, nessun iframe, nessun dato verso
Python) appena si tocca un link di pagina:
- evidenzia subito la scheda toccata;
- mette la classe ``ft-page-leaving`` su <html>: il CSS dissolve in fretta
  la pagina vecchia, mentre quella nuova compare con la sua dissolvenza;
- toglie la classe quando la pagina vecchia è sparita del tutto
  (o dopo qualche secondo, per sicurezza).
Funziona anche per i cambi di pagina da codice (st.switch_page).
"""

from __future__ import annotations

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

  // Scheda toccata evidenziata con una regola CSS sul suo indirizzo:
  // Streamlit ridisegna i link subito dopo il tocco, una classe sparirebbe.
  const pendingStyle = document.createElement("style");
  pendingStyle.id = "ft-tab-pending-style";
  document.head.appendChild(pendingStyle);

  function markTab(href) {
    const target = `.st-key-ft_mobile_tabbar [data-testid="stPageLink"] a[href="${CSS.escape(href)}"]`;
    pendingStyle.textContent = `
      ${target} { background: rgba(var(--ft-accent-rgb), 0.14) !important; border-color: transparent !important; }
      ${target} [data-testid="stIconEmoji"] { filter: none !important; opacity: 1 !important; }
      ${target} [data-testid="stIconMaterial"] { color: var(--ft-accent-strong) !important; }
      ${target} [data-testid="stMarkdownContainer"] p { color: var(--ft-accent-strong) !important; }
      html.ft-page-leaving .st-key-ft_mobile_tabbar [data-testid="stPageLink"] a:not([href="${CSS.escape(href)}"]) { background: transparent !important; border-color: transparent !important; }
      html.ft-page-leaving .st-key-ft_mobile_tabbar [data-testid="stPageLink"] a:not([href="${CSS.escape(href)}"]) [data-testid="stIconEmoji"] { filter: saturate(0.75) !important; opacity: 0.8 !important; }
      html.ft-page-leaving .st-key-ft_mobile_tabbar [data-testid="stPageLink"] a:not([href="${CSS.escape(href)}"]) [data-testid="stIconMaterial"] { color: var(--ft-muted) !important; }
      html.ft-page-leaving .st-key-ft_mobile_tabbar [data-testid="stPageLink"] a:not([href="${CSS.escape(href)}"]) [data-testid="stMarkdownContainer"] p { color: var(--ft-muted) !important; }
    `;
  }

  function stop() {
    root.classList.remove("ft-page-leaving");
    pendingStyle.textContent = "";
    clearTimeout(timer);
  }

  function start() {
    root.classList.add("ft-page-leaving");
    startedAt = performance.now();
    sawStale = false;
    clearTimeout(timer);
    timer = setTimeout(stop, SAFETY_MS);
  }

  // Tocco su un link di pagina (menu del PC, barra in basso del telefono).
  document.addEventListener("click", (event) => {
    const link = event.target.closest ? event.target.closest('[data-testid="stPageLink"] a[href]') : null;
    if (!link) return;
    let url;
    try { url = new URL(link.href, location.href); } catch (error) { return; }
    if (url.origin !== location.origin || url.pathname === location.pathname) return;
    markTab(link.getAttribute("href"));
    start();
  }, true);

  // Cambio di pagina da codice (es. dalla Home a Movimenti con una categoria).
  let lastPath = location.pathname;
  const onUrlChange = () => {
    if (location.pathname === lastPath) return;
    lastPath = location.pathname;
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

  // Fine: la pagina vecchia (elementi "stale") non c'è più.
  let scheduled = false;
  new MutationObserver(() => {
    if (scheduled || !root.classList.contains("ft-page-leaving")) return;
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
    attributeFilter: ["data-stale"],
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
