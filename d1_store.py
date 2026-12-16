
import os
import aiohttp
import hashlib

API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]

D1_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/d1/database/{DATABASE_ID}/query"
)


async def run_query(sql, params=None):
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "sql": sql,
        "params": params or []
    }

    timeout = aiohttp.ClientTimeout(total=20)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(
            D1_URL,
            headers=headers,
            json=payload
        ) as response:
            response.raise_for_status()
            result = await response.json()

    if not result.get("success"):
        raise RuntimeError(f"D1 database error: {result}")

    return result["result"][0]


async def save_signal(chat_id, message_id, signal):
    columns = [
        "chat_id", "message_id", "symbol", "direction",
        "entry", "stop_loss"
    ] + [f"tp{i}" for i in range(1, 11)] + ["status"]

    placeholders = ", ".join(["?"] * len(columns))
    column_names = ", ".join(columns)

    sql = (
        f"INSERT OR IGNORE INTO processed_signals "
        f"({column_names}) VALUES ({placeholders})"
    )

    values = [
        str(chat_id),
        str(message_id),
        signal["symbol"],
        signal["direction"],
        signal["entry"],
        signal["stop_loss"]
    ]

    values.extend(signal.get(f"tp{i}") for i in range(1, 11))
    values.append("RECEIVED")

    result = await run_query(sql, values)

    return result.get("meta", {}).get("changes", 0) == 1


async def save_lifecycle_event(
    chat_id,
    message_id,
    message_text,
    event_type,
    target_number=None,
    source="NEW_MESSAGE"
):
    message_hash = hashlib.sha256(
        message_text.encode("utf-8")
    ).hexdigest()

    sql = """
        INSERT OR IGNORE INTO lifecycle_events (
            chat_id,
            message_id,
            message_hash,
            event_type,
            target_number,
            message_text,
            source
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    result = await run_query(
        sql,
        [
            str(chat_id),
            str(message_id),
            message_hash,
            event_type,
            target_number,
            message_text,
            source
        ]
    )

    return result.get("meta", {}).get("changes", 0) == 1
