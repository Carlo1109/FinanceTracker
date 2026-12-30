"""Ogni tema e colore selezionabile ha la sua palette (scura e chiara)."""

from src.pages.settings import THEME_HINTS
from src.services import settings_service as settings
from src.theme.style import _bars_color, _root_vars_css
from src.theme.tokens import ACCENTS, ACCENTS_LIGHT, THEMES


def test_temi_e_colori_completi():
    assert set(settings.VALID_THEMES) == set(THEMES) == set(THEME_HINTS)
    assert set(settings.VALID_ACCENTS) == set(ACCENTS) == set(ACCENTS_LIGHT)


def test_il_tema_nero_tolto_diventa_scuro():
    settings.set_setting("theme", "oled")
    assert settings.get_theme_mode() == "dark"
    assert "color-scheme: dark" in _root_vars_css("dark", "cyan")


def test_barre_android_del_colore_del_tema():
    assert _bars_color("dark", "blue") == "#0c111b"
    assert _bars_color("light", "blue") == "#e5eefb"
