
import re


def clean_text(text):
    """Remove common Telegram Markdown characters for matching."""
    return re.sub(r"[*_`]", "", text or "").upper()


def classify_message(message):
    text = clean_text(message)

    # Target reached
    match = re.search(
        r"\b(?:TP|TARGET)\s*#?\s*(10|[1-9])\s*"
        r"(?:HIT|REACHED|DONE|COMPLETED)\b",
        text
    )
    if match:
        return {
            "type": "TP_HIT",
            "target_number": int(match.group(1))
        }

    # Stop loss hit
    if re.search(
        r"\b(?:SL|STOP\s*LOSS)\s*"
        r"(?:HIT|TRIGGERED|REACHED)\b",
        text
    ):
        return {"type": "SL_HIT", "target_number": None}

    # Stop loss changed
    if re.search(
        r"\b(?:SL|STOP\s*LOSS)\s*"
        r"(?:UPDATED|MOVED|CHANGED)\b",
        text
    ) or re.search(
        r"\bMOVE\s+(?:SL|STOP\s*LOSS)\b",
        text
    ):
        return {"type": "SL_UPDATED", "target_number": None}

    # Breakeven
    if re.search(
        r"\bBREAKEVEN\b|\bBREAK\s*EVEN\b",
        text
    ):
        return {"type": "BREAKEVEN", "target_number": None}

    # Trade closed
    if re.search(
        r"\bTRADE\s+(?:CLOSED|CLOSE|COMPLETED)\b"
        r"|\bCLOSED\s+IN\s+(?:PROFIT|LOSS)\b",
        text
    ):
        return {"type": "TRADE_CLOSED", "target_number": None}

    return {"type": "UNKNOWN", "target_number": None}


def is_signal_update(text):
    return classify_message(text)["type"] != "UNKNOWN"


def get_number(text, labels):
    for label in labels:
        pattern = (
            rf"\b{re.escape(label)}\b\s*[:=@\-]?\s*"
            rf"`?(\d+(?:\.\d+)?)"
        )

        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return float(match.group(1))

    return None


def parse_signal(message):
    text = clean_text(message)

    if is_signal_update(text):
        return None

    if re.search(r"\b(SHORT|SELL)\b", text):
        direction = "SHORT"
    elif re.search(r"\b(LONG|BUY)\b", text):
        direction = "LONG"
    else:
        return None

    symbol_match = re.search(
        r"#?\s*([A-Z0-9]{1,15})\s*/?\s*USDT\b",
        text
    )

    if not symbol_match:
        return None

    symbol = symbol_match.group(1) + "USDT"

    entry = get_number(text, ["ENTRY PRICE", "ENTRY"])
    stop_loss = get_number(text, ["STOP LOSS", "STOPLOSS", "SL"])

    if entry is None or stop_loss is None:
        return None

    targets = {}

    for number in range(1, 11):
        target = get_number(
            text,
            [f"TARGET {number}", f"TP{number}", f"TP {number}"]
        )
        targets[f"tp{number}"] = target

    tp1 = targets["tp1"]

    if tp1 is None:
        return None

    if direction == "LONG":
        if not stop_loss < entry < tp1:
            return None

        previous = tp1

        for number in range(2, 11):
            target = targets[f"tp{number}"]
            if target is not None:
                if target <= previous:
                    return None
                previous = target

    else:
        if not tp1 < entry < stop_loss:
            return None

        previous = tp1

        for number in range(2, 11):
            target = targets[f"tp{number}"]
            if target is not None:
                if target >= previous:
                    return None
                previous = target

    return {
        "symbol": symbol,
        "direction": direction,
        "entry": entry,
        "stop_loss": stop_loss,
        **targets,
        "status": "PARSED_NOT_EXECUTED"
    }
