
import json
import os

STORE_FILE = "processed_signals.json"


def load_processed():
    if not os.path.exists(STORE_FILE):
        return set()

    try:
        with open(STORE_FILE, "r") as file:
            data = json.load(file)

        return set(data)

    except (json.JSONDecodeError, OSError):
        return set()


def save_processed(processed_ids):
    with open(STORE_FILE, "w") as file:
        json.dump(sorted(processed_ids), file)


def is_duplicate(message_id, processed_ids):
    return str(message_id) in processed_ids


def mark_processed(message_id, processed_ids):
    processed_ids.add(str(message_id))
    save_processed(processed_ids)
