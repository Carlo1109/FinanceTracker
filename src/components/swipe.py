"""
Gesto di scorrimento orizzontale sulla pagina (telefono).

Restituisce "prev" (dito verso destra) o "next" (dito verso sinistra), una
volta sola come un pulsante. Ignora i gesti che partono da elementi che
scorrono già in orizzontale (tabelle, grafici, campi) e dai bordi dello
schermo, dove Android ha il gesto «indietro».
"""

from __future__ import annotations

import streamlit as st

from src.utils.st_compat import ensure_component_runtime


_JS = r"""
export default function (component) {
  const { setTriggerValue } = component;
  // Non le schede (anche loro hanno data-baseweb): tutto il Report sta lì dentro.
  const SKIP = ".ft-cmp-scroll, .ftc, input, textarea, [data-baseweb='select'], [data-baseweb='popover'], [role='tablist'], [role='dialog']";
  let start = null;
  const onStart = (ev) => {
    const t = ev.touches && ev.touches[0];
    const edge = 28;
    if (!t || ev.touches.length > 1 || t.clientX < edge || t.clientX > window.innerWidth - edge
        || (ev.target.closest && ev.target.closest(SKIP))) { start = null; return; }
    start = { x: t.clientX, y: t.clientY, at: Date.now() };
  };
  const onEnd = (ev) => {
    const t = ev.changedTouches && ev.changedTouches[0];
    if (!start || !t) return;
    const dx = t.clientX - start.x, dy = t.clientY - start.y;
    const quick = Date.now() - start.at < 700;
    start = null;
    if (quick && Math.abs(dx) > 80 && Math.abs(dy) < 50) {
      setTriggerValue("swipe", dx > 0 ? "prev" : "next");
    }
  };
  document.addEventListener("touchstart", onStart, { passive: true });
  document.addEventListener("touchend", onEnd, { passive: true });
  return () => {
    document.removeEventListener("touchstart", onStart);
    document.removeEventListener("touchend", onEnd);
  };
}
"""


ensure_component_runtime()

_swipe = st.components.v2.component(
    "ft_swipe",
    js=_JS,
    isolate_styles=False,
)


def swipe_direction(*, key: str) -> str | None:
    """"prev", "next" o None. Va disegnato prima dei widget che cambia."""
    result = _swipe(key=key, data={}, height=0, on_swipe_change=lambda: None)
    value = getattr(result, "swipe", None)
    return str(value) if value else None
