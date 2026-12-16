
from trade_manager import calculate_tp_exits

# 3 targets: 50%, 10%, 40%
result = calculate_tp_exits([100, 95, 90])
assert [x["close_percent"] for x in result] == [50, 10, 40]

# 5 targets: 50%, 10%, 10%, 10%, 20%
result = calculate_tp_exits([100, 95, 90, 85, 80])
assert [x["close_percent"] for x in result] == [50, 10, 10, 10, 20]

# 10 targets: position closes at TP6
result = calculate_tp_exits(
    [100, 95, 90, 85, 80, 75, 70, 65, 60, 55]
)
assert [x["close_percent"] for x in result] == [
    50, 10, 10, 10, 10, 10
]

# 1 target: close 100%
result = calculate_tp_exits([100])
assert [x["close_percent"] for x in result] == [100]

# Empty targets must fail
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
