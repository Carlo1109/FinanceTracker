import re


def euro(value: float) -> str:
    return (
        f"{value:,.2f}\u00a0€"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def signed_euro(value: float) -> str:
    sign = "+" if value >= 0 else ""
    return f"{sign}{euro(value)}"


def movement_type_from_amount(amount: float) -> str:
    """Classifica l'importo: zero non conta come uscita."""
    if amount > 0:
        return "Entrata"

    if amount < 0:
        return "Uscita"

    return "Entrata"


def parse_euro(text: str) -> float | None:
    """
    Importo scritto a mano: «12,50», «12.50», «1.234,56», «1.234» (mille).

    None se non è un importo valido e maggiore di zero.
    """
    cleaned = re.sub(r"[\s€]", "", str(text or ""))
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?|\d+,\d{1,2}", cleaned):
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif not re.fullmatch(r"\d+(\.\d{1,2})?", cleaned):
        return None
    return float(cleaned) or None
