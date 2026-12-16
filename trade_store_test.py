
import asyncio
from trade_store import create_trade

async def main():
    signal = {
        "symbol": "LPTUSDT",
        "direction": "SHORT",
        "entry": 0.741,
        "stop_loss": 0.91059,
        "tp1": 0.7253,
        "tp2": 0.7164,
        "tp3": 0.71074,
        "tp4": 0.70066,
        "tp5": 0.69509,
        "tp6": 0.69375,
        "tp7": 0.68526,
        "tp8": 0.68326,
        "tp9": 0.67886,
        "tp10": 0.67496,
    }

    chat_id = "-1002450079596"
    message_id = "TRADE-STORE-TEST-001"

    first = await create_trade(chat_id, message_id, signal)
    second = await create_trade(chat_id, message_id, signal)

    assert first["trade_id"] == second["trade_id"]
    assert first["symbol"] == "LPTUSDT"
    assert first["status"] == "PENDING"

    print("Trade creation: PASS")
    print("Duplicate prevention: PASS")
    print("Trade ID consistency: PASS")
    print("ALL TRADE STORE TESTS PASSED")

asyncio.run(main())
