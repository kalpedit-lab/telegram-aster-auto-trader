
import os
import aiohttp

API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]

D1_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/d1/database/{DATABASE_ID}/query"
)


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

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "sql": sql,
        "params": values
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

    query_result = result["result"][0]

    return query_result.get("meta", {}).get("changes", 0) == 1
