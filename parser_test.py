
from signal_parser import parse_signal

# New trading signals
valid_signals = [
    """
    🔴 SHORT SOLUSDT
    Entry: 55.50
    SL: 56.11
    TP1: 54.59
    TP2: 53.67
    """,
    """
    #W/USDT - Short
    Entry: 0.00640
    Stop Loss: 0.00675
    Target 1: 0.00620
    Target 2: 0.00600
    Target 3: 0.00580
    """
]

# Trade updates that must be ignored
updates = [
    "SOLUSDT TP1 HIT",
    "WUSDT TP2 REACHED",
    "SOLUSDT SL HIT",
    "Move SL to breakeven",
    "Trade closed in profit",
    "Stop Loss Updated"
]

print("========== NEW SIGNAL TESTS ==========")

for number, message in enumerate(valid_signals, start=1):
    result = parse_signal(message)

    if result:
        print(f"PASS: Signal {number}: {result['symbol']}")
    else:
        print(f"FAIL: Signal {number}")
        raise SystemExit(1)

print("\n========== UPDATE FILTER TESTS ==========")

for message in updates:
    result = parse_signal(message)

    if result is None:
        print(f"PASS: Ignored update: {message}")
    else:
        print(f"FAIL: Update incorrectly parsed: {message}")
        raise SystemExit(1)

print("\nALL TESTS PASSED")
