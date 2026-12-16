
import asyncio
import logging
import os

from telethon import TelegramClient, events
from telethon.sessions import StringSession

from config import ALLOWED_CHAT_ID
from signal_parser import parse_signal, classify_message
from d1_store import (
    save_signal,
    save_lifecycle_event,
    match_lifecycle_event
)

logging.basicConfig(level=logging.INFO)


async def process_message(event, source):
    message_id = str(event.message.id)
    chat_id = str(event.chat_id)
    message = event.raw_text or ""

    if not message.strip():
        return

    reply_to = None

    if event.message.reply_to:
        reply_to = event.message.reply_to.reply_to_msg_id

    signal = parse_signal(message)

    if signal:
        saved = await save_signal(chat_id, message_id, signal)

        if saved:
            print("NEW SIGNAL SAVED:", signal["symbol"])
        elif source == "EDITED_MESSAGE":
            print("Existing signal message edited:", message_id)

            saved = await save_lifecycle_event(
                chat_id,
                message_id,
                message,
                "SIGNAL_EDITED",
                None,
                source
            )

            if saved:
                print("SIGNAL EDIT EVENT SAVED:", message_id)

        else:
            print("Duplicate signal ignored:", message_id)

        return

    classification = classify_message(message)
    event_type = classification["type"]

    if event_type == "UNKNOWN":
        print("Unrecognized message ignored.")
        return

    saved = await save_lifecycle_event(
        chat_id,
        message_id,
        message,
        event_type,
        classification["target_number"],
        source
    )

    if not saved:
        print("Duplicate lifecycle event ignored:", message_id)
        return

    match = await match_lifecycle_event(
        chat_id,
        message_id,
        message,
        reply_to
    )

    print(
        "LIFECYCLE EVENT:",
        event_type,
        "| MATCH:",
        match["status"],
        "| TRADE:",
        match.get("trade_id"),
        "| REASON:",
        match.get("reason")
    )


async def main():
    api_id = int(os.environ["TELEGRAM_API_ID"])
    api_hash = os.environ["TELEGRAM_API_HASH"]
    session_string = os.environ["TELEGRAM_SESSION"]

    client = TelegramClient(
        StringSession(session_string),
        api_id,
        api_hash
    )

    await client.connect()

    if not await client.is_user_authorized():
        raise RuntimeError("Telegram session is not authorized")

    print("Telegram connected.")
    print("Listening for new and edited messages...")

    @client.on(events.NewMessage(
        chats=ALLOWED_CHAT_ID,
        incoming=True
    ))
    async def new_message_handler(event):
        try:
            await process_message(event, "NEW_MESSAGE")
        except Exception:
            logging.exception("New message processing failed")

    @client.on(events.MessageEdited(
        chats=ALLOWED_CHAT_ID,
        incoming=True
    ))
    async def edited_message_handler(event):
        try:
            await process_message(event, "EDITED_MESSAGE")
        except Exception:
            logging.exception("Edited message processing failed")

    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
