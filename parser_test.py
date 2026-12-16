
import re
from signal_parser import parse_signal

message = """
#W/USDT - Short
Entry: 0.00640
Stop Loss: 0.00675
Target 1: 0.00620
Target 2: 0.00600
Target 3: 0.00580
"""

print("DIRECTION:", bool(re.search(r"\b(SHORT|SELL)\b", message, re.I)))

symbol = re.search(
    r"#?\s*([A-Z0-9]{1,15})\s*/?\s*USDT\b",
    message.upper()
)
print("SYMBOL:", symbol.group(1) if symbol else "NOT FOUND")

print("PARSER RESULT:")
print(parse_signal(message))
