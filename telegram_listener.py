
import asyncio
import logging
import os

from telethon import TelegramClient, events
from telethon.sessions import StringSession

from config import ALLOWED_CHAT_ID
from signal_parser import parse_signal, classify_message
from d1_store import save_signal, save_lifecycle_event

logging.basicConfig(level=logging.INFO)


async def process_message(event, source):
    message_id = str(event.message.id)
    chat_id = str(event.chat_id)
    message = event.raw_text or ""

    if not message.strip():
        return

    # First check whether this is a new valid signal.
    signal = parse_signal(message)

    if signal:
        print("Valid signal detected:", signal["symbol"])

        try:
            saved = await save_signal(chat_id, message_id, signal)

            if saved:
                print("SIGNAL SAVED TO D1:", message_id)
            else:
                print("DUPLICATE SIGNAL IGNORED:", message_id)

        except Exception:
            logging.exception("Failed to save signal")

        return

    # Otherwise classify it as a possible lifecycle update.
    classification = classify_message(message)
    event_type = classification["type"]

    if event_type == "UNKNOWN":
        print("Unrecognized message ignored.")
        return

    try:
        saved = await save_lifecycle_event(
            chat_id=chat_id,
            message_id=message_id,
            message_text=message,
            event_type=event_type,
            target_number=classification["target_number"],
            source=source
        )

        if saved:
            print(
                "LIFECYCLE EVENT SAVED:",
                event_type,
                "message:",
                message_id
            )
        else:
            print("DUPLICATE LIFECYCLE EVENT IGNORED:", message_id)

    except Exception:
        logging.exception("Failed to save lifecycle event")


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
    print("Listening for new signals and edited messages...")

    @client.on(events.NewMessage(
        chats=ALLOWED_CHAT_ID,
        incoming=True
    ))
    async def new_message_handler(event):
        await process_message(event, "NEW_MESSAGE")

    @client.on(events.MessageEdited(
        chats=ALLOWED_CHAT_ID,
        incoming=True
    ))
    async def edited_message_handler(event):
        await process_message(event, "EDITED_MESSAGE")

    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
