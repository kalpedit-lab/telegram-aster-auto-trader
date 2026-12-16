
import asyncio
from aster_client import (
    test_connection,
    get_server_time,
    get_exchange_info,
    get_ticker
)


async def main():
    print("Testing Aster Futures API V3...")

    try:
        ping = await test_connection()
        print("API connection:", ping)

        server_time = await get_server_time()
        print("Server time:", server_time)

        info = await get_exchange_info()
        print("Exchange information received.")

        symbols = [
            item["symbol"]
            for item in info.get("symbols", [])
            if item.get("symbol") == "BTCUSDT"
        ]

        print("BTCUSDT available:", bool(symbols))

        if symbols:
            price = await get_ticker("BTCUSDT")
            print("BTCUSDT price:", price)

        print("Connection test completed.")

    except Exception as error:
        print("Connection test failed:", str(error))


if __name__ == "__main__":
    asyncio.run(main())
