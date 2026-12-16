
import asyncio
from d1_store import save_signal

async def main():
    test_signal = {
        "symbol": "LPTUSDT",
        "direction": "SHORT",
        "entry": 0.741,
        "stop_loss": 0.91059,
        "status": "PARSED_NOT_EXECUTED",
        **{
            f"tp{i}": price
            for i, price in enumerate([
                0.7253, 0.7164, 0.71074, 0.70066, 0.69509,
                0.69375, 0.68526, 0.68326, 0.67886, 0.67496
            ], start=1)
        }
    }

    chat_id = "-1002450079596"
    message_id = "LPT-D1-TEST-001"

    first = await save_signal(chat_id, message_id, test_signal)
    second = await save_signal(chat_id, message_id, test_signal)

    print("First insertion:", first)
    print("Duplicate insertion:", second)

    if first and not second:
        print("ALL 10 TARGET D1 TESTS PASSED")
    else:
        raise RuntimeError("D1 test failed")

asyncio.run(main())
