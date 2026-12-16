
from trade_manager import calculate_tp_exits


# Test 1: 3 targets
result = calculate_tp_exits([100, 95, 90])

assert [x["close_percent"] for x in result] == [
    50.0, 10.0, 40.0
]

# Test 2: 5 targets
result = calculate_tp_exits([100, 95, 90, 85, 80])

assert [x["close_percent"] for x in result] == [
    50.0, 10.0, 10.0, 30.0
]

# Test 3: 10 targets
result = calculate_tp_exits(
    [100, 95, 90, 85, 80, 75, 70, 65, 60, 55]
)

assert [x["close_percent"] for x in result] == [
    50.0, 10.0, 10.0, 10.0, 10.0, 10.0
]

# Test 4: One target
result = calculate_tp_exits([100])

assert [x["close_percent"] for x in result] == [50.0]

# Test 5: Invalid empty targets
try:
    calculate_tp_exits([])
    raise AssertionError("Empty targets should fail")
except ValueError:
    pass

print("3-target exit test: PASS")
print("5-target exit test: PASS")
print("10-target exit test: PASS")
print("1-target exit test: PASS")
print("Empty-target validation: PASS")
print("ALL TRADE MANAGER TESTS PASSED")
