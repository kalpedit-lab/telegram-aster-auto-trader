
import asyncio
from d1_store import save_signal

async def main():
    test_signal = {
        "symbol": "SOLUSDT",
        "direction": "SHORT",
        "entry": 55.50,
        "stop_loss": 56.11,
        "tp1": 54.59,
        "tp2": 53.67,
        "tp3": None
    }

    chat_id = "-1002450079596"
    message_id = "PYTHON-D1-TEST-001"

    first = await save_signal(chat_id, message_id, test_signal)
    print("First insertion:", first)

    second = await save_signal(chat_id, message_id, test_signal)
    print("Duplicate insertion:", second)

    if first is True and second is False:
        print("ALL D1 PYTHON TESTS PASSED")
    else:
        raise RuntimeError("D1 integration test failed")

if __name__ == "__main__":
    asyncio.run(main())
