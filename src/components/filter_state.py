"""
Filtri con «Applica filtri» (Home e Movimenti).

I widget dei filtri sono una bozza: la pagina usa solo i valori applicati,
salvati a parte in session_state. Così:

- cambiare periodo, conto o tipo non ricalcola nulla finché non si preme
  «Applica filtri» (sul telefono la tendina si chiude) o non si cerca una
  parola in Movimenti;
- chiudendo la tendina senza applicare, la bozza torna ai filtri applicati;
- «Azzera» rimette nessun filtro;
- i filtri applicati restano anche cambiando pagina (Streamlit invece
  cancella lo stato dei widget non disegnati: qui lo si ripristina).

Un valore None nei default vuol dire «lascia scegliere al widget» (es. il
mese più recente, le date dell'intervallo dai dati).
"""

from __future__ import annotations

from typing import Any

import streamlit as st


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
    telefono era quello a far scattare le animazioni). «Applica», «Azzera» e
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


def apply(name: str) -> None:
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


def _differs(draft: Any, value: Any) -> bool:
    if isinstance(draft, (list, tuple)) or isinstance(value, (list, tuple)):
        return sorted(map(str, draft or [])) != sorted(map(str, value or []))
    return draft != value


def has_unapplied_changes(name: str) -> bool:
    """True se i widget mostrano filtri diversi da quelli applicati."""
    applied = st.session_state.get(_applied_key(name), {})
    return any(
        _differs(st.session_state.get(key, value), value)
        for key, value in applied.items()
    )


def _filters_at_default(name: str) -> bool:
    """True se i filtri applicati sono quelli di partenza («Azzera» non serve)."""
    applied = st.session_state.get(_applied_key(name), {})
    defaults = st.session_state.get(_defaults_key(name), {})
    # Default None = scelto dal widget (es. il mese): non si confronta.
    return not any(
        _differs(applied.get(key), value)
        for key, value in defaults.items()
        if value is not None
    )


def render_buttons(name: str) -> None:
    """
    «Azzera» (discreto) e «Applica filtri» in fondo ai filtri.

    «Applica filtri» si accende solo quando ci sono modifiche da applicare
    (stato in un segnaposto nascosto letto dal CSS con :has, così il
    pulsante resta lo stesso); «Azzera» è spento quando non c'è nessun
    filtro da togliere.
    """
    pending = has_unapplied_changes(name)
    nothing_to_reset = not pending and _filters_at_default(name)
    with st.container(
        key=f"{name}__actions",
        horizontal=True,
        horizontal_alignment="right",
        vertical_alignment="center",
        gap="small",
    ):
        st.html(f'<div class="ft-filters-state{" is-pending" if pending else ""}"></div>')
        st.button(
            "Azzera",
            key=f"{name}__reset_btn",
            type="tertiary",
            icon=":material/restart_alt:",
            help="Togli tutti i filtri",
            on_click=_reset,
            args=(name,),
            # Nessun filtro da togliere: spento già da subito (prima lo
            # attenuava il CSS un attimo dopo, e il pulsante lampeggiava).
            disabled=nothing_to_reset,
        )
        st.button(
            "Applica filtri",
            key=f"{name}__apply_btn",
            type="primary",
            icon=":material/check:",
            on_click=apply,
            args=(name,),
        )
