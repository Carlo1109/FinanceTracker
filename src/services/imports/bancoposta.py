from __future__ import annotations

from typing import Any

import pandas as pd

from src.services.imports.base import BankImporterInfo, read_bank_excel
from src.services.imports.normalize import finalize_movements


_COLUMNS = {
    "Data Contabile": "data_operazione",
    "Data Valuta": "data_valuta",
    "Addebiti (euro)": "addebiti",
    "Accrediti (euro)": "accrediti",
    "Descrizione operazioni": "descrizione",
}


class BancoPostaImporter:
    info = BankImporterInfo(
        id="bancoposta",
        label="BancoPosta Excel",
        account="BancoPosta",
        extensions=(".xlsx", ".xls"),
        help_text=(
            "Lista movimenti del conto BancoPosta in Excel (.xlsx / .xls). "
            "Per la carta PostePay scegli «PostePay Excel». "
            "Se la cartella sembra vuota, scegli «Tutti i file»."
        ),
    )

    def parse(self, uploaded_file: Any) -> pd.DataFrame:
        raw = read_bank_excel(uploaded_file, header=None)

        # Sopra la tabella ci sono periodo, intestatario e saldo: si cerca
        # la riga delle colonne invece di contare le righe.
        is_header = raw.apply(
            lambda row: set(_COLUMNS) <= {str(cell).strip() for cell in row},
            axis=1,
        )
        if not is_header.any():
            raise ValueError(
                "File BancoPosta non valido. Colonne attese: " + ", ".join(_COLUMNS)
            )
        header = is_header.idxmax()
        df = raw.loc[header + 1 :].copy()
        df.columns = [str(cell).strip() for cell in raw.loc[header]]
        df = df.rename(columns=_COLUMNS)

        for column in ("addebiti", "accrediti"):
            df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)
        # Gli addebiti nel file sono positivi: qui le uscite hanno il meno.
        df["importo"] = df["accrediti"] - df["addebiti"].abs()
        df["descrizione"] = (
            df["descrizione"].fillna("").astype(str).str.split().str.join(" ")
        )
        df["descrizione_completa"] = ""
        df["stato"] = ""

        return finalize_movements(df)
