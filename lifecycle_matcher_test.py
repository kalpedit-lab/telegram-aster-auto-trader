
from lifecycle_matcher import (
    extract_update_identity,
    choose_match
)

# Identity extraction
result = extract_update_identity(
    "TP1 HIT #LPT/USDT SHORT"
)

assert result["symbol"] == "LPTUSDT"
assert result["direction"] == "SHORT"

print("Symbol extraction: PASS")
print("Direction extraction: PASS")

# Unique match
result = choose_match([
    {"trade_id": "TRADE-001"}
])

assert result["status"] == "MATCHED"
assert result["trade"]["trade_id"] == "TRADE-001"

print("Unique trade matching: PASS")

# Ambiguous match
result = choose_match([
    {"trade_id": "TRADE-001"},
    {"trade_id": "TRADE-002"}
])

assert result["status"] == "AMBIGUOUS"
assert result["trade"] is None

print("Ambiguous trade protection: PASS")

# No match
result = choose_match([])

assert result["status"] == "UNMATCHED"

print("Unmatched event protection: PASS")
print("ALL MATCHER TESTS PASSED")
