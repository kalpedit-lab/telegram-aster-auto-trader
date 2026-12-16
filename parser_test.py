
from signal_parser import parse_signal

samples = [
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

for number, message in enumerate(samples, start=1):
    print(f"\n========== SAMPLE {number} ==========")

    result = parse_signal(message)

    if result:
        print("PASS: Signal parsed")
        print(result)
    else:
        print("FAIL: Signal not recognized")
        raise SystemExit(1)

print("\nALL PARSER TESTS PASSED")
