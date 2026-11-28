"""
Filtri con «Applica filtri» (Home e Movimenti).

I widget dei filtri sono una bozza: la pagina usa solo i valori applicati,
salvati a parte in session_state. Così:

- cambiare periodo, conto o tipo non ricalcola nulla finché non si preme
  «Applica filtri» (sul telefono la tendina si chiude);
- chiudendo la tendina senza applicare, la bozza torna ai filtri applicati;
- «Reset» rimette nessun filtro;
- i filtri applicati restano anche cambiando pagina (Streamlit invece
  cancella lo stato dei widget non disegnati: qui lo si ripristina).

Un valore None nei default vuol dire «lascia scegliere al widget» (es. il
mese più recente, le date dell'intervallo dai dati).
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.utils.platform import IS_ANDROID


def _applied_key(name: str) -> str:
    return f"{name}__applied"


def _defaults_key(name: str) -> str:
    return f"{name}__defaults"


def _pending_key(name: str) -> str:
    return f"{name}__pending"


def _rerun_app_key(name: str) -> str:
    return f"{name}__rerun_app"


def request_app_rerun(name: str) -> None:
    """Da una callback: il prossimo giro dei filtri ricarica tutta la pagina."""
    st.session_state[_rerun_app_key(name)] = True


def render_fragment(name: str, body) -> None:
    """
    Disegna i filtri in un frammento: aprire o chiudere la tendina e
    cambiare un filtro rieseguono solo i filtri, non tutta la pagina (sul
    telefono era quello a far scattare le animazioni). «Applica», «Reset» e
    la ricerca chiedono poi il ricaricamento di tutta la pagina.
    """

    def filters_fragment() -> None:
        # Prima si disegnano i widget: se si ricaricasse la pagina prima,
        # Streamlit butterebbe il valore dei widget non ancora disegnati
        # (es. il testo appena scritto nella ricerca).
        body()
        if st.session_state.pop(_rerun_app_key(name), False):
            st.rerun(scope="app")

    filters_fragment.__name__ = filters_fragment.__qualname__ = f"filters_{name}"
    st.fragment(filters_fragment)()


def expander_key(name: str) -> str:
    return f"{name}__box"


def _load_into_widgets(values: dict[str, Any]) -> None:
    for key, value in values.items():
        if value is None:
            st.session_state.pop(key, None)
        else:
            st.session_state[key] = value


def request(name: str, values: dict[str, Any]) -> None:
    """
    Filtri da applicare alla prossima apertura della pagina
    (es. dalla Home a Movimenti con una categoria). Le chiavi non
    indicate tornano al default.
    """
    st.session_state[_pending_key(name)] = dict(values)


def prepare(name: str, defaults: dict[str, Any]) -> dict[str, Any]:
    """
    Da chiamare PRIMA di disegnare i widget dei filtri.
    Restituisce i filtri applicati (chiave del widget -> valore).
    """
    st.session_state[_defaults_key(name)] = dict(defaults)
    applied = st.session_state.get(_applied_key(name))
    if applied is None:
        applied = dict(defaults)

    pending = st.session_state.pop(_pending_key(name), None)
    if pending is not None:
        applied = {**defaults, **pending}
        _load_into_widgets(applied)
    else:
        # Widget non disegnati (pagina cambiata, tendina chiusa): Streamlit
        # ne cancella lo stato. Si riparte dai filtri applicati.
        for key, value in applied.items():
            if key not in st.session_state and value is not None:
                st.session_state[key] = value

    st.session_state[_applied_key(name)] = applied
    return dict(applied)


def _apply(name: str) -> None:
    defaults = st.session_state.get(_defaults_key(name), {})
    st.session_state[_applied_key(name)] = {
        key: st.session_state.get(key, default)
        for key, default in defaults.items()
    }
    st.session_state[expander_key(name)] = False
    request_app_rerun(name)


def _reset(name: str) -> None:
    defaults = dict(st.session_state.get(_defaults_key(name), {}))
    st.session_state[_applied_key(name)] = defaults
    _load_into_widgets(defaults)
    st.session_state[expander_key(name)] = False
    request_app_rerun(name)


def _on_box_toggle(name: str) -> None:
    # Tendina chiusa senza applicare: la bozza torna ai filtri applicati.
    if not st.session_state.get(expander_key(name)):
        _load_into_widgets(st.session_state.get(_applied_key(name), {}))


def filters_expander(name: str, label: str = "Filtri"):
    """Tendina dei filtri (telefono) che ricorda se è aperta."""
    return st.expander(
        label,
        key=expander_key(name),
        on_change=_on_box_toggle,
        args=(name,),
    )


def has_unapplied_changes(name: str) -> bool:
    """True se i widget mostrano filtri diversi da quelli applicati."""
    applied = st.session_state.get(_applied_key(name), {})
    for key, value in applied.items():
        draft = st.session_state.get(key, value)
        if isinstance(draft, (list, tuple)) or isinstance(value, (list, tuple)):
            if sorted(map(str, draft or [])) != sorted(map(str, value or [])):
                return True
        elif draft != value:
            return True
    return False


_PENDING_HTML = (
    '<div class="ft-filters-pending"><span></span>Modifiche non applicate</div>'
)
# Sempre presente (vuoto se non serve): così i pulsanti non vengono
# ricreati, e non "lampeggiano", quando l'avviso compare o sparisce.
_NO_PENDING_HTML = '<div class="ft-filters-pending is-empty"></div>'


def render_buttons(name: str) -> None:
    """Pulsanti «Reset» e «Applica filtri» in fondo ai filtri, grandi uguali."""
    pending = has_unapplied_changes(name)
    note = _PENDING_HTML if pending else _NO_PENDING_HTML
    if IS_ANDROID:
        st.html(note)
        reset_col, apply_col = st.columns(2)
    else:
        # PC: pulsanti in fondo a destra della barra dei filtri.
        note_col, reset_col, apply_col = st.columns([4.4, 1.3, 1.3], vertical_alignment="center")
        with note_col:
            st.html(note)
    with reset_col:
        st.button(
            "Reset",
            key=f"{name}__reset_btn",
            type="secondary",
            width="stretch",
            on_click=_reset,
            args=(name,),
        )
    with apply_col:
        st.button(
            "Applica filtri",
            key=f"{name}__apply_btn",
            type="primary",
            width="stretch",
            on_click=_apply,
            args=(name,),
        )
