
from signal_parser import classify_message, parse_signal


tests = [
    ("TP1 HIT", "TP_HIT", 1),
    ("TP 2 REACHED", "TP_HIT", 2),
    ("TARGET 3 DONE", "TP_HIT", 3),
    ("TP10 HIT", "TP_HIT", 10),
    ("SL HIT", "SL_HIT", None),
    ("STOP LOSS HIT", "SL_HIT", None),
    ("SL UPDATED", "SL_UPDATED", None),
    ("MOVE SL", "SL_UPDATED", None),
    ("BREAKEVEN", "BREAKEVEN", None),
    ("BREAK EVEN", "BREAKEVEN", None),
    ("TRADE CLOSED", "TRADE_CLOSED", None),
    ("CLOSED IN PROFIT", "TRADE_CLOSED", None),
]

for message, expected_type, expected_target in tests:
    result = classify_message(message)

    assert result["type"] == expected_type, (
        message, result
    )
    assert result["target_number"] == expected_target, (
        message, result
    )

    assert parse_signal(message) is None

    print(f"PASS: {message}")


signal = """
#LPT/USDT SHORT
Entry: 0.741
Stop Loss: 0.91059
TP1: 0.7253
TP2: 0.7164
TP3: 0.71074
"""

parsed = parse_signal(signal)

assert parsed is not None
assert parsed["symbol"] == "LPTUSDT"
assert parsed["direction"] == "SHORT"

print("New signal classification: PASS")
print("ALL LIFECYCLE PARSER TESTS PASSED")
