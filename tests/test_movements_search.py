"""Movimenti: la ricerca si somma ai filtri."""

import datetime as dt
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from src.pages import movements
from src.services import movement_service as ms


def _page():
    from src.pages.movements import show_movements

    show_movements()


@pytest.fixture
def page(monkeypatch):
    # AppTest non registra i componenti v2: qui l'elenco non serve.
    monkeypatch.setattr(
        movements,
        "movement_list",
        lambda *args, **kwargs: SimpleNamespace(open_id=None, merge_ids=[], more=False),
    )
    for day, text, account in (
        (dt.date(2026, 1, 10), "LIDL gennaio", "Fineco"),
        (dt.date(2026, 2, 10), "LIDL febbraio", "Fineco"),
        (dt.date(2026, 2, 11), "LIDL (Revolut)", "Revolut"),
        (dt.date(2026, 2, 12), "Pane", "Fineco"),
    ):
        ms.add_manual_movement(day, text, 10, "Alimentari", "Uscita", account)
    at = AppTest.from_function(_page, default_timeout=30)
    at.session_state["movements_filters__pending"] = {
        "movements_period_mode": "Mese specifico",
        "movements_month": "2026-02",
        "movements_accounts": ["Fineco"],
    }
    return at.run()


def _found(at):
    assert not at.exception
    if not at.dataframe:
        return []
    return sorted(at.dataframe[0].value["descrizione"])


def test_prima_i_filtri_poi_la_parola(page):
    page.text_input(key="movements_search").input("lidl").run()
    assert _found(page) == ["LIDL febbraio"]


def test_prima_la_parola_poi_i_filtri(page):
    page.button(key="movements_filters__reset_btn").click().run()
    page.text_input(key="movements_search").input("lidl").run()
    assert len(_found(page)) == 3

    page.selectbox(key="movements_period_mode").select("Mese specifico").run()
    page.selectbox(key="movements_month").select("2026-01").run()
    page.button(key="movements_filters__apply_btn").click().run()
    assert _found(page) == ["LIDL gennaio"]


def test_cercare_applica_i_filtri_in_sospeso(page):
    page.selectbox(key="movements_month").select("2026-01").run()
    assert _found(page) == ["LIDL febbraio", "Pane"]

    page.text_input(key="movements_search").input("lidl").run()
    assert _found(page) == ["LIDL gennaio"]


def test_testo_cercato_alla_lettera(page):
    page.text_input(key="movements_search").input("(").run()
    assert _found(page) == []
