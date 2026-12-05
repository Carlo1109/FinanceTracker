"""
Importo che «conta» da 0 al suo valore in mezzo secondo (Liquidità in Home).

Parte solo con un ``nonce`` nuovo: la Home ne passa uno che cambia quando si
arriva sulla pagina (apertura o cambio pagina), non a ogni interazione.
Riscrive solo il testo già disegnato (es. «6.880,39 €») e alla fine rimette
quello esatto. Il valore arriva nascosto (classe ``is-counting``, vedi
refresh.py) e compare quando parte il conteggio.
"""

from __future__ import annotations

import streamlit as st

from src.utils.st_compat import ensure_component_runtime


_JS = r"""
export default function (component) {
  const { data } = component;
  if (!data || window.__ftCountNonce === data.nonce) return;
  window.__ftCountNonce = data.nonce;
  const find = () => [...document.querySelectorAll(data.selector)].find(
    (e) => e.classList.contains("is-counting") && !e.closest('[data-stale="true"]')
  );
  // Lo script può partire un attimo prima che la card sia nella pagina:
  // la si aspetta (al massimo 1 s) invece di rinunciare.
  const started = performance.now();
  const wait = () => {
    const el = find();
    if (el) return run(el);
    if (performance.now() - started < 1000) requestAnimationFrame(wait);
  };
  requestAnimationFrame(wait);
}

function run(el) {
  // Il valore parte nascosto (.is-counting) per non vedere prima il numero
  // finale e poi lo zero: da qui in poi lo mostra il conteggio.
  const reveal = () => el.classList.remove("is-counting");
  const original = el.textContent;
  const match = original.match(/-?[\d.]+,\d{2}/);
  if (!match || window.matchMedia("(prefers-reduced-motion: reduce)").matches) { reveal(); return; }
  const target = parseFloat(match[0].replace(/\./g, "").replace(",", "."));
  const format = (v) => {
    const [i, d] = Math.abs(v).toFixed(2).split(".");
    return (v < 0 ? "-" : "") + i.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "," + d;
  };
  el.textContent = original.replace(match[0], format(0));
  reveal();
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, (now - start) / 500);
    if (t >= 1) { el.textContent = original; return; }
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = original.replace(match[0], format(target * eased));
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
"""


ensure_component_runtime()

_count_up = st.components.v2.component(
    "ft_count_up",
    js=_JS,
    isolate_styles=False,
)


def count_up(selector: str, *, nonce: int) -> None:
    """Fa contare l'importo in ``selector`` quando ``nonce`` cambia."""
    _count_up(key="ft_count_up", data={"selector": selector, "nonce": nonce}, height=0)
