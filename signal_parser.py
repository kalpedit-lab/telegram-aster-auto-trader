
import re


def get_number(text, labels):
    for label in labels:
        pattern = (
            rf"\b{label}\b\s*[:=@\-]?\s*"
            rf"`?(\d+(?:\.\d+)?)"
        )
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return float(match.group(1))

    return None


def parse_signal(message):
    text = message.upper()

    # Direction
    if re.search(r"\b(SHORT|SELL)\b", text):
        direction = "SHORT"
    elif re.search(r"\b(LONG|BUY)\b", text):
        direction = "LONG"
    else:
        return None

    # Symbol: supports W/USDT, #W/USDT, SOLUSDT
    symbol_match = re.search(
        r"#?\s*([A-Z0-9]{1,15})\s*/?\s*USDT\b",
        text
    )

    if not symbol_match:
        return None

    symbol = symbol_match.group(1) + "USDT"

    # Prices
    entry = get_number(text, ["ENTRY PRICE", "ENTRY"])
    stop_loss = get_number(text, ["STOP LOSS", "STOPLOSS", "SL"])

    tp1 = get_number(text, ["TARGET 1", "TP1", "TARGET"])
    tp2 = get_number(text, ["TARGET 2", "TP2"])
    tp3 = get_number(text, ["TARGET 3", "TP3"])

    if entry is None or stop_loss is None or tp1 is None:
        return None

    # Validate price direction
    if direction == "LONG":
        if not (stop_loss < entry < tp1):
            return None
        if tp2 is not None and tp2 <= tp1:
            return None
        if tp3 is not None and tp2 is not None and tp3 <= tp2:
            return None

    else:
        if not (tp1 < entry < stop_loss):
            return None
        if tp2 is not None and tp2 >= tp1:
            return None
        if tp3 is not None and tp2 is not None and tp3 >= tp2:
            return None

    return {
        "symbol": symbol,
        "direction": direction,
        "entry": entry,
        "stop_loss": stop_loss,
        "tp1": tp1,
        "tp2": tp2,
        "tp3": tp3,
        "status": "PARSED_NOT_EXECUTED"
    }
