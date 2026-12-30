"""Nuovo movimento: importo scritto a mano, categoria proposta, form svuotato, annulla."""

import pytest
from streamlit.testing.v1 import AppTest

from src.services import movement_service as ms
from src.utils.formatting import parse_euro


@pytest.mark.parametrize(
    "text, expected",
    [
        ("12,50", 12.5), ("12.50", 12.5), ("12", 12.0), ("1.234,56", 1234.56),
        ("1.234", 1234.0), ("1234,5", 1234.5), (" 8,00 € ", 8.0),
        ("", None), ("0", None), ("-5", None), ("abc", None), ("1,2,3", None), ("12,345", None),
    ],
)
def test_importo_scritto_a_mano(text, expected):
    assert parse_euro(text) == expected


def _page():
    from src.pages.manual_entry import show_manual_entry

    show_manual_entry()


def _button(app, label):
    return next(b for b in app.button if b.label == label)


def test_salva_svuota_il_form_e_si_annulla():
    app = AppTest.from_function(_page, default_timeout=30).run()
    _button(app, "Salva movimento").click().run()
    assert app.error and ms.load_movements().empty

    app.text_input[0].set_value("12,50").run()
    app.text_input[1].set_value("LIDL via Roma").run()
    category = next(s for s in app.selectbox if s.label == "Categoria")
    assert category.value == "Alimentari"

    _button(app, "Salva movimento").click().run()
    assert not app.exception
    assert ms.load_movements()["importo"].tolist() == [-12.5]
    assert [field.value for field in app.text_input[:2]] == ["", ""]

    # Un secondo «Salva» non crea doppioni.
    _button(app, "Salva movimento").click().run()
    assert len(ms.load_movements()) == 1

    _button(app, "Annulla").click().run()
    assert ms.load_movements().empty


def test_la_categoria_scelta_a_mano_non_cambia():
    app = AppTest.from_function(_page, default_timeout=30).run()
    next(s for s in app.selectbox if s.label == "Categoria").select("Shopping").run()
    app.text_input[1].set_value("LIDL via Roma").run()
    assert next(s for s in app.selectbox if s.label == "Categoria").value == "Shopping"
