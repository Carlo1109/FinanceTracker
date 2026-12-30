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
    openBars(parentElement);
  }
  linkRows(parentElement);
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

// Barre delle categorie: crescono da zero la prima volta che si vedono.
function openBars(root) {
  const bars = [...root.querySelectorAll(".ft-cat-track > div")];
  if (!bars.length || root.__ftOpened) return;
  root.__ftOpened = true;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const anims = bars.map((bar, i) => {
    bar.style.transformOrigin = "left";
    const anim = bar.animate([{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }],
      { duration: 600, delay: Math.min(i, 8) * 40, fill: "backwards", easing: "cubic-bezier(.3,.7,.2,1)" });
    anim.pause();
    return anim;
  });
  const io = new IntersectionObserver((entries) => {
    if (!entries.some((e) => e.isIntersecting)) return;
    io.disconnect();
    anims.forEach((anim) => anim.play());
  }, { threshold: 0.15 });
  io.observe(root);
}

// Col mouse, riga e fetta della ciambella si accendono insieme (evento
// «ft-cat», l'altra metà è in charts.py).
function linkRows(root) {
  const list = root.querySelector(".ft-category-scroll");
  const card = list && root.closest('[data-testid="stHorizontalBlock"]');
  if (!card || root.__ftCard === card) return;
  root.__ftCard = card;
  const tell = (name) => card.dispatchEvent(new CustomEvent("ft-cat", { detail: name }));
  let hovered = null;
  root.addEventListener("pointerover", (ev) => {
    if (ev.pointerType !== "mouse") return;
    const row = ev.target.closest(".ft-cat-row[data-ft-click]");
    const name = row ? row.dataset.ftClick : null;
    if (name !== hovered) { hovered = name; tell(name); }
  });
  root.addEventListener("pointerleave", () => { if (hovered !== null) { hovered = null; tell(null); } });
  card.addEventListener("ft-cat", (ev) => {
    const box = root.querySelector(".ft-category-scroll");
    if (!box) return;
    box.classList.toggle("has-active", ev.detail !== null);
    for (const row of box.querySelectorAll(".ft-cat-row")) {
      const on = row.dataset.ftClick === ev.detail;
      row.classList.toggle("is-on", on);
      if (!on) continue;
      // Riga fuori vista nell'elenco: scorre l'elenco, mai la pagina.
      const r = row.getBoundingClientRect(), b = box.getBoundingClientRect();
      if (r.top < b.top) box.scrollTop -= b.top - r.top;
      else if (r.bottom > b.bottom) box.scrollTop += r.bottom - b.bottom;
    }
  });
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
