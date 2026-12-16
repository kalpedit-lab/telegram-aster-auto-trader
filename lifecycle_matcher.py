
import re


def extract_update_identity(message):
    text = (message or "").upper()

    symbol_match = re.search(
        r"#?\s*([A-Z0-9]{1,15})\s*/?\s*USDT\b",
        text
    )

    direction = None

    if re.search(r"\b(SHORT|SELL)\b", text):
        direction = "SHORT"
    elif re.search(r"\b(LONG|BUY)\b", text):
        direction = "LONG"

    return {
        "symbol": (
            symbol_match.group(1) + "USDT"
            if symbol_match else None
        ),
        "direction": direction
    }


def choose_match(candidates):
    """
    Only accept one unique candidate.
    Never guess between multiple trades.
    """
    if len(candidates) == 1:
        return {
            "status": "MATCHED",
            "trade": candidates[0]
        }

    if len(candidates) > 1:
        return {
            "status": "AMBIGUOUS",
            "trade": None
        }

    return {
        "status": "UNMATCHED",
        "trade": None
    }
