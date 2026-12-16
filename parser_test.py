
from signal_parser import parse_signal

lpt_signal = """
#LPT/USDT - Short🔴

Entry: 0.741
Stop Loss: 0.91059

Target 1: 0.7253
Target 2: 0.7164
Target 3: 0.71074
Target 4: 0.70066
Target 5: 0.69509
Target 6: 0.69375
Target 7: 0.68526
Target 8: 0.68326
Target 9: 0.67886
Target 10: 0.67496

Leverage: x42
"""

result = parse_signal(lpt_signal)

print("========== LPT REAL SIGNAL TEST ==========")

if not result:
    raise SystemExit("FAIL: LPT signal not recognized")

print("PASS: Signal recognized")
print("Symbol:", result["symbol"])
print("Direction:", result["direction"])
print("Entry:", result["entry"])
print("Stop Loss:", result["stop_loss"])

for number in range(1, 11):
    print(f"TP{number}:", result[f"tp{number}"])

assert result["symbol"] == "LPTUSDT"
assert result["direction"] == "SHORT"
assert result["entry"] == 0.741
assert result["stop_loss"] == 0.91059

for number in range(1, 11):
    assert result[f"tp{number}"] is not None

assert "leverage" not in result

print("\nALL LPT TESTS PASSED")
