"""
Pulsante «Torna su»: compare dopo aver scorso la pagina, la riporta in cima.

Il pulsante è aggiunto una volta sola alla pagina (fuori da Streamlit, così
non viene ridisegnato a ogni interazione). Lo stile è in refresh.py
(.ft-to-top). Si ascolta lo scorrimento di qualsiasi elemento, perché
l'elemento che scorre non è lo stesso su PC e nella WebView del telefono.
"""

from __future__ import annotations

import streamlit as st

from src.utils.st_compat import ensure_component_runtime


_JS = r"""
export default function () {
  if (window.__ftToTop) return;
  window.__ftToTop = true;
  const btn = document.createElement("button");
  btn.className = "ft-to-top";
  btn.type = "button";
  btn.setAttribute("aria-label", "Torna su");
  btn.title = "Torna su";
  btn.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  document.body.appendChild(btn);
  let scroller = document.scrollingElement;
  const topOf = (el) => (el === document ? document.scrollingElement.scrollTop : el.scrollTop) || 0;
  document.addEventListener("scroll", (ev) => {
    const el = ev.target === document ? document.scrollingElement : ev.target;
    // Solo i contenitori grandi (non le liste o le tabelle che scorrono dentro la pagina).
    if (el !== document.scrollingElement && el.clientHeight < window.innerHeight * 0.6) return;
    scroller = el;
    btn.classList.toggle("is-on", topOf(el) > 600);
  }, { capture: true, passive: true });
  btn.addEventListener("click", () => {
    const smooth = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    scroller.scrollTo({ top: 0, behavior: smooth ? "smooth" : "auto" });
    btn.classList.remove("is-on");
  });
}
"""


ensure_component_runtime()

_back_to_top = st.components.v2.component(
    "ft_back_to_top",
    js=_JS,
    isolate_styles=False,
)


def mount_back_to_top() -> None:
    _back_to_top(key="ft_back_to_top", data={}, height=0)
