import streamlit as st

from src.components.cards import styled_panel
from src.components.date_input import themed_date_input
from src.services.analytics import (
    is_initial_balance_category,
    is_loan_category,
    is_non_operating_category,
    is_transfer_category,
)
from src.services.categories import (
    categorize,
    get_category_icon,
    get_category_names,
)
from src.services.movement_service import (
    account_choices,
    add_manual_movement,
    load_movements,
)
from src.utils.formatting import euro, parse_euro


# Cresce a ogni salvataggio: chiavi nuove = campi di nuovo vuoti.
_FORM_KEY = "manual_form"


def _suggest_category(description_key: str, category_key: str) -> None:
    """Propone la categoria dalle parole chiave, senza toccare una scelta tua."""
    suggestion_key = f"{category_key}_suggested"
    chosen = st.session_state.get(category_key)
    if chosen and chosen != st.session_state.get(suggestion_key):
        return
    guess = categorize(st.session_state[description_key])
    # «Altro» = nessuna parola chiave trovata: meglio lasciar scegliere.
    guess = None if guess == "Altro" else guess
    st.session_state[category_key] = guess
    st.session_state[suggestion_key] = guess


def _accounts() -> tuple[list[str], str]:
    """Conti disponibili e quello dell'ultimo movimento inserito a mano."""
    movements = load_movements()
    accounts = account_choices(*movements["account"].dropna().astype(str))
    manual = movements[movements["source"] == "Manuale"]
    if manual.empty:
        return accounts, accounts[0]
    last = str(manual.loc[manual["id"].idxmax(), "account"])
    return accounts, last if last in accounts else accounts[0]


def show_manual_entry() -> None:
    st.title("Nuovo movimento")
    st.caption(
        "Aggiungi manualmente una spesa o un'entrata "
        "non presente negli import."
    )

    form = st.session_state.get(_FORM_KEY, 0)
    description_key = f"manual_description_{form}"
    category_key = f"manual_category_{form}"

    with styled_panel():
        with st.container(key="ft_entry_type"):
            movement_type = st.segmented_control(
                "Tipo movimento",
                ["Uscita", "Entrata"],
                default="Uscita",
                required=True,
                width="stretch",
                key=f"manual_type_{form}",
            )

        with st.container(key="ft_amount"):
            # Testo e non number_input: lì «12,50» poteva diventare 1250.
            amount_text = st.text_input(
                "Importo (€)",
                placeholder="0,00",
                key=f"manual_amount_{form}",
            )
        amount = parse_euro(amount_text)

        description_col, category_col = st.columns(2)
        with description_col:
            description = st.text_input(
                "Descrizione",
                placeholder="Es. Gelato, rimborso, spesa contanti...",
                key=description_key,
                on_change=_suggest_category,
                args=(description_key, category_key),
            )
        with category_col:
            category = st.selectbox(
                "Categoria",
                get_category_names(),
                index=None,
                placeholder="Scegli una categoria",
                format_func=lambda name: f"{get_category_icon(name)} {name}",
                key=category_key,
            )

        if category and is_transfer_category(category):
            st.caption(
                "I trasferimenti non entrano in entrate o uscite, "
                "ma contano nel saldo del conto."
            )
        elif category and is_initial_balance_category(category):
            st.caption(
                "Il saldo iniziale non è un’entrata: serve a far "
                "quadrare il saldo reale del conto."
            )
        elif category and is_loan_category(category):
            st.caption(
                "Gli anticipi e i recuperi non entrano in entrate o uscite, "
                "ma contano nel saldo del conto. "
                "Andata e ritorno nella stessa categoria."
            )

        date_col, account_col = st.columns(2)
        with date_col:
            movement_date = themed_date_input("Data", key=f"manual_date_{form}")
        with account_col:
            accounts, last_account = _accounts()
            account = st.pills(
                "Conto",
                accounts,
                default=last_account,
                required=True,
                key=f"manual_account_{form}",
            )

        is_special = False
        speciale_mesi = 0
        with st.expander("Altri dettagli", key=f"manual_more_{form}"):
            notes = st.text_area(
                "Note",
                placeholder="Opzionale",
                height=68,
                key=f"manual_notes_{form}",
            )
            if movement_type == "Uscita" and not (
                category and is_non_operating_category(category)
            ):
                is_special = st.checkbox(
                    "Spesa speciale",
                    key=f"manual_speciale_{form}",
                    help=(
                        "Segna spese fuori dalla normalità. "
                        "Opzionale: ripartiscile sui mesi "
                        "(es. abbonamento annuale su 12). "
                        "0 mesi = esclusa dalla media giornaliera; "
                        "l'importo intero resta nei totali."
                    ),
                )
            if is_special:
                speciale_mesi = int(
                    st.number_input(
                        "Ripartisci su mesi",
                        min_value=0,
                        max_value=60,
                        value=0,
                        step=1,
                        key=f"manual_speciale_mesi_{form}",
                        help=(
                            "Quanti mesi usare nella media giornaliera. "
                            "0 = esclusa del tutto dalla media "
                            "(resta nei totali)."
                        ),
                    )
                )
                if speciale_mesi > 0 and amount:
                    st.caption(
                        f"Nella media: {euro(amount / speciale_mesi)}/mese "
                        f"per {speciale_mesi} mesi."
                    )

        submitted = st.button(
            "Salva movimento",
            width="stretch",
            type="primary",
        )

    # In fondo alla pagina: quando l'avviso scade i campi sopra non si spostano,
    # altrimenti si perderebbe il testo che stai scrivendo.
    if st.session_state.get("movements_undo") or st.session_state.get("movements_toast"):
        from src.pages.movements import render_movement_popups

        render_movement_popups()

    if not submitted:
        return
    if amount is None:
        st.error("Inserisci un importo valido, per esempio 12,50.")
        return
    if not description.strip():
        st.error("Inserisci una descrizione.")
        return
    if not category:
        st.error("Scegli una categoria.")
        return

    movement_id = add_manual_movement(
        movement_date=movement_date,
        description=description.strip(),
        amount=amount,
        category=category,
        movement_type=movement_type,
        account=account,
        notes=notes.strip(),
        speciale=is_special,
        speciale_mesi=speciale_mesi,
    )

    from src.pages.movements import queue_undo

    queue_undo(
        restore=[],
        delete_ids=[movement_id],
        label=f"Salvato: {euro(amount)} in {category}",
        check="income" if movement_type == "Entrata" else "expense",
    )
    st.session_state[_FORM_KEY] = form + 1
    st.rerun()
