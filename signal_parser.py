
import re


def is_signal_update(text):
    update_patterns = [
        r"\bTP\s*[1-9]\d*\s*(?:HIT|REACHED|DONE)\b",
        r"\bTARGET\s*[1-9]\d*\s*(?:HIT|REACHED|DONE)\b",
        r"\bSL\s*(?:HIT|UPDATED|MOVED)\b",
        r"\bSTOP\s*LOSS\s*(?:HIT|UPDATED|MOVED)\b",
        r"\bMOVE\s+(?:SL|STOP\s*LOSS)\b",
        r"\bBREAKEVEN\b",
        r"\bBREAK\s*EVEN\b",
        r"\bTRADE\s+(?:CLOSED|CLOSE|COMPLETED)\b",
        r"\bCLOSED\s+IN\s+(?:PROFIT|LOSS)\b",
    ]

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in update_patterns
    )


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
    text = message.upper()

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
    stop_loss = get_number(
        text, ["STOP LOSS", "STOPLOSS", "SL"]
    )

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
