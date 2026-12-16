from signal_parser import parse_signal

# Test 1: LPT signal with 10 targets
lpt = """
#LPT/USDT - Short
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

# Test 2: SOL signal
sol = """
SOLUSDT SHORT
Entry: 55.5
SL: 56.11
TP1: 54.59
TP2: 53.67
"""

# Test 3: Lifecycle updates — must be ignored
updates = [
    "TP1 HIT",
    "TP2 REACHED",
    "SL MOVED",
    "STOP LOSS UPDATED",
    "BREAKEVEN",
    "TRADE CLOSED IN PROFIT",
]

assert parse_signal(lpt)["symbol"] == "LPTUSDT"
assert parse_signal(lpt)["tp10"] == 0.67496

assert parse_signal(sol)["symbol"] == "SOLUSDT"
assert parse_signal(sol)["tp2"] == 53.67

for update in updates:
    assert parse_signal(update) is None, f"Update incorrectly parsed: {update}"

print("LPT 10-target test: PASS")
print("SOL signal test: PASS")
print("6 lifecycle update tests: PASS")
print("ALL PARSER TESTS PASSED")
