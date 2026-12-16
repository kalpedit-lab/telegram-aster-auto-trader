
import asyncio
import json
import uuid

from trade_store import (
    create_trade,
    activate_trade,
    record_target_execution,
    get_trade_by_id
)


async def main():
    signal = {
        "symbol": "LPTUSDT",
        "direction": "SHORT",
        "entry": 0.741,
        "stop_loss": 0.91059,
        "tp1": 0.7253,
        "tp2": 0.7164,
        "tp3": 0.71074
    }

    chat_id = "-1002450079596"
    message_id = "TARGET-TEST-" + str(uuid.uuid4())

    trade = await create_trade(chat_id, message_id, signal)
    trade_id = trade["trade_id"]

    assert await activate_trade(trade_id, 100.0)

    # TP1: close 50%
    assert await record_target_execution(trade_id, 1, 50.0)
    assert not await record_target_execution(trade_id, 1, 50.0)

    current = await get_trade_by_id(trade_id)
    assert current["remaining_quantity"] == 50.0

    # TP2: close 10%
    assert await record_target_execution(trade_id, 2, 10.0)

    current = await get_trade_by_id(trade_id)
    assert current["remaining_quantity"] == 40.0

    # TP3: close remaining 40%
    assert await record_target_execution(trade_id, 3, 40.0)

    current = await get_trade_by_id(trade_id)

    assert current["remaining_quantity"] == 0
    assert current["status"] == "CLOSED"

    actual_targets = json.loads(current["executed_targets_json"])
    print("Stored target history:", actual_targets)
    assert actual_targets == [1, 2, 3]

    # No further exits allowed after closure
    assert not await record_target_execution(trade_id, 4, 1.0)

    print("Trade activation: PASS")
    print("TP1 partial exit tracking: PASS")
    print("Duplicate TP protection: PASS")
    print("TP2 partial exit tracking: PASS")
    print("Final target closure: PASS")
    print("Closed trade protection: PASS")
    print("ALL TARGET TRACKING TESTS PASSED")


asyncio.run(main())
