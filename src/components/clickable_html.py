"""
Blocco HTML con elementi cliccabili (st.components.v2, senza shadow DOM).

Disegna l'HTML dato con gli stili dell'app (isolate_styles=False) e, quando
si tocca un elemento con ``data-ft-click="valore"``, restituisce quel valore
a Python (una volta sola, come un pulsante).

Usato in Home per le categorie sotto la ciambella e per le spese speciali.
"""

from __future__ import annotations

import streamlit as st

from src.utils.st_compat import ensure_component_runtime


_JS = r"""
export default function (component) {
  const { parentElement, data, setTriggerValue } = component;
  const markup = String((data && data.html) || "");
  // Stesso HTML di prima: non si ridisegna (un <details> aperto resta aperto).
  if (parentElement.__ftHtml !== markup) {
    parentElement.__ftHtml = markup;
    parentElement.innerHTML = markup;
  }
  parentElement.onclick = (ev) => {
    const target = ev.target.closest ? ev.target.closest("[data-ft-click]") : null;
    if (!target || !parentElement.contains(target)) return;
    ev.preventDefault();
    // Riscontro immediato del tocco.
    target.classList.add("is-pressed");
    setTimeout(() => target.classList.remove("is-pressed"), 450);
    setTriggerValue("click", target.dataset.ftClick);
  };
  parentElement.onkeydown = (ev) => {
    if ((ev.key === "Enter" || ev.key === " ") && ev.target.dataset && ev.target.dataset.ftClick !== undefined) {
      ev.preventDefault();
      ev.target.click();
    }
  };
}
"""


ensure_component_runtime()

_clickable_html = st.components.v2.component(
    "ft_clickable_html",
    js=_JS,
    isolate_styles=False,
)


def _noop() -> None:
    return None


def clickable_html(markup: str, *, key: str) -> str | None:
    """Disegna ``markup``; restituisce il data-ft-click toccato (o None)."""
    result = _clickable_html(
        key=key,
        data={"html": markup},
        height="content",
        on_click_change=_noop,
    )
    value = getattr(result, "click", None)
    return str(value) if value is not None else None
