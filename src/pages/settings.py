import html
import json
from pathlib import Path

import streamlit as st

from src.components.export_dialog import (
    open_export_confirm_dialog,
    render_pending_export_dialog,
)
from src.components.cards import (
    render_html,
    styled_panel,
)
from src.database.db import DB_PATH
from src.services.backup_service import (
    build_backup_bytes,
    create_backup,
    mark_backup_done,
    merge_backup,
    restore_backup,
)
from src.utils.platform import IS_ANDROID, ZIP_MIME

_DEVICE = "questo telefono" if IS_ANDROID else "questo PC"
from src.services.categories import (
    USER_CATEGORY_CONFIG_PATH,
    add_category,
    add_keyword_to_category,
    delete_category,
    load_category_definitions,
    remove_keyword_from_category,
    rename_category,
    update_category_icon,
    RENAME_LOCKED_CATEGORIES,
)
from src.services.settings_service import (
    VALID_ACCENTS,
    VALID_THEMES,
    get_accent,
    get_theme_mode,
    set_theme_preferences,
)
from src.services.movement_service import (
    delete_account,
    load_movements,
    pending_category_updates,
    recalculate_automatic_categories,
)
from src.theme.colors import get_category_color
from src.theme.tokens import ACCENTS, THEMES, resolve_palette
from src.theme.style import apply_theme
from src.utils.export_excel import movements_export_filename
from src.utils.file_save import save_to_downloads
from src.utils.formatting import euro
from src.utils.version import get_app_version


APP_VERSION = get_app_version()
BACKUP_EXTENSIONS = {".zip"}

THEME_HINTS = {
    "dark": "Notturno",
    "light": "Diurno",
}

ACCENT_BLURBS = {
    "blue": "Oceano",
    "green": "Foresta",
    "amber": "Tramonto",
    "violet": "Aurora",
}

CATEGORY_ICONS = [
    "🛒", "🍽️", "🍺", "☕", "🍕", "🍔", "🍟", "🌭", "🥪", "🥗",
    "🍝", "🍣", "🍰", "🍦", "🥖", "🥩", "🍎", "🥦", "🥤", "🍷",
    "🚗", "🚙", "🚕", "🚌", "🚆", "🚇", "🚲", "🛵", "🏍️", "✈️",
    "🚢", "⛽", "🅿️", "🛞", "🔧", "🧰", "🛠️", "🚦", "🗺️", "🧳",
    "🏠", "🏡", "🏢", "🛋️", "🛏️", "🚿", "🔑", "🧹", "🧺", "🪴",
    "💡", "⚡", "🔥", "💧", "📱", "☎️", "🌐", "📡", "📺", "🔌",
    "❤️", "🏥", "💊", "🩺", "🦷", "👓", "🧘", "🏋️", "🏃", "🧴",
    "🛍️", "👕", "👗", "👟", "👜", "💄", "💍", "⌚", "💻", "🎧",
    "📷", "🖨️", "🧸", "🪑", "🎁", "📦", "🏷️", "🧾", "🛠️", "🧼",
    "🎮", "🎬", "🎵", "🎭", "🎨", "📚", "⚽", "🏀", "🎾", "🏕️",
    "🎟️", "🎳", "🎯", "🎸", "🧩", "♟️", "🏖️", "⛷️", "🏊", "🚴",
    "🐶", "🐱", "🐾", "👶", "👨‍👩‍👧", "🎂", "💐", "🎓", "🏫", "📖",
    "💼", "🧑‍💻", "🏭", "🧑‍🔧", "✏️", "📎", "📊", "📌", "🗂️", "📝",
    "💰", "💳", "💸", "📈", "📉", "🏦", "💵", "💶", "🪙", "🧮",
    "🔒", "🛡️", "⭐", "✅", "❓", "⚙️", "🔔", "♻️", "🌱", "🤝",
    "🧑‍🍳", "🧑‍⚕️", "🧑‍🏫", "🧑‍🎨", "🧑‍🚀", "🧑‍🌾", "🧑‍🔬", "🧑‍💼",
    "🎤", "🎹", "🥁", "🎻", "🎺", "📻", "📰", "🧠", "🫶", "💎",
]

CATEGORY_ICONS = list(dict.fromkeys(CATEGORY_ICONS))

_OPEN_CATEGORY_KEY = "settings_open_category"
_NEW_CATEGORY_KEY = "settings_new_category_open"
_OPEN_ACCOUNT_KEY = "settings_open_account"
_ICON_GRID_KEY = "settings_icon_grid_open"
_DELETE_CATEGORY_KEY = "settings_confirm_delete_category"


def _apply_appearance(theme_id: str, accent_id: str) -> None:
    set_theme_preferences(theme=theme_id, accent=accent_id)
    apply_theme(theme_id, accent_id)
    st.toast(
        f"Aspetto: {THEMES[theme_id].label} · {ACCENTS[accent_id].label}"
    )
    st.rerun()


def _render_appearance_hero(theme_id: str, accent_id: str) -> None:
    theme, accent = resolve_palette(theme_id, accent_id)
    render_html(
        f"""
        <div class="ft-appearance-hero">
          <div class="ft-appearance-hero-top">
            <div class="ft-appearance-brand">
              Finance<span>Tracker</span>
            </div>
            <div class="ft-appearance-chip">
              <span class="ft-appearance-chip-dot"></span>
              {THEMES[theme_id].label} · {ACCENTS[accent_id].label}
            </div>
          </div>
          <div class="ft-appearance-kpis">
            <div class="ft-appearance-kpi">
              <div class="ft-appearance-kpi-label">Liquidità</div>
              <div class="ft-appearance-kpi-value">€ 2.480</div>
              <div class="ft-appearance-kpi-bar"><span></span></div>
            </div>
            <div class="ft-appearance-kpi">
              <div class="ft-appearance-kpi-label">Entrate</div>
              <div class="ft-appearance-kpi-value"
                   style="color:var(--ft-income)">+ € 890</div>
            </div>
            <div class="ft-appearance-kpi">
              <div class="ft-appearance-kpi-label">Uscite</div>
              <div class="ft-appearance-kpi-value"
                   style="color:var(--ft-danger)">− € 412</div>
            </div>
          </div>
        </div>
        """
    )


def _render_theme_card(theme_id: str, *, selected: bool, accent_hex: str) -> None:
    theme = THEMES[theme_id]
    selected_class = " is-selected" if selected else ""
    hint = "Selezionato" if selected else THEME_HINTS[theme_id]
    chrome_dot = (
        "rgba(15, 23, 42, 0.28)" if theme_id == "light" else "rgba(255, 255, 255, 0.35)"
    )
    chrome_bar = (
        "rgba(15, 23, 42, 0.06)" if theme_id == "light" else "rgba(0, 0, 0, 0.22)"
    )
    line = theme.border
    render_html(
        f"""
        <div class="ft-theme-card{selected_class}">
          <div class="ft-theme-card-window"
               style="background:linear-gradient(160deg,{theme.bg_0},{theme.bg_2});">
            <div class="ft-theme-card-chrome" style="background:{chrome_bar};">
              <span style="background:{chrome_dot};"></span>
              <span style="background:{chrome_dot};"></span>
              <span style="background:{chrome_dot};"></span>
            </div>
            <div class="ft-theme-card-body">
              <div class="ft-theme-card-nav"
                   style="background:{theme.panel};border:1px solid {theme.border};">
              </div>
              <div class="ft-theme-card-main">
                <div class="ft-theme-card-line"
                     style="background:{line};width:72%;"></div>
                <div class="ft-theme-card-line accent"
                     style="background:{accent_hex};width:42%;"></div>
                <div class="ft-theme-card-line"
                     style="background:{line};width:58%;"></div>
              </div>
            </div>
          </div>
          <div class="ft-theme-card-meta">
            <div class="ft-theme-card-title">{theme.label}</div>
            <div class="ft-theme-card-hint">{hint}</div>
          </div>
        </div>
        """
    )


def _render_accent_swatch(accent_id: str, *, selected: bool, theme_id: str) -> None:
    _, accent = resolve_palette(theme_id, accent_id)
    selected_class = " is-selected" if selected else ""
    blurb = ACCENT_BLURBS.get(accent_id, accent.label)
    render_html(
        f"""
        <div class="ft-accent-swatch{selected_class}">
          <div class="ft-accent-orb"
               style="--ft-orb-a:{accent.accent};--ft-orb-b:{accent.accent_strong};">
          </div>
          <div class="ft-accent-name">{accent.label}</div>
          <div style="font-size:11px;color:var(--ft-muted);margin-top:2px;">
            {blurb}
          </div>
        </div>
        """
    )


def _render_copyable_path(path: str, *, key: str) -> None:
    path_text = str(path)
    block_id = f"ft-copy-{key}"
    st.html(
        f"""
        <div class="ft-copy-path" id="{html.escape(block_id)}">
          <code class="ft-copy-path-value">{html.escape(path_text)}</code>
          <button type="button" class="ft-copy-path-btn">Copia</button>
        </div>
        <script>
        (function () {{
          const root = document.getElementById({json.dumps(block_id)});
          if (!root) return;
          const btn = root.querySelector(".ft-copy-path-btn");
          const text = {json.dumps(path_text)};
          if (!btn || btn._ftCopyBound) return;
          btn._ftCopyBound = true;
          btn.addEventListener("click", async function () {{
            let copied = false;
            try {{
              await navigator.clipboard.writeText(text);
              copied = true;
            }} catch (error) {{
              const input = document.createElement("textarea");
              input.value = text;
              input.setAttribute("readonly", "");
              input.style.position = "fixed";
              input.style.left = "-9999px";
              document.body.appendChild(input);
              input.select();
              copied = document.execCommand("copy");
              input.remove();
            }}
            if (!copied) return;
            btn.textContent = "Copiato";
            btn.classList.add("is-copied");
            setTimeout(function () {{
              btn.textContent = "Copia";
              btn.classList.remove("is-copied");
            }}, 1400);
          }});
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def _settings_section_header(
    title: str,
    *,
    chip: str | None = None,
) -> None:
    chip_html = ""
    if chip:
        chip_html = f"""
            <div class="ft-appearance-chip" style="width:fit-content;margin-bottom:10px;">
              <span class="ft-appearance-chip-dot"></span>
              {html.escape(chip)}
            </div>
        """
    render_html(
        f"""
        <div style="margin-bottom:4px;">
          {chip_html}
          <div style="
              font-family:Fraunces,Georgia,serif;
              font-size:1.2rem;
              font-weight:700;
              color:var(--ft-text);
              letter-spacing:-0.02em;
          ">{html.escape(title)}</div>
        </div>
        """
    )


def show_feedback(state_key: str) -> None:
    if state_key not in st.session_state:
        return

    feedback_type, feedback_message = st.session_state.pop(state_key)

    if feedback_type == "success":
        st.toast(feedback_message)
    elif feedback_type == "error":
        st.error(feedback_message)
    else:
        st.warning(feedback_message)


def set_icon_selection(state_key: str, icon: str) -> None:
    st.session_state[state_key] = icon


def render_icon_grid(
    state_key: str,
    default_icon: str,
    columns_count: int = 10,
) -> str:
    """
    Mostra le icone come griglia di pulsanti.

    L'icona selezionata viene evidenziata usando il pulsante primary.
    """
    if state_key not in st.session_state:
        st.session_state[state_key] = default_icon

    selected_icon = st.session_state[state_key]

    for row_start in range(0, len(CATEGORY_ICONS), columns_count):
        row_icons = CATEGORY_ICONS[
            row_start:row_start + columns_count
        ]
        columns = st.columns(columns_count, gap="small")

        for column_index, icon in enumerate(row_icons):
            with columns[column_index]:
                st.button(
                    icon,
                    key=f"{state_key}_{row_start + column_index}",
                    width="stretch",
                    type=(
                        "primary"
                        if icon == selected_icon
                        else "secondary"
                    ),
                    on_click=set_icon_selection,
                    args=(state_key, icon),
                )

    return st.session_state[state_key]


def _category_rgb(color: str) -> str:
    raw = str(color).removeprefix("#")
    if len(raw) != 6:
        return "var(--ft-accent-rgb)"
    return (
        f"{int(raw[0:2], 16)}, "
        f"{int(raw[2:4], 16)}, "
        f"{int(raw[4:6], 16)}"
    )


def _close_category_dialog() -> None:
    name = st.session_state.pop(_OPEN_CATEGORY_KEY, None)
    st.session_state.pop(_ICON_GRID_KEY, None)
    st.session_state.pop(_DELETE_CATEGORY_KEY, None)
    if name:
        st.session_state.pop(f"category_icon_{name}", None)
        st.session_state.pop(f"settings_add_kw_{name}", None)
        st.session_state.pop(f"settings_rename_{name}", None)


def _close_new_category_dialog() -> None:
    st.session_state.pop(_NEW_CATEGORY_KEY, None)


def _close_account_dialog() -> None:
    st.session_state.pop(_OPEN_ACCOUNT_KEY, None)


def _render_pending_settings_dialogs(df, categories: dict) -> None:
    if st.session_state.get(_NEW_CATEGORY_KEY):
        _new_category_dialog()
        return
    open_category = st.session_state.get(_OPEN_CATEGORY_KEY)
    if open_category:
        _category_edit_dialog(str(open_category), df, categories)
        return
    open_account = st.session_state.get(_OPEN_ACCOUNT_KEY)
    if open_account:
        _account_delete_dialog(str(open_account), df)
        return


@st.dialog("Nuova categoria", width="large", on_dismiss=_close_new_category_dialog)
def _new_category_dialog() -> None:
    render_html(
        """
        <div class="ft-export-dialog" style="padding:2px 0 8px 0;">
          <div class="ft-appearance-chip" style="width:fit-content;">
            <span class="ft-appearance-chip-dot"></span>
            Personalizzata
          </div>
          <div style="
              margin-top:12px;
              font-family:Fraunces,Georgia,serif;
              font-size:clamp(22px, 2.2vw, 28px);
              font-weight:700;
              color:var(--ft-text);
              line-height:1.2;
          ">Crea una categoria</div>
        </div>
        """
    )
    with st.container(key="ft_needs_text_category"):
        new_category = st.text_input(
            "Nome",
            placeholder="Es. Animali, Regali, Formazione...",
            key="settings_new_category",
        )
        new_category_icon = render_icon_grid(
            "settings_new_category_icon",
            "🛒",
            columns_count=8,
        )
        st.caption(
            f"Anteprima: {new_category_icon} "
            f"{(new_category or '').strip() or 'Nuova categoria'}"
        )
        create_clicked = st.button(
            "Crea categoria",
            type="primary",
            width="stretch",
            key="ft_text_submit_category",
        )
    if create_clicked:
        created = add_category(new_category, new_category_icon)
        if created:
            st.session_state["category_feedback"] = (
                "success",
                f'Categoria "{new_category.strip()}" creata '
                f"con l'icona {new_category_icon}.",
            )
            _close_new_category_dialog()
        else:
            st.session_state["category_feedback"] = (
                "warning",
                "Il nome è vuoto oppure la categoria esiste già.",
            )
        st.rerun()


@st.dialog("Categoria", width="large", on_dismiss=_close_category_dialog)
def _category_edit_dialog(category: str, df, categories: dict) -> None:
    data = categories.get(category)
    if not data:
        st.warning("Categoria non trovata.")
        return

    icon = str(data["icon"])
    keywords = list(data["keywords"])
    used = (
        int((df["categoria"] == category).sum())
        if df is not None and not df.empty
        else 0
    )
    cat_rgb = _category_rgb(get_category_color(category, categories))

    render_html(
        f"""
        <div class="ft-export-dialog" style="padding:2px 0 10px 0;">
          <div class="ft-appearance-chip" style="
              width:fit-content;
              --ft-cat-rgb:{cat_rgb};
              background:rgba(var(--ft-cat-rgb),0.16);
              color:var(--ft-text);
          ">
            <span class="ft-movement-cat-dot"></span>
            {html.escape(icon)} {html.escape(category)}
          </div>
          <div style="
              margin-top:10px;
              font-size:13px;
              color:var(--ft-muted);
              font-weight:650;
          ">{used} movimenti · {len(keywords)} parole chiave</div>
        </div>
        """
    )

    if st.session_state.get(_ICON_GRID_KEY):
        with st.container(key="ft_reveal_icons"):
            selected_icon = render_icon_grid(
                f"category_icon_{category}",
                icon,
                columns_count=8,
            )
            save_col, cancel_col = st.columns(2)
            with save_col:
                if st.button("Salva icona", type="primary", width="stretch"):
                    updated = update_category_icon(category, selected_icon)
                    st.session_state.pop(_ICON_GRID_KEY, None)
                    if updated:
                        st.session_state["icon_feedback"] = (
                            "success",
                            f'Icona di "{category}" aggiornata a {selected_icon}.',
                        )
                    st.rerun()
            with cancel_col:
                if st.button("Annulla", width="stretch"):
                    st.session_state.pop(_ICON_GRID_KEY, None)
                    st.rerun()
        return

    if st.button("Cambia icona", width="stretch", type="secondary"):
        st.session_state[_ICON_GRID_KEY] = True
        st.session_state[f"category_icon_{category}"] = icon
        st.rerun()

    rename_key = f"settings_rename_{category}"
    if rename_key not in st.session_state:
        st.session_state[rename_key] = category
    if category in RENAME_LOCKED_CATEGORIES:
        st.caption("Questa categoria non si può rinominare.")
    else:
        new_name = st.text_input("Nome categoria", key=rename_key)
        if st.button("Rinomina", width="stretch", type="secondary"):
            renamed, updated = rename_category(category, new_name)
            if renamed:
                _close_category_dialog()
                st.session_state["category_feedback"] = (
                    "success",
                    f'Categoria rinominata in "{new_name.strip()}". '
                    f"{updated} movimenti aggiornati.",
                )
            else:
                st.session_state["category_feedback"] = (
                    "warning",
                    "Nome vuoto, già usato, oppure non modificabile.",
                )
            st.rerun()

    # Campo vuoto: il pulsante appare spento già mentre scrivi (CSS «ft_needs_text_»).
    # Non disabled=: Streamlit legge il testo solo all'uscita dal campo, e il
    # primo tocco sul pulsante appena acceso andrebbe perso.
    keyword_key = f"settings_add_kw_{category}"

    def _add_keyword() -> None:
        # In una callback (prima di ridisegnare il campo) si può svuotarlo.
        new_keyword = st.session_state.get(keyword_key, "")
        if add_keyword_to_category(category, new_keyword):
            st.session_state["keyword_feedback"] = (
                "success",
                f'Parola chiave "{new_keyword.strip().upper()}" '
                f'aggiunta a "{category}".',
            )
            st.session_state[keyword_key] = ""
        else:
            st.session_state["keyword_feedback"] = (
                "warning",
                "La parola chiave è vuota oppure è già presente.",
            )

    with st.container(key="ft_needs_text_keyword"):
        st.text_input(
            "Nuova parola chiave",
            placeholder="Es. BENNET, TIGOTÀ, AUTOGRILL...",
            key=keyword_key,
        )
        add_keyword_clicked = st.button(
            "Aggiungi parola chiave",
            width="stretch",
            type="primary",
            key="ft_text_submit_keyword",
            on_click=_add_keyword,
        )
    if add_keyword_clicked:
        # Dal popup: ricarica tutta la pagina (messaggio e conteggio del ricalcolo).
        st.rerun()

    if not keywords:
        st.caption("Nessuna parola chiave associata.")
    else:
        for keyword in keywords:
            chip_col, delete_col = st.columns([5, 1])
            with chip_col:
                render_html(
                    f"""
                    <div class="ft-keyword-chip">
                      {html.escape(keyword)}
                    </div>
                    """
                )
            with delete_col:
                if st.button(
                    "✕",
                    key=f"delete_keyword_{category}_{keyword}",
                    width="stretch",
                ):
                    removed = remove_keyword_from_category(category, keyword)
                    if removed:
                        st.session_state["keyword_delete_feedback"] = (
                            "success",
                            f'Parola chiave "{keyword}" '
                            f'eliminata da "{category}".',
                        )
                    st.rerun()

    if category in RENAME_LOCKED_CATEGORIES:
        st.caption("Questa categoria non si può eliminare.")
        return

    if st.session_state.get(_DELETE_CATEGORY_KEY):
        with st.container(key="ft_reveal_delete_cat"):
            st.warning(
                f"{used} movimenti saranno spostati in «Altro»."
            )
            yes_col, no_col = st.columns(2)
            with yes_col:
                if st.button("Elimina", type="primary", width="stretch"):
                    deleted, reassigned = delete_category(category)
                    _close_category_dialog()
                    if deleted:
                        st.session_state["category_delete_feedback"] = (
                            "success",
                            f'Categoria "{category}" eliminata. '
                            f"{reassigned} movimenti spostati in 'Altro'.",
                        )
                    else:
                        st.session_state["category_delete_feedback"] = (
                            "error",
                            "Non è stato possibile eliminare la categoria.",
                        )
                    st.rerun()
            with no_col:
                if st.button("Annulla eliminazione", width="stretch"):
                    st.session_state.pop(_DELETE_CATEGORY_KEY, None)
                    st.rerun()
    elif st.button("Elimina categoria", width="stretch"):
        st.session_state[_DELETE_CATEGORY_KEY] = True
        st.rerun()


@st.dialog("Rimuovi conto", on_dismiss=_close_account_dialog)
def _account_delete_dialog(account: str, df) -> None:
    account_df = df[df["account"] == account] if df is not None else df
    movements_count = 0 if account_df is None or account_df.empty else len(account_df)
    render_html(
        f"""
        <div class="ft-export-dialog" style="padding:2px 0 8px 0;">
          <div class="ft-appearance-chip" style="width:fit-content;">
            <span class="ft-appearance-chip-dot"></span>
            Irreversibile
          </div>
          <div style="
              margin-top:12px;
              font-family:Fraunces,Georgia,serif;
              font-size:clamp(22px, 2.2vw, 28px);
              font-weight:700;
              color:var(--ft-text);
              line-height:1.2;
          ">{html.escape(account)}</div>
          <div style="
              margin-top:8px;
              font-size:13px;
              line-height:1.45;
              color:var(--ft-muted);
          ">
            Elimina {movements_count} movimenti di questo conto.
            Esporta prima se ti serve una copia.
          </div>
        </div>
        """
    )
    if movements_count and st.button(
        f"Scarica prima i {movements_count} movimenti",
        width="stretch",
        type="secondary",
    ):
        open_export_confirm_dialog(
            account_df,
            file_name=movements_export_filename(
                prefix="conto",
                account=account,
            ),
            context_label=f"Conto {account}",
            dialog_key=f"before_delete_{account}",
        )
        _close_account_dialog()
        st.rerun()

    typed = st.text_input(
        f'Digita "{account}" per confermare',
        key=f"type_delete_account_{account}",
        placeholder=account,
    )
    can_delete = typed.strip() == account
    if can_delete:
        st.caption("Nome corretto — puoi eliminare il conto.")
    else:
        st.caption(f'Scrivi esattamente "{account}" per attivare l\'eliminazione.')

    yes_col, no_col = st.columns(2)
    with yes_col:
        if st.button(
            "Elimina conto",
            width="stretch",
            type="primary" if can_delete else "secondary",
            disabled=not can_delete,
        ):
            deleted = delete_account(account)
            _close_account_dialog()
            st.session_state["account_delete_feedback"] = (
                "success",
                f'Conto "{account}" rimosso. {deleted} movimenti eliminati.',
            )
            st.rerun()
    with no_col:
        if st.button("Annulla", width="stretch"):
            _close_account_dialog()
            st.rerun()


def _render_desktop_storage_paths() -> None:
    st.caption("Percorsi locali e backup di sicurezza.")

    db_path = DB_PATH.resolve()
    config_path = USER_CATEGORY_CONFIG_PATH.resolve()

    col_db, col_config = st.columns(2)

    with col_db:
        with styled_panel():
            _settings_section_header("Database", chip="SQLite")
            _render_copyable_path(str(db_path), key="db")
            st.caption(
                "Contiene i movimenti e le categorie assegnate."
            )

    with col_config:
        with styled_panel():
            _settings_section_header("Configurazione categorie", chip="JSON")
            _render_copyable_path(str(config_path), key="categories")
            st.caption(
                "Contiene icone e regole automatiche "
                "personalizzate."
            )


_SHARED_HOWTO_PC = """
**Come si imposta (una volta sola)**

1. Fai in modo che sul PC ci sia una cartella sincronizzata con Google Drive:
   - **Windows / macOS:** installa *Google Drive per desktop*; Drive compare
     come disco (es. `G:\\Il mio Drive`).
   - **Linux:** Google non ha un'app ufficiale: usa *Insync* (a pagamento) oppure
     *rclone* (gratuito).
2. Dentro Drive crea una cartella, per esempio **FinanceTracker**.
3. Incolla qui sotto il percorso di quella cartella sul PC.

Sul telefono non serve nulla: il backup si salva su Drive con
**☁️ Salva su Drive** e si riapre scegliendo Drive nel selettore dei file.
"""


def _backup_label(item: dict) -> str:
    device = {"pc": "💻 PC", "telefono": "📱 Telefono"}.get(item.get("device") or "", "📦 Backup")
    when = item["when"].strftime("%d/%m/%Y %H:%M") if item.get("when") else ""
    size = f"{max(item.get('size', 0), 1) / 1024:.0f} KB"
    return f"{device} · {when} · {size}"


def _render_shared_folder_settings() -> None:
    """PC: cartella sincronizzata con Google Drive per inviare/prendere i backup."""
    from src.services.backup_service import (
        set_shared_folder,
        shared_folder,
        suggest_shared_folders,
    )

    current = shared_folder()
    with st.expander(
        f"☁️ Cartella condivisa (Google Drive): {current}" if current else "☁️ Cartella condivisa (Google Drive)",
        expanded=current is None and st.session_state.get("shared_folder_open", False),
    ):
        if current is None:
            st.markdown(_SHARED_HOWTO_PC)
            suggestions = suggest_shared_folders()
            if suggestions:
                st.caption("Cartelle di Drive trovate su questo PC:")
                for index, folder in enumerate(suggestions[:3]):
                    target = folder / "FinanceTracker"
                    if st.button(f"📁 {target}", key=f"shared_suggest_{index}", width="stretch"):
                        ok, message = set_shared_folder(str(target))
                        (st.toast if ok else st.error)(message)
                        if ok:
                            st.rerun()
        else:
            st.caption(
                "I backup inviati finiscono qui; Drive li porta sul telefono. "
                "Per ogni dispositivo restano gli ultimi 10."
            )
        with st.container(key="ft_needs_text_folder"):
            path = st.text_input(
                "Percorso della cartella" if current is None else "Cambia cartella",
                placeholder="Es. G:\\Il mio Drive\\FinanceTracker  oppure  ~/gdrive/FinanceTracker",
                key="shared_folder_input",
            )
            c1, c2 = st.columns(2)
        with c1:
            # Percorso vuoto = «togli cartella» per set_shared_folder: qui non deve succedere.
            if st.button("Usa questa cartella", key="ft_text_submit_folder", width="stretch") and path.strip():
                ok, message = set_shared_folder(path)
                if ok:
                    st.toast(message)
                    st.rerun()
                else:
                    st.error(message)
        with c2:
            if current is not None and st.button("Togli cartella", key="shared_off", width="stretch"):
                set_shared_folder(None)
                st.rerun()


_SEND_KEY = "backup_send_prompt"
_BACKUP_RESULT_KEY = "ft_backup_result"


@st.dialog("Backup creato")
def _send_to_drive_dialog() -> None:
    """PC: dopo il backup chiede se inviarlo anche alla cartella condivisa."""
    from pathlib import Path as _Path

    from src.services.backup_service import send_to_shared_folder, shared_folder

    info = st.session_state.get(_SEND_KEY) or {}
    backup_path = _Path(info.get("path", ""))
    st.markdown(f"Salvato in **Download**: `{info.get('saved', backup_path.name)}`")
    folder = shared_folder()
    if folder is None:
        st.caption(
            "Per inviarlo anche a Google Drive imposta prima la cartella condivisa "
            "(qui sotto, in Backup → ☁️ Cartella condivisa)."
        )
        if st.button("Chiudi", width="stretch"):
            st.session_state.pop(_SEND_KEY, None)
            st.session_state["shared_folder_open"] = True
            st.rerun()
        return
    st.markdown("Inviarlo anche alla cartella condivisa (Google Drive)?")
    st.caption(str(folder))
    c1, c2 = st.columns(2)
    with c1:
        if st.button("☁️ Sì, invia", type="primary", width="stretch"):
            try:
                target = send_to_shared_folder(backup_path.read_bytes(), backup_path.name)
            except OSError as error:
                st.error(f"Invio non riuscito: {error}")
                return
            st.session_state.pop(_SEND_KEY, None)
            st.toast(f"Inviato: {target.name}")
            st.rerun()
    with c2:
        if st.button("No", width="stretch"):
            st.session_state.pop(_SEND_KEY, None)
            st.rerun()


def _render_backup_section() -> None:
    """Crea backup (anche su Drive) e unisci/sostituisci da un backup."""
    from src.services.backup_service import (
        LocalFile,
        list_shared_backups,
        shared_folder,
    )

    # ---- crea
    if IS_ANDROID:
        st.caption(
            "Crea uno zip con database e categorie. Salvalo in Download o "
            "direttamente su Google Drive, per aprirlo poi sul PC. "
            "Con ☁️ Salva su Drive si apre la condivisione di Android: scegli "
            "Drive, poi la cartella FinanceTracker e Salva."
        )
        backup_name, backup_bytes = build_backup_bytes()
        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "📦 Salva in Download",
                data=backup_bytes,
                file_name=backup_name,
                mime=ZIP_MIME,
                width="stretch",
                type="primary",
                on_click=mark_backup_done,
                key="android_backup_download",
            )
        with c2:
            # Il prefisso dice alla parte nativa di aprire "Salva in…"
            # (dove si sceglie Google Drive) invece di salvare in Download.
            st.download_button(
                "☁️ Salva su Drive",
                data=backup_bytes,
                file_name=f"ft-saveas--{backup_name}",
                mime=ZIP_MIME,
                width="stretch",
                on_click=mark_backup_done,
                key="android_backup_drive",
                help="Si apre la condivisione: scegli Drive («Salva su Drive») e la cartella FinanceTracker.",
            )
    else:
        st.caption(
            "Crea uno zip con database e categorie e lo salva in Download; "
            "poi puoi inviarlo anche alla cartella di Google Drive."
        )
        if st.session_state.get(_SEND_KEY):
            _send_to_drive_dialog()
        if st.button("📦 Crea backup completo", width="stretch", type="primary"):
            backup_path = create_backup()
            saved = save_to_downloads(backup_path.read_bytes(), backup_path.name)
            st.session_state[_SEND_KEY] = {"path": str(backup_path), "saved": saved.name}
            st.rerun()
        _render_shared_folder_settings()

    # ---- importa
    st.markdown("")
    st.markdown("**Da un backup**")
    st.caption(
        "**Unisci** porta qui quello che c'è nel backup: movimenti nuovi, "
        "modifiche e cancellazioni fatte sull'altro dispositivo (vince la "
        "modifica più recente), senza perdere quello che hai fatto qui. "
        "**Sostituisci** cancella i dati attuali e mette quelli del backup."
    )

    uploaded_backup = None
    source = "Da questo PC"
    if not IS_ANDROID and shared_folder() is not None:
        source = st.segmented_control(
            "Da dove?",
            ["Dalla cartella condivisa", "Da questo PC"],
            default="Dalla cartella condivisa",
            key="backup_source",
        ) or "Dalla cartella condivisa"

    if source == "Dalla cartella condivisa":
        backups = list_shared_backups()
        if not backups:
            st.info(
                "Nella cartella condivisa non ci sono ancora backup. Sul telefono: "
                "Opzioni → Dati → ☁️ Salva su Drive (nella cartella giusta), "
                "poi aspetta che Drive lo porti sul PC."
            )
        else:
            choice = st.selectbox(
                "Backup",
                list(range(len(backups))),
                format_func=lambda index: _backup_label(backups[index]),
                key="shared_backup_choice",
                help="Dal più recente. 📱 = fatto sul telefono, 💻 = su un PC.",
            )
            uploaded_backup = LocalFile(backups[int(choice)]["path"])
    else:
        if not IS_ANDROID:
            st.caption(
                "Se la cartella sembra vuota, scegli «Tutti i file» oppure "
                "trascina lo zip qui."
            )
        uploaded_backup = st.file_uploader(
            "Seleziona un backup (.zip)",
            type=None,
            key="restore_backup_uploader",
        )
        if uploaded_backup is not None:
            suffix = Path(uploaded_backup.name).suffix.lower()
            if suffix not in BACKUP_EXTENSIONS:
                st.error("Formato non supportato. Usa un file backup .zip.")
                uploaded_backup = None

    if uploaded_backup is not None:
        merge_col, replace_col = st.columns(2)
        with merge_col:
            merge_clicked = st.button(
                "➕ Unisci",
                width="stretch",
                type="primary",
                key="backup_merge",
                help="Aggiunge e aggiorna senza perdere nulla di quello che c'è qui.",
            )
        with replace_col:
            replace_clicked = st.button(
                "♻️ Sostituisci tutto",
                width="stretch",
                type="secondary",
                key="backup_replace",
                help="Cancella i dati attuali e mette al loro posto quelli del backup.",
            )
        if merge_clicked or replace_clicked:
            with st.spinner("Unisco il backup…" if merge_clicked else "Ripristino il backup…"):
                if merge_clicked:
                    success, message = merge_backup(uploaded_backup)
                else:
                    success, message = restore_backup(uploaded_backup)
            if success:
                # Mostrato dopo il ricaricamento (un toast lì sparirebbe subito).
                st.session_state[_BACKUP_RESULT_KEY] = message
                st.rerun()
            else:
                st.error(message)

    result = st.session_state.pop(_BACKUP_RESULT_KEY, None)
    if result:
        st.success(result, icon="✅")
        st.toast(result, icon="✅")


def _render_android_storage_info() -> None:
    """
    Su Android: cartella dei dati, backup e blocco dell'app.

    I due riquadri interattivi li riempie la parte nativa dell'app
    (android/web/native.js) al posto dei segnaposto data-ft-widget.
    """
    st.caption("Dove sono i tuoi dati sul telefono.")

    with styled_panel():
        _settings_section_header("Dati dell'app", chip="Privati")
        st.html(
            '<div data-ft-widget="storage">'
            "I dati sono nella memoria dell'app."
            "</div>"
        )

    with styled_panel():
        _settings_section_header("Backup ed export", chip="Download")
        render_html(
            """
            <div style="font-size:14px;line-height:1.5;color:var(--ft-text);">
              I backup (.zip) e gli export Excel si salvano nella cartella
              <b>Download</b> del telefono: li trovi nell'app File e puoi
              inviarli su Drive, via mail o al PC.
            </div>
            """
        )
        st.caption(
            "PC ↔ telefono: crea il backup e salvalo su Google Drive "
            "(☁️ Salva su Drive qui, la cartella condivisa sul PC); "
            "dall'altra parte aprilo e premi Unisci."
        )

    with styled_panel():
        _settings_section_header("Blocco dell'app", chip="Sicurezza")
        st.html(
            '<div data-ft-widget="lock">'
            "Disponibile nell'app Android."
            "</div>"
        )


def show_settings() -> None:
    st.title("Impostazioni")
    st.caption(f"Aspetto, conti, categorie e dati — tutto su {_DEVICE}.")
    render_pending_export_dialog()

    df = load_movements()
    categories = load_category_definitions()
    _render_pending_settings_dialogs(df, categories)

    show_feedback("account_delete_feedback")
    show_feedback("category_feedback")
    show_feedback("keyword_feedback")
    show_feedback("keyword_delete_feedback")
    show_feedback("icon_feedback")
    show_feedback("category_delete_feedback")
    show_feedback("recalculate_feedback")

    tab_appearance, tab_accounts, tab_categories, tab_data, tab_info = st.tabs(
        ["Aspetto", "Conti", "Categorie", "Dati", "Info"]
    )

    with tab_appearance:
        st.caption(f"Tema e colori restano salvati su {_DEVICE}.")

        current_theme = get_theme_mode()
        current_accent = get_accent()
        _, resolved_accent = resolve_palette(current_theme, current_accent)
        current_accent_hex = resolved_accent.accent

        with styled_panel():
            _render_appearance_hero(current_theme, current_accent)

            st.markdown('<div class="ft-appearance-label">Tema</div>', unsafe_allow_html=True)
            theme_cols = st.columns(2, gap="medium")
            for index, theme_id in enumerate(VALID_THEMES):
                with theme_cols[index]:
                    is_selected = theme_id == current_theme
                    _render_theme_card(
                        theme_id,
                        selected=is_selected,
                        accent_hex=current_accent_hex,
                    )
                    if st.button(
                        "In uso" if is_selected else "Seleziona",
                        key=f"appearance_theme_{theme_id}",
                        width="stretch",
                        type="primary" if is_selected else "secondary",
                        disabled=is_selected,
                    ):
                        _apply_appearance(theme_id, current_accent)

            st.markdown(
                '<div class="ft-appearance-label" style="margin-top:18px;">'
                "Colori</div>",
                unsafe_allow_html=True,
            )
            accent_cols = st.columns(len(VALID_ACCENTS), gap="small")
            for index, accent_id in enumerate(VALID_ACCENTS):
                with accent_cols[index]:
                    is_selected = accent_id == current_accent
                    _render_accent_swatch(
                        accent_id,
                        selected=is_selected,
                        theme_id=current_theme,
                    )
                    if st.button(
                        # Sul telefono 4 pulsanti per riga: etichetta corta.
                        "In uso" if is_selected else ("Scegli" if IS_ANDROID else "Seleziona"),
                        key=f"appearance_accent_{accent_id}",
                        width="stretch",
                        type="primary" if is_selected else "secondary",
                        disabled=is_selected,
                    ):
                        _apply_appearance(current_theme, accent_id)

    with tab_accounts:
        st.caption(
            "La liquidità include trasferimenti e saldo iniziale. "
            "Rimuovere un conto cancella i suoi movimenti."
        )

        if df.empty:
            render_html(
                """
                <div class="ft-movement-empty">
                    Nessun conto. Importa o aggiungi un movimento.
                </div>
                """
            )
        else:
            accounts = sorted(df["account"].dropna().unique().tolist())
            for account in accounts:
                account_df = df[df["account"] == account]
                movements_count = len(account_df)
                total = float(account_df["importo"].sum())
                tone = "income" if total >= 0 else "expense"
                with styled_panel(kind="settings"):
                    body_col, amount_col, export_col, action_col = st.columns(
                        [3.4, 1.3, 1.1, 1.15],
                        vertical_alignment="center",
                    )
                    with body_col:
                        render_html(
                            f"""
                            <div class="ft-settings-row">
                              <span class="ft-movement-tone is-{tone}" hidden></span>
                              <div class="ft-movement-title ft-settings-account">
                                {html.escape(str(account))}
                              </div>
                              <div class="ft-movement-meta">
                                {movements_count} movimenti
                              </div>
                            </div>
                            """
                        )
                    with amount_col:
                        render_html(
                            f"""
                            <div class="ft-movement-amount is-{tone}">
                              {euro(total)}
                            </div>
                            """
                        )
                    with export_col:
                        if st.button(
                            "Esporta",
                            type="secondary",
                            key=f"export_account_open_{account}",
                            width="stretch",
                        ):
                            open_export_confirm_dialog(
                                account_df,
                                file_name=movements_export_filename(
                                    prefix="conto",
                                    account=account,
                                ),
                                context_label=f"Conto {account}",
                                dialog_key=f"account_{account}",
                            )
                            st.rerun()
                    with action_col:
                        if st.button(
                            "Rimuovi",
                            key=f"delete_account_{account}",
                            width="stretch",
                        ):
                            st.session_state[_OPEN_ACCOUNT_KEY] = account
                            st.rerun()

    with tab_categories:
        st.caption(
            "Icone e parole chiave per la categorizzazione automatica."
        )
        actions, _ = st.columns([1.2, 2.8])
        with actions:
            if st.button(
                "Nuova categoria",
                type="primary",
                width="stretch",
                key="open_new_category",
            ):
                st.session_state[_NEW_CATEGORY_KEY] = True
                st.rerun()

        st.caption(f"{len(categories)} categorie")
        for category, category_data in categories.items():
            icon = str(category_data["icon"])
            keywords = list(category_data["keywords"])
            used = (
                int((df["categoria"] == category).sum())
                if not df.empty
                else 0
            )
            cat_rgb = _category_rgb(
                get_category_color(category, categories)
            )
            with styled_panel(kind="settings"):
                body_col, action_col = st.columns(
                    [4.6, 1.15],
                    vertical_alignment="center",
                )
                with body_col:
                    render_html(
                        f"""
                        <div class="ft-settings-row"
                             style="--ft-cat-rgb:{cat_rgb};">
                          <div class="ft-movement-title">
                            {html.escape(icon)} {html.escape(category)}
                          </div>
                          <div class="ft-movement-meta">
                            <span class="ft-movement-cat">
                              <span class="ft-movement-cat-dot"></span>
                              {len(keywords)} regole
                            </span>
                            <span>{used} movimenti</span>
                          </div>
                        </div>
                        """
                    )
                with action_col:
                    if st.button(
                        "Apri",
                        key=f"open_cat_{category}",
                        width="stretch",
                        type="secondary",
                    ):
                        st.session_state[_OPEN_CATEGORY_KEY] = category
                        st.rerun()

        with styled_panel(kind="settings"):
            rec_col, btn_col = st.columns(
                [3.4, 1.6],
                vertical_alignment="center",
            )
            pending = len(pending_category_updates())
            if pending == 0:
                pending_text = "Tutto aggiornato."
            elif pending == 1:
                pending_text = "1 movimento da aggiornare."
            else:
                pending_text = f"{pending} movimenti da aggiornare."
            with rec_col:
                render_html(
                    f"""
                    <div class="ft-settings-row">
                      <div class="ft-movement-title">Ricalcolo automatico</div>
                      <div class="ft-movement-meta">
                        Riapplica le regole alle descrizioni già importate.
                        <strong>{pending_text}</strong>
                      </div>
                    </div>
                    """
                )
            with btn_col:
                if st.button(
                    "Aggiorna",
                    width="stretch",
                    # Secondario come «Apri»: lo stile a pillola del pannello
                    # colora il pulsante, non il testo dei primari (restava scuro).
                    type="secondary",
                    key="recalculate_categories",
                    disabled=pending == 0,
                ):
                    updated = recalculate_automatic_categories()
                    st.session_state["recalculate_feedback"] = (
                        "success",
                        f"Categorie aggiornate. "
                        f"Movimenti modificati: {updated}.",
                    )
                    st.rerun()

    with tab_data:
        if IS_ANDROID:
            _render_android_storage_info()
        else:
            _render_desktop_storage_paths()

        movements_count = 0 if df.empty else len(df)
        with styled_panel():
            render_html(
                f"""
                <div class="ft-appearance-chip" style="width:fit-content;margin-bottom:10px;">
                  <span class="ft-appearance-chip-dot"></span>
                  Archivio
                </div>
                <div style="
                    font-family:Fraunces,Georgia,serif;
                    font-size:0.95rem;
                    color:var(--ft-muted);
                    margin-bottom:6px;
                ">Movimenti salvati</div>
                <div style="
                    font-family:Fraunces,Georgia,serif;
                    font-size:2rem;
                    font-weight:700;
                    color:var(--ft-text);
                    letter-spacing:-0.03em;
                ">{movements_count}</div>
                """
            )

        with styled_panel():
            _settings_section_header("Backup", chip="Sicurezza")
            _render_backup_section()

    with tab_info:
        st.caption(
            "App Android offline: dati sul telefono, senza account e senza cloud."
            if IS_ANDROID
            else "App desktop offline: dati sul computer, senza account e senza cloud."
        )

        with styled_panel():
            render_html(
                f"""
                <div class="ft-appearance-chip" style="width:fit-content;margin-bottom:14px;">
                  <span class="ft-appearance-chip-dot"></span>
                  Locale
                </div>
                <div style="
                    font-family:Fraunces,Georgia,serif;
                    font-size:1.35rem;
                    font-weight:700;
                    color:var(--ft-text);
                    letter-spacing:-0.02em;
                    margin-bottom:18px;
                ">FinanceTracker</div>
                <div style="display:grid;gap:12px;">
                  <div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--ft-border);padding-bottom:10px;">
                    <span style="color:var(--ft-muted);">Versione</span>
                    <span style="color:var(--ft-text);font-weight:650;">{html.escape(APP_VERSION)}</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--ft-border);padding-bottom:10px;">
                    <span style="color:var(--ft-muted);">Privacy</span>
                    <span style="color:var(--ft-text);font-weight:650;">Solo locale</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--ft-border);padding-bottom:10px;">
                    <span style="color:var(--ft-muted);">Connessione</span>
                    <span style="color:var(--ft-text);font-weight:650;">Non richiesta</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--ft-border);padding-bottom:10px;">
                    <span style="color:var(--ft-muted);">Database</span>
                    <span style="color:var(--ft-text);font-weight:650;">SQLite sul dispositivo</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;gap:12px;">
                    <span style="color:var(--ft-muted);">Sviluppatore</span>
                    <span style="color:var(--ft-text);font-weight:650;">Carlo La Sala</span>
                  </div>
                </div>
                """
            )

        render_html(
            """
            <div style="
                text-align:center;
                color:var(--ft-muted);
                line-height:1.7;
                margin-top:8px;
                padding:18px 8px;
            ">
                <strong style="color:var(--ft-text);">FinanceTracker</strong><br>
                Personal Finance Manager<br><br>
                © 2026 Carlo La Sala
            </div>
            """
        )
