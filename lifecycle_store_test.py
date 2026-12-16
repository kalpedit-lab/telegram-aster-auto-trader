
import asyncio
import uuid

from d1_store import save_lifecycle_event


async def main():
    chat_id = "-1002450079596"
    message_id = "LIFECYCLE-TEST-" + str(uuid.uuid4())

    first = await save_lifecycle_event(
        chat_id,
        message_id,
        "TP1 HIT",
        "TP_HIT",
        1,
        "NEW_MESSAGE"
    )

    duplicate = await save_lifecycle_event(
        chat_id,
        message_id,
        "TP1 HIT",
        "TP_HIT",
        1,
        "NEW_MESSAGE"
    )

    edited = await save_lifecycle_event(
        chat_id,
        message_id,
        "TP2 HIT",
        "TP_HIT",
        2,
        "EDITED_MESSAGE"
    )

    assert first is True
    assert duplicate is False
    assert edited is True

    print("First lifecycle event: PASS")
    print("Duplicate protection: PASS")
    print("Edited message storage: PASS")
    print("ALL LIFECYCLE STORE TESTS PASSED")


asyncio.run(main())
