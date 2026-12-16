
from config import (
    MARGIN_PERCENT,
    LEVERAGE,
    MAX_OPEN_TRADES,
    MAX_TOTAL_MARGIN_PERCENT
)


def calculate_position(balance, entry_price, open_trades):
    if balance <= 0 or entry_price <= 0:
        return {"accepted": False, "reason": "Invalid balance or entry"}

    if len(open_trades) >= MAX_OPEN_TRADES:
        return {"accepted": False, "reason": "Maximum 3 open trades reached"}

    margin = balance * MARGIN_PERCENT
    max_total_margin = balance * MAX_TOTAL_MARGIN_PERCENT

    current_margin = sum(
        trade.get("margin", 0) for trade in open_trades
    )

    if current_margin + margin > max_total_margin:
        return {"accepted": False, "reason": "Margin allocation limit reached"}

    position_value = margin * LEVERAGE
    quantity = position_value / entry_price

    return {
        "accepted": True,
        "balance": balance,
        "margin": round(margin, 4),
        "leverage": LEVERAGE,
        "position_value": round(position_value, 4),
        "quantity": quantity,
        "remaining_margin_limit": round(
            max_total_margin - current_margin - margin, 4
        )
    }
